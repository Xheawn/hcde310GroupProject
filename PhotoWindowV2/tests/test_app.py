import app, parks, photos, recommend, storage, weather
import requests
S=dict(id=15562,name='MacLean Park',address='1922 Taylor Ave N',latitude=47.63622,longitude=-122.34519,theme_tags=[])
W=dict(temperature_c=10,precipitation_probability=20,precipitation_mm=0,cloud_cover_percent=50,weather_code=2,forecast_time='2026-11-23T12:00')
def test_flow(monkeypatch,tmp_path):
    photo = dict(asset='test-photo', source='https://commons.wikimedia.org/wiki/File:Test.jpg',
                 provider='Wikimedia Commons', taken='2024-09-07', author='Photographer', license='CC BY-SA 4.0')
    excluded = dict(S, id=2, name='Unphotographed Viewpoint')
    monkeypatch.setattr(photos, 'latest', lambda spot, theme, stats=None: photo if spot['id'] == S['id'] else None)
    monkeypatch.setattr(photos, 'get_image', lambda ident: (b'image', 'image/jpeg') if ident == photo['asset'] else None)
    monkeypatch.setattr(parks,'get_spots',lambda:[S,excluded]); monkeypatch.setattr(recommend,'get_weather',lambda *a:W); monkeypatch.setattr(weather,'get_weather',lambda *a:W); monkeypatch.setattr(storage,'PATH',tmp_path/'favorites.json')
    c=app.app.test_client(); assert c.get('/').status_code==200
    r=c.get('/search',query_string=dict(duration_minutes=150,theme='Scenic views',starting_location='UW Seattle')); assert r.status_code==200 and b'MacLean Park' in r.data
    assert b'Unphotographed Viewpoint' not in r.data
    assert b'/location-photo/test-photo' in r.data
    assert b'/spot/15562?theme=Scenic+views' in r.data
    image = c.get('/location-photo/test-photo')
    assert image.status_code == 200 and image.mimetype == 'image/jpeg' and image.data == b'image'
    assert c.get('/location-photo/unknown').status_code == 404
    assert b'/location-photo/test-photo' in c.get('/spot/15562?theme=Scenic+views').data
    assert c.get('/spot/2').status_code == 200
    assert c.post('/favorites/add',data={'spot_id':15562}).status_code==303
    c.post('/favorites/add',data={'spot_id':15562}); assert len(storage.read())==1
    assert b'MacLean Park' in app.app.test_client().get('/favorites').data
    c.post('/favorites/remove',data={'spot_id':15562}); assert storage.read()==[]
def test_error(monkeypatch):
    def fail(): raise requests.Timeout()
    monkeypatch.setattr(parks,'get_spots',fail); c=app.app.test_client(); assert c.get('/search').status_code==400
    assert c.get('/search',query_string=dict(duration_minutes=150,theme='Nature',starting_location='UW Seattle')).status_code==503
def test_corrupt(monkeypatch,tmp_path):
    p=tmp_path/'favorites.json'; p.write_text('broken'); monkeypatch.setattr(storage,'PATH',p); assert app.app.test_client().get('/favorites').status_code==503; assert p.read_text()=='broken'

def test_custom(monkeypatch):
    monkeypatch.setattr(photos, 'latest', lambda spot, theme, stats=None: None)
    monkeypatch.setattr(parks,'get_spots',lambda:[dict(S,latitude=47.6553,longitude=-122.3035)])
    monkeypatch.setattr(recommend,'get_weather',lambda *a:W)
    c=app.app.test_client()
    for duration in (17,45,75,121):
        response = c.get('/search', query_string=dict(duration_minutes=duration, theme='rainy city skyline', starting_location='UW Seattle'))
        assert response.status_code == 200 and b'No locations with verified photos' in response.data
        assert b'id="map-data"' not in response.data
    assert c.get('/search',query_string=dict(duration_minutes=-1,theme='nature',starting_location='UW Seattle')).status_code==400


def test_downtown_sunset_excludes_daytime_park_sign(monkeypatch):
    pier = dict(S, id=10, name='Piers 62 and 63', latitude=47.60863, longitude=-122.34523)
    horiuchi = dict(S, id=11, name='Horiuchi Park', latitude=47.60312, longitude=-122.31893)
    monkeypatch.setattr(photos, '_wiki', lambda *args, **kwargs: [])
    monkeypatch.delenv('FLICKR_API_KEY', raising=False)
    monkeypatch.setattr(parks, 'get_spots', lambda: [pier, horiuchi])
    monkeypatch.setattr(recommend, 'get_weather', lambda *args: W)
    monkeypatch.setattr(weather, 'get_weather', lambda *args: W)
    with app.app.test_client() as client:
        result = client.get('/search', query_string=dict(duration_minutes=50, theme='sunset',
                                                         starting_location='Downtown Seattle'))
        detail = client.get('/spot/10?theme=sunset')
        assert result.status_code == detail.status_code == 200
        assert b'Horiuchi Park' not in result.data
        assert b'/spot/10?theme=sunset' in result.data and b'data-theme="sunset"' in result.data
        assert b'Pier 62 at sunset' in result.data and b'Pier 62 at sunset' in detail.data


