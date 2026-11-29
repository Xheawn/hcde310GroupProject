"""Find attributable photographs of Seattle viewpoints and cache displayable images."""
import hashlib
import json
import os
import re
import time
import unicodedata
from collections import OrderedDict
from datetime import date, datetime
from html import unescape
from pathlib import Path
from threading import Lock
from urllib.parse import quote, urlsplit, urlunsplit

import requests

from recommend import distance

COMMONS = 'https://commons.wikimedia.org/w/api.php'
WIKIPEDIA = 'https://en.wikipedia.org/w/api.php'
FLICKR = 'https://www.flickr.com/services/rest/'
HEADERS = {'User-Agent': 'PhotoWindowV2/2.1 (local Seattle photography course project)'}
WIKIMEDIA_HOSTS = {'upload.wikimedia.org', 'thumb.wikimedia.org'}
FLICKR_LICENSES = {'4': 'CC BY 2.0', '5': 'CC BY-SA 2.0', '6': 'CC BY-ND 2.0',
                   '9': 'CC0', '10': 'Public Domain Mark'}
ALIASES = {
    'Mt. Baker Ridge Viewpoint': ('Mount Baker Ridge Viewpoint',),
    'Hamilton Viewpoint Park': ('Hamilton Viewpoint',),
    'Warren G. Magnuson Park': ('Magnuson Park',),
    'Alki Beach Park': ('Alki Beach',),
    'Dr. Jose Rizal Park': ('Jose Rizal Park',),
    'Ursula Judkins Viewpoint': ('Ursula Judkins Park',),
}
NON_PHOTO = re.compile(
    r'\b(?:maps?|logos?|diagrams?|drawings?|illustrations?|paintings?|flags?|'
    r'renderings?|screenshots?|posters?|floor plans?|site plans?)\b'
)
SIGN_PHOTO = re.compile(r'\b(?:park signs?|signage|entrance signs?)\b')
THEME_PATTERNS = {
    'sunrise': r'sunrises?|rising sun|dawn',
    'sunset': r'sunsets?|sundown|setting sun|sun going down',
    'rain': r'rain|rainy|raining|rainstorm|rain shower',
    'skyline': r'skylines?|cityscapes?|urban views?|streetscapes?|architecture',
    'skyscrapers': r'skyscrapers?|high rises?|columbia center|smith tower',
    'nature': r'nature|forests?|woodlands?|gardens?|trees?|wetlands?|wildlife|flowers?',
    'mountains': r'mountains?|(?:mount|mt) rainier|olympic mountains|cascades|mount bakers?',
    'rainier': r'(?:mount|mt|mountain) (?:rainier|rainer|ranier)|(?:rainier|rainer|ranier) mountain',
    'waterfront': r'waterfront|lakes?|beaches?|oceans?|bays?|shorelines?|puget sound|harbou?rs?|piers?',
    'scenic': r'panoramas?|panoramic|scenic|views?|overlooks?|skylines?|cityscapes?|landscapes?|vista',
}
THEME_INPUTS = dict(THEME_PATTERNS, sunset=THEME_PATTERNS['sunset'] + r'|dusk',
                    skyline=THEME_PATTERNS['skyline'] + r'|city|urban',
                    rain=THEME_PATTERNS['rain'] + r'|wet', scenic=r'scenic views?|scenery|landscapes?',
                    rainier=r'rainier|rainer|ranier')
MAX_IMAGE_SIZE = 2 * 1024 * 1024
CACHE_SIZE = 64
LOOKUP_CACHE_SIZE = 256
CATALOG_DIR = Path(__file__).with_name('location_photos')
CATALOG = json.loads((CATALOG_DIR / 'catalog.json').read_text(encoding='utf-8'))
_cache = OrderedDict()
_images = OrderedDict()
_retry_after = {}
_lock = Lock()


class ProviderDeferred(Exception):
    pass


def _plain(value):
    return unescape(re.sub(r'<[^>]+>', ' ', value)).strip() if isinstance(value, str) else ''


def _normalized(value):
    text = unicodedata.normalize('NFKD', _plain(value).casefold())
    return ' '.join(re.findall(r'[a-z0-9]+', ''.join(c for c in text if not unicodedata.combining(c))))


def _mentions(text, names):
    return any(f' {name} ' in f' {text} ' for name in names)


def _describes_place(label, names):
    for name in names:
        if _mentions(label, (name,)) and not any(
            _mentions(label, (f'{prefix} {name}',)) for prefix in ('near', 'next to', 'across from')
        ):
            return True
    return False


def _requirements(theme):
    normalized = _normalized(theme)
    themes = tuple(key for key, pattern in THEME_INPUTS.items()
                   if re.search(rf'\b(?:{pattern})\b', normalized))
    if 'rainier' in themes:
        themes = tuple(theme for theme in themes if theme != 'mountains')
    return themes or ((normalized,) if normalized else ())


