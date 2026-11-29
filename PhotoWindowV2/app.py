from datetime import datetime
import logging

from flask import Flask,Response,abort,render_template,request,redirect,url_for
import requests, parks,weather,recommend,storage,photos
app=Flask(__name__)
app.logger.setLevel(logging.INFO)
ERRORS=(requests.RequestException,ValueError,KeyError,TypeError,OSError)
def error(message,status=503): return render_template('error.html',message=message),status


def planned_time():
    raw = request.args.get('planned_at', '')
    if not raw:
        return None
    value = datetime.strptime(raw, '%Y-%m-%dT%H:%M').replace(tzinfo=weather.SEATTLE)
    # Reject the missing local hour when Seattle switches to daylight time.
    if datetime.fromtimestamp(value.timestamp(), weather.SEATTLE) != value:
        raise ValueError('Invalid local time')
    return value


@app.get('/')
def index(): return render_template('index.html',starts=recommend.STARTS,themes=recommend.THEMES)
@app.get('/search')
def search():
    citywide = request.args.get('search_area') == 'citywide'
    try:
        duration=int(request.args.get('duration_minutes','')); theme=request.args.get('theme','').strip(); start=request.args.get('starting_location')
        if not 1<=duration<=1440 or not 1<=len(theme)<=200 or start not in recommend.STARTS: raise ValueError()
        planned = planned_time()
    except ValueError: return error('Please check your selections and try again.',400)
    stats = recommend.SearchStats()
    try:
        locations = parks.get_spots()
    except ERRORS as exc:
        app.logger.warning('Search failed provider=seattle_viewpoints error=%s', type(exc).__name__)
        return error('Unable to load recommendations. Please try again later.')
    spots = recommend.rank(locations, duration, theme, start, lambda spot: photos.latest(spot, theme, stats=stats),
                           citywide=citywide, planned=planned, stats=stats)
    metrics = dict.fromkeys(('original_candidates', 'within_area', 'location_theme_matches', 'photo_theme_matches',
                            'photo_candidates_checked', 'successful_image_searches', 'photo_unavailable',
                            'photo_unresolved', 'api_errors', 'api_deferred', 'final_recommendations'), 0)
    metrics.update(stats.counts)
    app.logger.info('Recommendation search start=%s duration=%s theme=%r citywide=%s stats=%s',
                    start, duration, theme, citywide, metrics)
    return render_template('results.html',spots=spots,duration=duration,theme=theme,start=start,citywide=citywide,
                           planned=planned, planned_at=planned.strftime('%Y-%m-%dT%H:%M') if planned else None,
                           image_search_incomplete=bool(metrics['photo_unresolved']))
@app.get('/location-photo/<asset_id>')
def location_photo(asset_id):
    asset = photos.get_image(asset_id)
    if asset is None:
        abort(404)
    image, mime = asset
    return Response(image, mimetype=mime, headers={'Cache-Control': 'public, max-age=900'})

@app.get('/spot/<int:spot_id>')
def spot(spot_id):
    theme = request.args.get('theme', '').strip()[:200]
    try:
        planned = planned_time()
        duration = int(request.args.get('duration_minutes', '60')) if planned else 0
        if planned and not 1 <= duration <= 1440:
            raise ValueError('Invalid duration')
    except ValueError:
        return error('Please check the planned date, time, and duration.',400)
    try:
        s=next((s for s in parks.get_spots() if s['id']==spot_id),None)
        if s is None: return error('This photography location is currently unavailable.',404)
    except ERRORS: return error('Unable to load location details. Please try again later.')
    try:
        coordinates = s['latitude'], s['longitude']
        forecast = weather.get_weather(*coordinates, planned=planned, duration=duration) if planned else weather.get_weather(*coordinates)
    except ERRORS as exc:
        app.logger.warning('Location forecast unavailable provider=open_meteo spot_id=%s error=%s', spot_id, type(exc).__name__)
        forecast = None
    s = dict(s, weather=forecast, photo=photos.latest(s,theme),
             timing=weather.assess_light(forecast, planned, duration, recommend.preferences(theme)))
    return render_template('spot.html',s=s,spots=[s],theme=theme)
@app.get('/favorites')
def favorites():
    try:
        rows=storage.read(); lookup={s['id']:s for s in parks.get_spots()} if rows else {}
        return render_template('favorites.html',rows=rows,lookup=lookup)
    except ERRORS: return error('Unable to load favorites. Existing data has not been overwritten.')
@app.post('/favorites/add')
@app.post('/favorites/remove')
def change():
    try: ident=int(request.form['spot_id'])
    except (ValueError,KeyError): return error('Invalid location identifier.',400)
    try:
        add=request.path.endswith('/add')
        if add and not any(s['id']==ident for s in parks.get_spots()): return error('Location unavailable.',404)
        storage.update(ident,add)
    except ERRORS: return error('Unable to update favorites. Please try again.')
    return redirect(url_for('favorites',notice='Added to Favorites' if add else 'Removed from Favorites'),code=303)
if __name__=='__main__': app.run()
