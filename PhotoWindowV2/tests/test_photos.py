import pytest
import requests

import photos

SPOT = dict(id=1, name='Kerry Park', latitude=47.6294, longitude=-122.3599)
IMAGE = b'\xff\xd8\xffthumbnail\xff\xd9'


@pytest.fixture(autouse=True)
def photo_cache(monkeypatch):
    monkeypatch.setattr(photos, '_cache', photos.OrderedDict())
    monkeypatch.setattr(photos, '_retry_after', {})
    monkeypatch.setattr(photos, '_images', photos.OrderedDict())
    monkeypatch.setattr(photos, 'CATALOG', {})
    monkeypatch.delenv('FLICKR_API_KEY', raising=False)


def wiki_file(name, taken, description='Kerry Park, Seattle', mime='image/jpeg'):
    return {
        'title': f'File:{name}.jpg',
        'imageinfo': [{
            'mediatype': 'BITMAP', 'mime': mime, 'size': 3000000,
            'descriptionurl': f'https://commons.wikimedia.org/wiki/File:{name}.jpg',
            'thumburl': f'https://thumb.wikimedia.org/{name}.jpg',
            'extmetadata': {
                'ImageDescription': {'value': description}, 'DateTimeOriginal': {'value': taken},
                'Artist': {'value': '<a>Photographer</a>'}, 'LicenseShortName': {'value': 'CC BY-SA 4.0'},
            },
        }],
    }


class ImageResponse:
    headers = {'Content-Type': 'image/jpeg'}

    def __init__(self, status=200, body=IMAGE):
        self.status_code = status
        self.body = body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        pass

    def iter_content(self, chunk_size):
        return iter([self.body])


def test_commons_prefers_recent_working_location_photo(monkeypatch):
    def wiki(endpoint, **params):
        if endpoint == photos.WIKIPEDIA:
            return []
        return [wiki_file('Kerry Park map', '2025-01-01'),
                wiki_file('Nearby bus stop', '2025-01-01', 'Bus stop near Kerry Park in Seattle'),
                wiki_file('Same park name', '2025-01-01', 'Kerry Park, Victoria'),
                wiki_file('Newest', '2024-03-01'), wiki_file('Working', '2022-01-01'),
                wiki_file('Oldest', '2000-01-01')]

    attempts = []

    def get(url, **kwargs):
        attempts.append(url.rsplit('/', 1)[-1])
        return ImageResponse(body=b'corrupt') if 'Newest' in url else ImageResponse()

    monkeypatch.setattr(photos, '_wiki', wiki)
    monkeypatch.setattr(photos.requests, 'get', get)
    photo = photos.latest(SPOT)
    assert photo['taken'] == '2022-01-01' and photo['author'] == 'Photographer'
    assert attempts == ['Newest.jpg', 'Working.jpg']
    assert photos.get_image(photo['asset']) == (IMAGE, 'image/jpeg')
    assert photos.latest(SPOT) == photo and len(attempts) == 2


def test_wikipedia_fallback_requires_matching_article_and_coordinates(monkeypatch):
    def wiki(endpoint, **params):
        if endpoint == photos.WIKIPEDIA:
            return [
                dict(title='Kerry Park', pageimage='Verified_lead.jpg',
                     coordinates=[dict(lat=SPOT['latitude'], lon=SPOT['longitude'])]),
                dict(title='Kerry Park (Victoria)', pageimage='Wrong.jpg', coordinates=[dict(lat=48.4, lon=-123.4)]),
            ]
        if 'generator' in params:
            raise requests.Timeout()
        assert params['titles'] == 'File:Verified lead.jpg'
        return [wiki_file('Verified lead', '', 'Park at sunset')]

    monkeypatch.setattr(photos, '_wiki', wiki)
    monkeypatch.setattr(photos.requests, 'get', lambda *args, **kwargs: ImageResponse())
    photo = photos.latest(SPOT, 'Sunset')
    assert photo['article'] == 'https://en.wikipedia.org/wiki/Kerry_Park'
    assert photo['taken'] == ''


def test_flickr_fallback_requires_place_name_and_geotag(monkeypatch):
    monkeypatch.setenv('FLICKR_API_KEY', 'test-key')
    monkeypatch.setattr(photos, '_wiki', lambda *args, **kwargs: [])
    base = dict(owner='123@N01', license='4', url_m='https://live.staticflickr.com/test.jpg',
                longitude=SPOT['longitude'], datetaken='2024-05-06', title='Sunset from Kerry Park')

    def json_response(endpoint, params):
        assert endpoint == photos.FLICKR and params['api_key'] == 'test-key'
        assert params['text'] == 'Kerry Park sunset'
        return {'photos': {'photo': [dict(base, id='1', latitude=48),
                                     dict(base, id='2', latitude=SPOT['latitude'], title='Seattle skyline'),
                                     dict(base, id='3', latitude=SPOT['latitude']),
                                     dict(base, id='4', latitude=SPOT['latitude'],
                                          title='Kerry Park sign', datetaken='2025-01-01')]}}

    monkeypatch.setattr(photos, '_json', json_response)
    monkeypatch.setattr(photos.requests, 'get', lambda *args, **kwargs: ImageResponse())
    photo = photos.latest(SPOT, 'Sunset')
    assert photo['provider'] == 'Flickr' and photo['source'].endswith('/3/')
    assert photo['taken'] == '2024-05-06'