def _without_place(label, names):
    for name in sorted(names, key=len, reverse=True):
        if name:
            label = re.sub(rf'\b{re.escape(name)}\b', ' ', label)
    return ' '.join(label.split())


def _theme_matches(photo, themes, names):
    labels = [_without_place(label, names) for label in photo.get('labels', ())]
    if 'rainier' in themes and any(re.search(r'\b(?:barely visible|faintly visible|fuzzy)\b', label) for label in labels):
        return False
    return all(theme in photo.get('themes', ()) or any(
        re.search(rf'\b(?:{THEME_PATTERNS.get(theme, re.escape(theme))})\b', label)
        for label in labels
    ) for theme in themes)


def _taken(value):
    value = _plain(value)
    match = re.match(r'\d{4}(?:-\d{2}(?:-\d{2})?)?', value)
    try:
        if match:
            taken = match.group()
            parsed = date.fromisoformat(taken + '-01' * (3 - len(taken.split('-'))))
        else:
            parsed = datetime.strptime(' '.join(value.split()), 'Taken on %d %B %Y').date()
            taken = parsed.isoformat()
    except ValueError:
        return ''
    return taken if parsed <= date.today() else ''


def _json(endpoint, params):
    with _lock:
        if time.monotonic() < _retry_after.get(endpoint, 0):
            raise ProviderDeferred('Photo provider is rate limited')
    response = requests.get(endpoint, params=params, headers=HEADERS, timeout=5)
    if response.status_code == 429:
        retry = response.headers.get('Retry-After', '')
        with _lock:
            _retry_after[endpoint] = time.monotonic() + (int(retry) if retry.isdecimal() else 60)
    response.raise_for_status()
    data = response.json()
    if not isinstance(data, dict) or 'error' in data or data.get('stat') == 'fail':
        raise ValueError('Photo provider error')
    return data


def _wiki(endpoint, **params):
    return _json(endpoint, dict(action='query', format='json', formatversion=2, **params)).get('query', {}).get('pages', [])


def _commons_files(prop='imageinfo', **params):
    return _wiki(COMMONS, prop=prop, iiprop='url|mime|mediatype|size|extmetadata',
                 iiextmetadatafilter='Artist|ImageDescription|DateTimeOriginal|LicenseShortName|Categories',
                 iiurlwidth=640, **params)


def _wiki_photo(page, names, article=None):
    info = next(iter(page.get('imageinfo', [])), {})
    if info.get('mediatype') != 'BITMAP' or info.get('mime') not in {'image/jpeg', 'image/png'}:
        return None
    metadata = info.get('extmetadata', {})
    title = _normalized(page.get('title', '').removeprefix('File:'))
    description = _normalized(metadata.get('ImageDescription', {}).get('value'))
    categories = list(map(_normalized, metadata.get('Categories', {}).get('value', '').split('|')))
    taken = _taken(metadata.get('DateTimeOriginal', {}).get('value'))
    if not taken:
        for category in categories:
            match = re.search(r'\bphotographs taken on (\d{4}) (\d{2}) (\d{2})$', category)
            if match:
                taken = _taken('-'.join(match.groups()))
                break
    if NON_PHOTO.search(title) or NON_PHOTO.search(description) or any(
        SIGN_PHOTO.search(label) for label in (title, description, *categories)
    ):
        return None
    if info['mime'] == 'image/png' and not (taken or any('photograph' in label for label in categories)):
        return None
    labels = [title, description, *categories]
    if not article and not (any(_describes_place(label, names) for label in labels)
                            and any(_mentions(label, ('seattle',)) for label in labels)):
        return None
    author = _plain(metadata.get('Artist', {}).get('value'))
    license_name = _plain(metadata.get('LicenseShortName', {}).get('value'))
    source = _trusted_url(info.get('descriptionurl'), {'commons.wikimedia.org'})
    if not author or not license_name or not source:
        return None
    urls = [info.get('thumburl')]
    if info.get('size', MAX_IMAGE_SIZE + 1) <= MAX_IMAGE_SIZE:
        urls.append(info.get('url'))
    return dict(urls=urls, hosts=WIKIMEDIA_HOSTS, source=source,
                taken=taken,
                author=author, license=license_name, article=article,
                provider='Wikimedia Commons', labels=labels)


def _commons(spot, names, terms):
    query = ' '.join([f'"{names[0]}"', 'Seattle', *(f'"{term}"' for term in terms), 'filetype:bitmap'])
    for page in _commons_files(generator='search', gsrnamespace=6, gsrlimit=12,
                               gsrsearch=query):
        photo = _wiki_photo(page, names)
        if photo:
            yield photo


