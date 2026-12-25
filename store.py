import json, os, tempfile
from pathlib import Path
from decimal import Decimal, InvalidOperation
FIELDS=('fragrance','retailer','price','ml','concentration','tester','status','returns','notes','url')
def validate(row):
    r={k:str(row.get(k,'')).strip() for k in FIELDS}
    if not r['fragrance'] or not r['retailer']: raise ValueError('Fragrance and retailer are required.')
    for k in ('price','ml'):
        try: n=Decimal(r[k])
        except InvalidOperation: raise ValueError(k+' must be numeric')
        if not n.is_finite() or n<0 or (k=='ml' and n==0): raise ValueError('Invalid '+k)
    if r['status'] not in ('Untested','Approved','Rejected'): raise ValueError('Invalid status')
    if r['url'] and not r['url'].startswith(('https://','http://')): raise ValueError('Use an HTTP(S) URL')
    return r
def unit_price(r): return Decimal(r['price'])/Decimal(r['ml'])
def load(path):
    if not path.exists(): return []
    return [validate(r) for r in json.loads(path.read_text(encoding='utf-8'))]
def save(path, rows):
    data=json.dumps([validate(r) for r in rows],indent=2,ensure_ascii=False)
    fd,tmp=tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd,'w',encoding='utf-8') as f: f.write(data)
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
