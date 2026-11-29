from datetime import datetime, timedelta, timezone
import time
from zoneinfo import ZoneInfo

import requests

URL = 'https://api.open-meteo.com/v1/forecast'
SEATTLE = ZoneInfo('America/Los_Angeles')
FIELDS = ('temperature_2m', 'precipitation_probability', 'precipitation', 'cloud_cover', 'weather_code')
LABELS = ('temperature_c', 'precipitation_probability', 'precipitation_mm', 'cloud_cover_percent', 'weather_code')
LIGHT_MARGIN = timedelta(minutes=30)
_cache = {}


def window_end(planned, duration):
    return (planned.astimezone(timezone.utc) + timedelta(minutes=duration)).astimezone(SEATTLE)


def get_weather(lat, lon, planned=None, duration=0):
    params = dict(latitude=lat, longitude=lon, hourly=','.join(FIELDS), timezone=SEATTLE.key)
    current = datetime.now(SEATTLE)
    if planned:
        last_day = window_end(planned, duration).date()
        if planned.date() < current.date() or last_day > current.date() + timedelta(days=15):
            return None
        params.update(daily='sunrise,sunset', start_date=planned.date().isoformat(),
                      end_date=last_day.isoformat(), timeformat='unixtime')
    else:
        params['forecast_days'] = 7
    key = (lat, lon, params.get('start_date'), params.get('end_date'))
    now = time.monotonic()
    if key not in _cache or now - _cache[key][0] >= 900:
        response = requests.get(URL, params=params, timeout=10)
        response.raise_for_status()
        _cache[key] = (now, response.json())

    data = _cache[key][1]
    hourly = data['hourly']
    target = (planned or current).replace(minute=0, second=0, microsecond=0)
    query_time = int(target.timestamp()) if planned else target.strftime('%Y-%m-%dT%H:00')
    index = hourly['time'].index(query_time)
    values = [hourly[field][index] for field in FIELDS]
    if any(value is None for value in values):
        raise ValueError('Incomplete forecast')
    forecast = dict(zip(LABELS, values), forecast_time=target.strftime('%Y-%m-%dT%H:%M'), latitude=lat, longitude=lon)
    if planned:
        forecast['solar'] = {event: data['daily'][event] for event in ('sunrise', 'sunset')}
    return forecast


def assess_light(forecast, planned, duration, requested):
    if planned is None:
        return []
    solar = forecast.get('solar') if forecast else None
    if not solar or not all(solar.get(event) for event in ('sunrise', 'sunset')):
        return ['Daylight timing is unavailable for this planned window.']
    start, end = planned.timestamp(), window_end(planned, duration).timestamp()
    daylight = {event: [moment for moment in solar[event] if moment is not None] for event in ('sunrise', 'sunset')}
    events = requested & daylight.keys()
    if not events:
        if any(start <= sunset and end >= sunrise for sunrise, sunset in zip(daylight['sunrise'], daylight['sunset'])):
            return ['The planned window overlaps daylight.']
        return ['The planned window falls outside daylight hours.']
    assessments = []
    margin = LIGHT_MARGIN.total_seconds()
    for event in sorted(events):
        moments = daylight[event]
        if not moments:
            assessments.append(f'{event.capitalize()} timing is unavailable for this planned window.')
            continue
        nearest = min(moments, key=lambda moment: max(start - moment, moment - end, 0))
        local_time = datetime.fromtimestamp(nearest, SEATTLE).strftime('%b %d at %I:%M %p')
        overlaps = start <= nearest + margin and end >= nearest - margin
        fit = 'overlaps' if overlaps else 'falls outside'
        assessments.append(f'The planned window {fit} the {event} photo window ({local_time} Seattle time, ±30 min).')
    return assessments