def _commons_category(spot, names, terms):
    for page in _commons_files(generator='categorymembers', gcmtitle='Category:' + spot['name'],
                               gcmtype='file', gcmlimit=12):
        photo = _wiki_photo(page, names)
        if photo:
            yield photo


def _commons_nearby(spot, names, terms):
    for page in _commons_files(prop='imageinfo|coordinates', generator='geosearch', ggsnamespace=6,
                               ggscoord=f"{spot['latitude']}|{spot['longitude']}", ggsradius=500,
                               ggslimit=20, coprimary='primary'):
        if any(_near(spot, coord.get('lat'), coord.get('lon'), 0.5) for coord in page.get('coordinates', [])):
            photo = _wiki_photo(page, names)
            if photo:
                yield photo


def _wikipedia(spot, names, terms):
    titles = (spot['name'], *ALIASES.get(spot['name'], ()))
    queries = [title + suffix for title in titles for suffix in ('', ' (Seattle)')]
    articles = {}
    for page in _wiki(WIKIPEDIA, titles='|'.join(queries), redirects=1, prop='pageimages|coordinates',
                      piprop='name', pilicense='free', coprimary='primary'):
        title = page.get('title', '')
        coords = next(iter(page.get('coordinates', [])), {})
        filename = page.get('pageimage')
        if (filename and _normalized(title.split(' (', 1)[0]) in names
                and _near(spot, coords.get('lat'), coords.get('lon'), 0.5)):
            articles['File:' + filename.replace('_', ' ')] = 'https://en.wikipedia.org/wiki/' + quote(title.replace(' ', '_'))
    if articles:
        for page in _commons_files(titles='|'.join(articles)):
            article = articles.get(page.get('title'))
            photo = _wiki_photo(page, names, article) if article else None
            if photo:
                yield photo


def _near(spot, lat, lon, radius):
    try:
        point = float(lat), float(lon)
    except (TypeError, ValueError):
        return False
    return (-90 <= point[0] <= 90 and -180 <= point[1] <= 180
            and distance((spot['latitude'], spot['longitude']), point) <= radius)


def _flickr(spot, names, terms):
    key = os.getenv('FLICKR_API_KEY')
    if not key:
        return
    data = _json(FLICKR, dict(method='flickr.photos.search', api_key=key, format='json', nojsoncallback=1,
                              text=' '.join((spot['name'], *terms)), lat=spot['latitude'], lon=spot['longitude'], radius=0.5,
                              radius_units='km', has_geo=1, accuracy=15, sort='date-taken-desc',
                              license=','.join(FLICKR_LICENSES), per_page=12, safe_search=1, content_type=1,
                              extras='url_m,date_taken,owner_name,license,geo,description,tags'))
    for row in data.get('photos', {}).get('photo', []):
        title = _normalized(row.get('title'))
        description = _normalized(row.get('description', {}).get('_content'))
        tags = _normalized(row.get('tags'))
        license_name = FLICKR_LICENSES.get(str(row.get('license')))
        owner, ident = row.get('owner', ''), row.get('id', '')
        if (license_name and re.fullmatch(r'[0-9]+@N[0-9]+', owner) and re.fullmatch(r'[0-9]+', ident)
                and _near(spot, row.get('latitude'), row.get('longitude'), 0.5)
                and not NON_PHOTO.search(f'{title} {description}')
                and not SIGN_PHOTO.search(f'{title} {description} {tags}')
                and (any(_describes_place(label, names) for label in (title, description, tags))
                     or any(name.replace(' ', '') in tags.split() for name in names))):
            taken = '' if str(row.get('datetakenunknown')) == '1' else _taken(row.get('datetaken'))
            yield dict(urls=[row.get('url_m')], hosts={'live.staticflickr.com'},
                       source=f'https://www.flickr.com/photos/{owner}/{ident}/', taken=taken,
                       author=row.get('ownername') or owner, license=license_name, provider='Flickr',
                       labels=(title, description, tags))


def _trusted_url(url, hosts):
    if not isinstance(url, str):
        return None
    parts = urlsplit(url)
    if parts.scheme == 'https' and parts.netloc in hosts:
        return urlunsplit((parts.scheme, parts.netloc, parts.path, '', ''))
    return None


def _download(photo, on_error=lambda **kwargs: None):
    if 'filename' in photo:
        try:
            image = (CATALOG_DIR / photo['filename']).read_bytes()
        except OSError:
            on_error(local=True)
            return None
        return (image, 'image/jpeg') if len(image) <= MAX_IMAGE_SIZE and _is_image(image, 'image/jpeg') else None
    for candidate in photo['urls']:
        url = _trusted_url(candidate, photo['hosts'])
        if not url:
            continue
        try:
            with requests.get(url, headers=HEADERS, stream=True, timeout=5, allow_redirects=False) as response:
                if response.status_code != 200:
                    if response.status_code in (401, 403, 429) or response.status_code >= 500:
                        on_error()
                    continue
                mime = response.headers.get('Content-Type', '').split(';')[0]
                if mime not in {'image/jpeg', 'image/png'}:
                    continue
                image = bytearray()
                for chunk in response.iter_content(65536):
                    image.extend(chunk)
                    if len(image) > MAX_IMAGE_SIZE:
                        break
                if len(image) > MAX_IMAGE_SIZE:
                    continue
                if _is_image(image, mime):
                    return bytes(image), mime
        except requests.RequestException:
            on_error()
    return None