def test_catalog_fallback_during_outage(monkeypatch):
    monkeypatch.setattr(photos, 'CATALOG', photos.json.loads((photos.CATALOG_DIR / 'catalog.json').read_text()))

    def unavailable(*args, **kwargs):
        raise requests.Timeout()

    monkeypatch.setattr(photos, '_wiki', unavailable)
    photo = photos.latest(SPOT, 'Sunset')
    assert '27_June_2026' in photo['source']
    assert not photos.latest(dict(SPOT, name='Gas Works Park'), 'Sunrise')['theme_match']
    asset, mime = photos.get_image(photo['asset'])
    assert asset.startswith(b'\xff\xd8\xff') and mime == 'image/jpeg'
    assert photos.latest(dict(SPOT, name='Unphotographed Viewpoint')) is None


def test_theme_prefers_matching_photo_then_falls_back_and_keys_cache(monkeypatch):
    def wiki(endpoint, **params):
        if endpoint == photos.WIKIPEDIA:
            return []
        return [wiki_file('Daytime', '2025-06-01'),
                wiki_file('Other park at sunset', '2025-06-02', 'Sunset at Golden Gardens Park, Seattle'),
                wiki_file('Sunset from Kerry Park', '2024-06-01')]

    monkeypatch.setattr(photos, '_wiki', wiki)
    monkeypatch.setattr(photos.requests, 'get', lambda *args, **kwargs: ImageResponse())
    assert photos.latest(SPOT)['taken'] == '2025-06-01'
    assert photos.latest(SPOT, 'Sunset')['taken'] == '2024-06-01'
    reference = photos.latest(SPOT, 'Sunrise')
    assert reference['taken'] == '2025-06-01' and reference['theme_match'] is False
    assert photos.latest(SPOT, 'Sunset waterfront')['theme_match'] is False


def test_place_name_alone_cannot_supply_theme_evidence():
    candidate = {'labels': ('sunset hill park seattle', 'daytime photo of sunset hill park')}
    assert not photos._theme_matches(candidate, ('sunset',), ('sunset hill park',))
    candidate['labels'] += ('sunset viewed from sunset hill park',)
    assert photos._theme_matches(candidate, ('sunset',), ('sunset hill park',))


def test_rainier_spellings_require_the_specific_mountain():
    for query in ('rainer mountain', 'Mount Rainier', 'Mt. Ranier'):
        assert photos._requirements(query) == ('rainier',)
    assert photos._requirements('Rainy scene') == ('rain',)
    names = ('kerry park',)
    assert photos._theme_matches({'labels': ['mount rainier from kerry park']}, ('rainier',), names)
    assert not photos._theme_matches({'labels': ['the olympic mountains']}, ('rainier',), names)
    assert not photos._theme_matches({'labels': ['mount rainier is barely visible']}, ('rainier',), names)


def test_nearby_photo_requires_location_evidence_and_coordinates(monkeypatch):
    def wiki(endpoint, **params):
        if params.get('generator') != 'geosearch':
            return []
        assert params['ggscoord'] == f"{SPOT['latitude']}|{SPOT['longitude']}"
        coordinates = [{'lat': SPOT['latitude'], 'lon': SPOT['longitude']}]
        return [dict(wiki_file('Random photo', '2025-04-01', 'A person in Seattle'), coordinates=coordinates),
                dict(wiki_file('Across the city', '2025-01-01'), coordinates=[dict(lat=48, lon=-122)]),
                dict(wiki_file('Verified from location', '2020-01-01'), coordinates=coordinates)]

    monkeypatch.setattr(photos, '_wiki', wiki)
    monkeypatch.setattr(photos.requests, 'get', lambda *args, **kwargs: ImageResponse())
    photo = photos.latest(SPOT, 'Sunrise')
    assert photo['source'].endswith('Verified from location.jpg')
    assert photo['theme_match'] is False


def test_diagnostics_distinguish_an_api_failure_from_no_photo(monkeypatch):
    from recommend import SearchStats

    stats = SearchStats()
    monkeypatch.setattr(photos, '_wiki', lambda *args, **kwargs: [])
    assert photos.latest(SPOT, 'Sunrise', stats=stats) is None
    assert stats.counts['photo_unavailable'] == 1 and stats.counts['api_errors'] == 0

    def unavailable(*args, **kwargs):
        raise requests.Timeout()

    monkeypatch.setattr(photos, '_wiki', unavailable)
    assert photos.latest(SPOT, 'Sunset', stats=stats) is None
    assert stats.counts['photo_unresolved'] == 1 and stats.counts['api_errors'] > 0
