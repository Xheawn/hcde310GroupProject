import requests, time
URL='https://services.arcgis.com/ZOyb2t4B0UYuYNYH/arcgis/rest/services/Viewpoints/FeatureServer/0/query'
_cache=(0,[])
def get_spots():
    global _cache
    if time.monotonic()-_cache[0]<900 and _cache[1]: return _cache[1]
    spots={}; offset=0
    while True:
        r=requests.get(URL,params=dict(where='1=1',outFields='OBJECTID,NAME,ADDRESS',outSR=4326,returnGeometry='true',f='geojson',resultRecordCount=2000,resultOffset=offset,orderByFields='OBJECTID'),timeout=12); r.raise_for_status(); data=r.json()
        if 'error' in data: raise ValueError('Viewpoints service error')
        features=data['features']
        for f in features:
            try:
                p=f['properties']; lon,lat=f['geometry']['coordinates'][:2]; ident=int(p['OBJECTID'])
                if not p['NAME'] or not (-90<=lat<=90 and -180<=lon<=180): continue
                spots[ident]=dict(id=ident,name=p['NAME'],address=p.get('ADDRESS') or 'Address unavailable',latitude=lat,longitude=lon,theme_tags=[])
            except (KeyError,TypeError,ValueError,IndexError): continue
        if not data.get('exceededTransferLimit'): break
        if not features or offset>=20000: raise ValueError('Incomplete viewpoint response')
        offset+=len(features)
    _cache=(time.monotonic(),list(spots.values())); return _cache[1]
