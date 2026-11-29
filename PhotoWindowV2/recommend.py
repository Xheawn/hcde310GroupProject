from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from math import asin, cos, radians, sin, sqrt
import re
from threading import Lock

import requests

from weather import get_weather, assess_light

STARTS = {'UW Seattle': (47.6553, -122.3035), 'Downtown Seattle': (47.6062, -122.3321),
          'Capitol Hill': (47.6253, -122.3222)}
THEMES = ['Scenic views', 'Sunrise', 'Sunset', 'Rainy scene', 'City sightseeing', 'Skyscrapers',
          'Nature', 'Mountains', 'Mount Rainier', 'Waterfront']
ALIASES = {
    'sunrise': r'\b(?:sunrise|dawn|rising sun)\b',
    'sunset': r'\b(?:sunset|dusk|sundown|setting sun)\b',
    'rain': r'\b(?:rain|rainy|raining|rainstorm|rain showers?|wet)\b',
    'city': r'\b(?:city|urban|skyline|architecture)\b',
    'skyscrapers': r'\b(?:skyscrapers?|high[- ]rises?|columbia center|smith tower)\b',
    'nature': r'\b(?:nature|forests?|gardens?|trees?|wildlife|wetlands?)\b',
    'mountains': r'\b(?:mountains?|olympic|cascades)\b',
    'rainier': r'\b(?:rainier|rainer|ranier)\b',
    'waterfront': r'\b(?:waterfront|lakes?|beach|water|ocean|bay|piers?)\b',
}
# Viewpoint characteristics inferred from the city's park maps and verified location photos.
HINTS = {
    'kerry park': {'city', 'skyscrapers', 'mountains', 'rainier', 'sunset'},
    'seward park': {'mountains', 'rainier', 'waterfront', 'nature', 'sunrise'},
    'gas works park': {'city', 'skyscrapers', 'waterfront', 'sunset'},
    'alki': {'waterfront', 'city', 'sunset', 'mountains'},
    'discovery park': {'nature', 'waterfront', 'mountains', 'sunset'},
    'golden gardens': {'nature', 'waterfront', 'sunset', 'mountains'},
    'fremont peak': {'city', 'sunset'},
    'marshall park': {'mountains', 'sunset', 'waterfront'},
    'bradner gardens': {'nature'},
    'cormorant cove': {'waterfront', 'nature'},
    'fairview park': {'waterfront', 'nature'},
    'magnuson park': {'sunrise', 'waterfront', 'nature'},
    'matthews beach park': {'sunrise', 'waterfront', 'nature'},
    'madison park north beach': {'sunrise', 'waterfront'},
    'denny blaine park': {'sunrise', 'waterfront'},
    'piers 62 and 63': {'sunset', 'waterfront', 'city'},
    'victor steinbrueck park': {'sunset', 'waterfront', 'city', 'skyscrapers'},
    'waterfront park': {'sunset', 'waterfront', 'city'},
}


class SearchStats:
    def __init__(self):
        self.counts = Counter()
        self.lock = Lock()

    def add(self, name, count=1):
        with self.lock:
            self.counts[name] += count


def distance(a, b):
    lat, lon = map(radians, a)
    target_lat, target_lon = map(radians, b)
    angle = sin((target_lat - lat) / 2)**2 + cos(lat) * cos(target_lat) * sin((target_lon - lon) / 2)**2
    return 6371 * 2 * asin(sqrt(min(1, angle)))


def tags(spot):
    name = spot['name'].lower()
    result = set(spot.get('theme_tags', []))
    for hint, values in HINTS.items():
        if hint in name:
            result.update(values)
    if re.search(r'garden|forest|arboretum|woodland', name):
        result.add('nature')
    if re.search(r'beach|lake|cove|shore|waterfront', name):
        result.add('waterfront')
    return result


def preferences(theme):
    requested = {key for key, pattern in ALIASES.items() if re.search(pattern, theme.lower())}
    if 'rainier' in requested:
        requested.discard('mountains')
    return requested


def rank(spots, duration, theme, start, find_photo, citywide=False, planned=None, stats=None):
    stats = stats if stats is not None else SearchStats()
    requested = preferences(theme)
    visual = requested - {'rain'}
    # Approximate round trip at 4 km/h with 10 minutes for photography.
    radius = max(0, (duration - 10) * 4 / 120)
    stats.add('original_candidates', len(spots))
    candidates = []
    for spot in spots:
        km = distance(STARTS[start], (spot['latitude'], spot['longitude']))
        if citywide or km <= radius:
            candidates.append(dict(spot, distance_km=km, matched=sorted(visual & tags(spot))))
    stats.add('within_area', len(candidates))
    stats.add('location_theme_matches', sum(bool(spot['matched']) for spot in candidates))
    candidates.sort(key=lambda spot: (-len(spot['matched']), spot['distance_km']))
    limit = min(12, max(3, round(duration / 8)))
    batch_size = max(8, limit)

    def enrich(spot):
        coordinates = spot['latitude'], spot['longitude']
        forecast = None
        try:
            forecast = get_weather(*coordinates, planned=planned, duration=duration) if planned else get_weather(*coordinates)
        except (requests.RequestException, KeyError, TypeError, ValueError, OSError):
            stats.add('api_errors')
            stats.add('api_errors:open_meteo')
        probability = forecast['precipitation_probability'] if forecast else None
        rainy = 'rain' in requested
        suitability = 50
        if probability is not None:
            suitability = probability if rainy else max(0, 100 - probability - min(30, forecast['precipitation_mm'] * 10))
        weight = max(.25, min(.85, .95 - duration / 150))
        score = weight * (100 / (1 + spot['distance_km'])) + (1 - weight) * suitability
        matched = list(spot['matched'])
        if rainy and probability is not None and probability >= 50:
            matched.append('rain likely')
        total = len(requested)
        strength = 'Strong location match' if matched and len(matched) == total else 'Partial location match' if matched else 'General viewpoint'
        location_fit = ', '.join(matched).replace('rainier', 'Mount Rainier')
        timing = assess_light(forecast, planned, duration, requested)
        return dict(spot, weather=forecast, score=score, location_match=strength, location_fit=location_fit,
                    location_match_count=len(matched), timing=timing)

    with ThreadPoolExecutor(max_workers=4) as pool:
        matches = []
        for offset in range(0, len(candidates), batch_size):
            batch = candidates[offset:offset + batch_size]
            stats.add('photo_candidates_checked', len(batch))
            for spot, photo in zip(batch, pool.map(find_photo, batch)):
                if photo:
                    matches.append(dict(spot, photo=photo))
                    stats.add('successful_image_searches')
                    stats.add('photo_theme_matches', int(bool(photo.get('theme_match'))))
            if len(matches) >= limit:
                break
        # The final batch can contain stronger theme photos than equally ranked earlier candidates.
        matches.sort(key=lambda spot: (-len(spot['matched']), -bool(spot['photo'].get('theme_match')), spot['distance_km']))
        finalists = list(pool.map(enrich, matches[:limit]))
    stats.add('final_recommendations', len(finalists))
    return sorted(finalists, key=lambda spot: (-spot['location_match_count'], -bool(spot['photo'].get('theme_match')), -spot['score']))