def _is_image(image, mime):
    if mime == 'image/jpeg':
        return image.startswith(b'\xff\xd8\xff') and image.endswith(b'\xff\xd9')
    return mime == 'image/png' and image.startswith(b'\x89PNG\r\n\x1a\n') and image.endswith(b'IEND\xaeB`\x82')


def _lookup(spot, names, themes, terms, stats):
    interrupted = False
    seen = set()

    def issue(provider, *, deferred=False, local=False):
        nonlocal interrupted
        interrupted = True
        if stats:
            label = 'local_photo_errors' if local else ('api_deferred' if deferred else 'api_errors')
            stats.add(label)
            stats.add(f'{label}:{provider}')

    def collect(providers, query):
        for provider in providers:
            try:
                yield from provider(spot, names, query)
            except ProviderDeferred:
                issue(provider.__name__, deferred=True)
            except (requests.RequestException, AttributeError, KeyError, TypeError, ValueError):
                issue(provider.__name__)

    def choose(candidates, *, themed=False):
        candidates = [(candidate, bool(themes) and _theme_matches(candidate, themes, names)) for candidate in candidates]
        for candidate, matches in sorted(candidates, key=lambda item: (item[1], item[0]['taken']), reverse=True):
            if themed and not matches:
                continue
            source = (candidate['source'], candidate.get('filename'))
            if source in seen:
                continue
            seen.add(source)
            asset = _download(candidate, on_error=lambda **kwargs: issue(candidate['provider'], **kwargs))
            if asset:
                photo = {field: value for field, value in candidate.items()
                         if field not in {'hosts', 'urls', 'filename', 'labels', 'themes'}}
                photo['asset'] = hashlib.sha256(asset[0]).hexdigest()
                photo['theme_match'] = matches
                return photo, asset
        return None

    local = [dict(entry, provider='Wikimedia Commons') for entry in CATALOG.get(spot['name'], ())]
    stages = []
    if terms:
        stages.append(('name_and_theme', (_commons, _flickr), terms, True))
    stages.extend((('location_name', (_commons,), (), False),
                   ('wikipedia_commons', (_wikipedia, _commons_category), (), False),
                   ('nearby', (_commons_nearby, _flickr), (), False)))
    for stage, providers, query, themed in stages:
        result = choose(collect(providers, query), themed=themed)
        if result:
            if themes and not result[0]['theme_match']:
                curated = choose(local, themed=True)
                if curated:
                    return (*curated, 'local')
            return (*result, stage)
    result = choose(local)
    return (*result, 'local') if result else (None, None, 'unresolved' if interrupted else 'unavailable')


def latest(spot, theme='', stats=None):
    themes = _requirements(theme)
    # Broad scenic searches benefit from place results whose captions describe the view in different ways.
    terms = tuple(term for term in themes if term != 'scenic')
    key = (spot['id'], spot['name'], spot['latitude'], spot['longitude'], themes, bool(os.getenv('FLICKR_API_KEY')))
    with _lock:
        cached = _cache.get(key)
        if cached and time.monotonic() < cached[0]:
            photo = cached[1]
            if photo is None or photo['asset'] in _images:
                _cache.move_to_end(key)
                if photo:
                    _images.move_to_end(photo['asset'])
                if stats:
                    stats.add('photo_cache_hits')
                    stats.add(f'photo_{cached[2]}')
                return photo

    names = tuple(map(_normalized, (spot['name'], *ALIASES.get(spot['name'], ()))))
    photo, asset, outcome = _lookup(spot, names, themes, terms, stats)
    if stats:
        stats.add(f'photo_{outcome}')

    with _lock:
        _cache[key] = (time.monotonic() + (900 if photo else 120), photo, outcome)
        _cache.move_to_end(key)
        while len(_cache) > LOOKUP_CACHE_SIZE:
            _cache.popitem(last=False)
        if photo:
            _images[photo['asset']] = asset
            _images.move_to_end(photo['asset'])
            while len(_images) > CACHE_SIZE:
                _images.popitem(last=False)
    return photo


def get_image(asset_id):
    with _lock:
        asset = _images.get(asset_id)
        if asset:
            _images.move_to_end(asset_id)
        return asset
