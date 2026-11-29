from datetime import datetime

import weather


def test_planned_weather_fetches_sunrise_sunset_and_crosses_midnight(monkeypatch):
    monkeypatch.setattr(weather, '_cache', {})
    now = datetime.now(weather.SEATTLE)
    planned = now.replace(hour=23, minute=30, second=0, microsecond=0)
    next_day = weather.window_end(planned, 540).date()
    sunrise = int(datetime.combine(next_day, datetime.strptime('07:00', '%H:%M').time(),
                                   weather.SEATTLE).timestamp())
    sunset = sunrise + 9 * 3600
    target = int(planned.replace(minute=0).timestamp())

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {'hourly': {'time': [target], **{field: [12] for field in weather.FIELDS}},
                    'daily': {'sunrise': [sunrise], 'sunset': [sunset]}}

    def get(url, *, params, timeout):
        assert params['daily'] == 'sunrise,sunset' and params['timeformat'] == 'unixtime'
        assert params['start_date'] == planned.date().isoformat()
        assert params['end_date'] == next_day.isoformat()
        return Response()

    monkeypatch.setattr(weather.requests, 'get', get)
    forecast = weather.get_weather(47.65, -122.3, planned=planned, duration=540)
    assert 'overlaps the sunrise' in weather.assess_light(forecast, planned, 540, {'sunrise'})[0]
    assert 'falls outside the sunset' in weather.assess_light(forecast, planned, 540, {'sunset'})[0]
    assert 'unavailable' in weather.assess_light(None, planned, 540, {'sunrise'})[0]
