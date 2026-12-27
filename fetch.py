from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import requests,json,csv,io,collections,datetime,hashlib
ROOT=Path(__file__).resolve().parent
CODES='dpc0112 dpc0118 dpc0114 dpc0116 dpc0117 dpc9011 hss0899 mch6203 mch6201 dpc0100 jmpw001 dpc0099'.split()
def fetch(c):
 base='https://data.afro.who.int/app-ckan/api/3/action/package_show?id='+c
 p=requests.get(base,timeout=20);p.raise_for_status();d=p.json()['result']; r=d['resources'][0]; u=r['url']; assert u.startswith('https://data.afro.who.int/'); v=requests.get(u,timeout=25);v.raise_for_status(); raw=v.content; reader=csv.DictReader(io.StringIO(v.text.lstrip('\ufeff'))); rows=list(reader); assert len(rows)>50
 meta={k:d[k] for k in ['name','title','notes','license_id','license_title','license_url','version','metadata_modified']};meta.update(resource_url=u,metadata_url=base,accessed=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d UTC'),sha256=hashlib.sha256(raw).hexdigest(),headers=reader.fieldnames)
 for e in d.get('extras',[]):
  if e['key'] in ['data_source','unit','indicator_code','frequency','disaggregation','dimension','data_source_name','measure_unit']:meta[e['key']]=e['value']
 (ROOT/'raw'/f'{c}.csv').write_bytes(raw);(ROOT/'raw'/f'{c}.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2)); key=[x for x in reader.fieldnames if 'ISO3' in x.upper()];print(c,len(rows),meta['license_id'],d['title'],u,'\n',reader.fieldnames, '\n',rows[0], '\n',d.get('extras',[])[:4], '\n',reader.fieldnames[:2],{k:collections.Counter(t[k] for t in rows).most_common(9) for k in key},flush=True)
if __name__=='__main__':
 (ROOT/'raw').mkdir(exist_ok=True)
 with ThreadPoolExecutor(max_workers=6) as ex:list(ex.map(fetch,CODES))