def test_citywide_search_checks_candidates_beyond_initial_shortlist(monkeypatch):
    lat, lon = recommend.STARTS['Downtown Seattle']
    nearby = [dict(S, id=i, name=f'Nearby {i}', latitude=lat, longitude=lon) for i in range(20, 35)]
    far = dict(S, id=100, name='Seward Park', latitude=47.55, longitude=-122.25)
    monkeypatch.setattr(parks, 'get_spots', lambda: nearby + [far])
    monkeypatch.setattr(recommend, 'get_weather', lambda *args: W)
    monkeypatch.setattr(photos, 'latest', lambda spot, theme, stats=None: dict(asset='mountain', caption='Mount Rainier')
                        if spot['id'] == 100 and theme == 'rainer mountain' else None)
    query = dict(duration_minutes=20, starting_location='Downtown Seattle', theme='rainer mountain')
    with app.app.test_client() as client:
        assert b'Seward Park' not in client.get('/search', query_string=query).data
        result = client.get('/search', query_string=dict(query, search_area='citywide'))
        assert result.status_code == 200
        assert b'Seward Park' in result.data and b'Nearby 20' not in result.data
        assert b'Rain is preferred' not in result.data


def test_sunrise_plan_and_reference_photo(monkeypatch, caplog):
    from datetime import datetime

    lat, lon = recommend.STARTS['UW Seattle']
    strong = dict(S, id=120, name='Denny Blaine Park', latitude=lat + .02, longitude=lon)
    weak = dict(S, id=121, name='General Park', latitude=lat, longitude=lon)
    monkeypatch.setattr(parks, 'get_spots', lambda: [weak, strong])
    monkeypatch.setattr(photos, '_wiki', lambda *args, **kwargs: [])
    monkeypatch.delenv('FLICKR_API_KEY', raising=False)
    monkeypatch.setattr(photos, 'latest', lambda spot, theme, stats=None:
                        dict(asset='daytime', source='https://commons.wikimedia.org/wiki/File:Test.jpg',
                             author='Photographer', license='CC BY 4.0', theme_match=False))
    sunrise = int(datetime(2026, 11, 24, 7, 20, tzinfo=weather.SEATTLE).timestamp())
    sunset = int(datetime(2026, 11, 24, 16, 30, tzinfo=weather.SEATTLE).timestamp())

    def forecast(*coordinates, planned, duration):
        assert planned.hour == 6 and duration == 180
        return dict(W, solar={'sunrise': [sunrise], 'sunset': [sunset]})

    monkeypatch.setattr(recommend, 'get_weather', forecast)
    monkeypatch.setattr(weather, 'get_weather', forecast)
    query = dict(duration_minutes=180, starting_location='UW Seattle', theme='sunrise', planned_at='2026-11-24T06:45')
    with app.app.test_client() as client:
        result = client.get('/search', query_string=query)
        assert result.status_code == 200
        assert result.data.index(b'Denny Blaine Park') < result.data.index(b'General Park')
        assert b'Strong location match (sunrise)' in result.data
        assert b'Location reference photo' in result.data
        assert b'overlaps the sunrise photo window' in result.data
        assert b'data-planned-at="2026-11-24T06:45"' in result.data
        detail = client.get('/spot/120', query_string=dict(theme='sunrise', planned_at=query['planned_at'], duration_minutes=180))
        assert b'overlaps the sunrise photo window' in detail.data
        assert client.get('/search', query_string=dict(query, planned_at='wrong')).status_code == 400
    assert "'original_candidates': 2" in caplog.text
    assert "'successful_image_searches': 2" in caplog.text
    assert "'final_recommendations': 2" in caplog.text


def test_all_requested_themes_can_use_verified_reference_images(monkeypatch):
    lat, lon = recommend.STARTS['UW Seattle']
    photo = dict(asset='reference', source='https://commons.wikimedia.org/wiki/File:Test.jpg',
                 author='Photographer', license='CC BY 4.0', provider='Wikimedia Commons', theme_match=False)
    monkeypatch.setattr(parks, 'get_spots', lambda: [dict(S, latitude=lat, longitude=lon)])
    monkeypatch.setattr(recommend, 'get_weather', lambda *args: W)
    monkeypatch.setattr(photos, 'latest', lambda spot, theme, stats=None: photo)
    with app.app.test_client() as client:
        for theme in ('sunrise', 'sunset', 'nature', 'mountains', 'skyscrapers', 'rainy scene'):
            result = client.get('/search', query_string=dict(duration_minutes=180, theme=theme,
                                                              starting_location='UW Seattle'))
            assert result.status_code == 200 and b'/location-photo/reference' in result.data
            assert b'Photographer' in result.data and b'Location reference photo' in result.data
