import json,os,tempfile
from pathlib import Path
from datetime import datetime
from threading import RLock
PATH=Path(__file__).with_name('favorites.json'); lock=RLock()
def read():
    with lock:
        if not PATH.exists(): return []
        data=json.loads(PATH.read_text())['favorites']
        if not isinstance(data,list) or any(not isinstance(x,dict) or not isinstance(x.get('spot_id'),int) or not isinstance(x.get('saved_at'),str) for x in data): raise ValueError('Invalid favorites')
        return data
def update(ident,add):
    with lock:
        rows=read()
        if add and not any(x['spot_id']==ident for x in rows): rows.append(dict(spot_id=ident,saved_at=datetime.now().astimezone().isoformat()))
        if not add: rows=[x for x in rows if x['spot_id']!=ident]
        with tempfile.NamedTemporaryFile(mode='w',dir=PATH.parent,delete=False) as f:
            json.dump({'favorites':rows},f,indent=2); name=f.name
        os.replace(name,PATH)
