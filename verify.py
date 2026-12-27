#!/usr/bin/env python3
"""Independent verification. Does not import app, build, indicator maps, or generated values.
Analysis IDs and operands are read from the browser's embedded test descriptors only.
"""
from pathlib import Path
from decimal import Decimal
from collections import Counter
from statistics import median
import csv, json, re, os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parent
ART=(ROOT/'out'/'WHO-AFRO-Offline.html').resolve()
COUNTRY_SCOPE=set('AGO BEN BWA BFA BDI CPV CMR CAF TCD COM COG CIV COD GNQ ERI ETH GAB GMB GHA GIN GNB KEN LSO LBR MDG MWI MLI MRT MUS MOZ NAM NER NGA RWA STP SEN SYC SLE ZAF SSD SWZ TZA TGO UGA ZMB ZWE DZA'.split())
RAW={}
for path in (ROOT/'raw').glob('*.csv'):
 with path.open(encoding='utf-8-sig',newline='') as f:
  records=list(csv.DictReader(f)); series={}
  for row in records:
   if row['TimeDimType']!='ANNUAL' or row['SpatialDimType']!='COUNTRY' or (row['SexDim'],row['AgeDim'])!=('_T','_T'): continue
   assert row['SpatialDim']==row['ADMIN_0_ISO3_CODE'] and row['TimeDim']==row['YEAR']
   year=int(row['TimeDim']); iso=row['SpatialDim']; value=row['NumericValue']; index=(iso,year)
   if year<2000 or not value or (path.stem=='dpc0117' and Decimal(value)==0):continue
   assert index not in series
   series[index]=Decimal(value)
 RAW[path.stem]=series
assert len(RAW)==12

def calculate(code,kind,args):
 d=RAW[code]
 if kind=='change':
  c,a,b=args
  return d[c,b]-d[c,a]
 if kind=='break':
  c,a,b=args
  candidates={y:d[c,y]-d[c,y-1] for k,y in d if k==c and (c,y-1) in d}
  assert a+1==b and all(abs(q)<=abs(candidates[b]) for q in candidates.values())
  assert b==max(y for y,q in candidates.items() if abs(q)==abs(candidates[b]))
  return candidates[b]
 if kind=='peer':
  c,k,y=args
  return d[c,y]-d[k,y]
 if kind=='dose':
  c,y=args
  return RAW['dpc0112'][c,y]-RAW['dpc0118'][c,y]
 if kind in ['median','range','concentration']:
  y=args[-1]; a=sorted([val for (iso,year),val in d.items() if year==y and iso in COUNTRY_SCOPE])
  if kind=='median':return d[args[0],y]-median(a)
  if kind=='range':return max(a)-min(a)
  return Decimal(100)*sum(a[-3:])/sum(a)
 if kind=='panel':
  y0,y1,down=args
  panel={c:d[c,y1]-d[c,y0] for c in COUNTRY_SCOPE if (c,y0) in d and (c,y1) in d}
  return Decimal(100)*sum((x<0 if down else x>0) for x in panel.values())/len(panel)
 raise ValueError(kind)

PARSE=re.compile(r'^[−\-]?[0-9,]+(?:\.[0-9]+)?$')
checks=[]
def compare(text, expected, label):
 text=text.strip()
 assert PARSE.fullmatch(text),(label,text)
 actual=Decimal(text.replace(',','').replace('−','-')); expected=Decimal(str(expected)); assert abs(actual-expected)<=Decimal('0.00000051'), (label,text,expected)
 checks.append({'figure':label,'rendered':text,'independent':str(expected)})

screens=['overview','series','compare','sim','analysis','sources']
sc_dir=ROOT/'out'/'screenshots';sc_dir.mkdir(exist_ok=True)
with sync_playwright() as p:
 configured=os.getenv('CHROME_EXECUTABLE')
 chrome=Path('/opt/google/chrome/chrome')
 b=p.chromium.launch(executable_path=configured or (str(chrome) if chrome.exists() else None),args=['--no-sandbox'])
 print('Browser Chromium:',b.version,flush=True)
 ctx=b.new_context(viewport={'width':1440,'height':1050},device_scale_factor=1,offline=True)
 page=ctx.new_page(); js_errors=[]; network=[]; console_errors=[]
 page.on('pageerror', lambda e:js_errors.append(str(e))); page.on('request',lambda r:network.append(r.url) if r.url.startswith(('http:','https:','ws:','wss:')) else None); page.on('console',lambda x:console_errors.append(x.text) if x.type=='error' else None)
 page.goto(ART.as_uri()); page.wait_for_selector('#ov-egy'); assert page.locator('html').get_attribute('dir')=='rtl'
 descriptors=page.evaluate("JSON.parse(document.querySelector('#snapshot').textContent).analyses.map(({id,kind,code,params})=>({id,kind,code,params}))")
 assert len(descriptors)==175 and [i['id'] for i in descriptors]==list(range(1,176)); compare_by_id={x['id']:x for x in descriptors}
 assert len({(x['kind'],x['code'],tuple(x['params'])) for x in descriptors})==len(descriptors)
 def screen(k):
  page.locator(f'button[data-screen={k}]').click()
  assert page.locator(f'button[data-screen={k}]').get_attribute('aria-current')=='page'
  assert page.locator('#pane-title').is_visible()
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 def sel(k,x):
  page.locator('#'+k).select_option(str(x))
  assert page.locator('#'+k).input_value()==str(x)
 def text(k,t):page.locator('#'+k).fill(str(t))
 def screenshot(k,lang):
  page.evaluate('document.activeElement.blur()')
  if k=='overview':page.evaluate('window.scrollTo(0,0)')
  else:page.evaluate("document.querySelector('#content').scrollIntoView({block:'start'})")
  page.screenshot(path=sc_dir/f'{lang}-{screens.index(k)+1:02}-{k}.png',animations='disabled')
 def explain_test():
  count=page.evaluate("""() => {let n=0;for (const q of document.querySelectorAll('details.ex')) {if (!q.parentElement.closest('.analysis, .guide')){const z=q.querySelector('summary');z.click();if(!q.open||!q.querySelector('p').innerText.trim())throw new Error('Inaccessible explanation');z.click();if(q.open)throw new Error('Cannot close explanation');n++;}}return n;}""")
  assert count>=3
 for lang in ['ar','en']:
  if lang=='ar':
   sel('lang','en'); sel('lang','ar')
  else:
   sel('lang','en');page.reload();page.wait_for_selector('#ov-egy');assert page.locator('#lang').input_value()=='en'
  assert page.locator('html').get_attribute('dir')==('rtl' if lang=='ar' else 'ltr')
  for k in screens:
   screen(k)
   # Selectors persist between screens; align baseline for each screen-specific test.
   if k!='overview' and k not in ['analysis','sources']:
    sel('indicator','dpc9011');sel('country','EGY')
   if k=='overview':
    for loc,code,c,y in [('ov-egy','dpc9011','EGY',2023),('ov-mar','dpc9011','MAR',2023),('ov-zaf','dpc0118','ZAF',2025)]:
     compare(page.locator(f'#{loc} bdi').inner_text(),RAW[code][c,y],f'{lang} overview {code} {c} {y}')
   if k=='series':
    sel('period','5'); sel('period','10'); sel('period','all')
    compare(page.locator('[data-series-year="2000"] bdi').inner_text(),RAW['dpc9011']['EGY',2000],lang+' series dpc9011 EGY 2000')
    for code in RAW:
     sel('indicator',code)
     vals=page.locator('#country option').evaluate_all('(el)=>el.map(x=>x.value)')
     assert vals[0]==('EGY' if code=='dpc9011' else 'ZAF' if 'ZAF' in vals else vals[0]); sel('country',vals[-1]); assert page.locator('.chart svg').count()==1
    sel('indicator','dpc0117');sel('country','SSD');assert '2024' in page.locator('#gap-list').inner_text();assert page.locator('[data-series-year="2024"]').count()==0
    sel('indicator','mch6203');sel('country','ZAF');assert '2024' in page.locator('#gap-list').inner_text();assert page.locator('[data-series-year="2024"]').count()==0
    sel('indicator','dpc9011');sel('country','EGY')
   if k=='compare':
    sel('second','SDN');sel('year',2021)
    compare(page.locator('#compare-number').inner_text(),RAW['dpc9011']['EGY',2021]-RAW['dpc9011']['SDN',2021],lang+' comparison dpc9011 EGY minus SDN 2021')
    sel('indicator','dpc0100');sel('country','ZAF');sel('second','NAM');sel('year',2014);assert page.locator('#compare-number').count()==0
    sel('indicator','dpc9011');sel('country','EGY');sel('second','MAR');sel('year',2023)
    compare(page.locator('#compare-number').inner_text(),RAW['dpc9011']['EGY',2023]-RAW['dpc9011']['MAR',2023],lang+' comparison dpc9011 EGY minus MAR 2023')
   if k=='sim':
    for code,d in RAW.items():
     sel('indicator',code); choose='EGY' if code=='dpc9011' else 'ZAF';sel('country',choose); y=max(y for c,y in d if c==choose); base=d[choose,y]; step=Decimal('0.5') if base<Decimal('98') else Decimal('-0.5'); target=base+step*6; goal=target.quantize(Decimal('0.001'))
     text('step',step);text('goal',goal);text('horizon',3);page.locator('#run').click()
     compare(page.locator('#forward-number').inner_text(),base+step*3,f'{lang} scenario forward {code} {choose} {y}->{y+3}')
     compare(page.locator('#reverse-number').inner_text(),(goal-base)/3,f'{lang} scenario reverse {code} {choose} {y}->{y+3}')
    text('horizon',0);page.locator('#run').click();assert page.locator('.error').is_visible()
    sel('indicator','dpc0118');sel('country','ZAF');text('step',1000);text('goal',101);text('horizon',3);page.locator('#run').click();assert page.locator('.error').count()==2
    sel('indicator','dpc9011');sel('country','EGY');text('step','.2');text('goal','61.5');text('horizon',3);page.locator('#run').click()
   if k=='analysis':
    section_options=page.locator('#section option').evaluate_all('(el)=>el.map(x=>x.value)')
    assert len(section_options)==8
    for opt in section_options[1:]:sel('section',opt);assert 0<page.locator('details.analysis').count()<175
    sel('section','all');text('search','NOT_FOUND_001');assert page.locator('details.analysis').count()==0
    text('search','EGY');assert page.locator('details.analysis').count()>=7
    text('search','');assert page.locator('details.analysis').count()==175
    actual=page.evaluate("""() => [...document.querySelectorAll('details.analysis')].map(a=>{ const button=a.querySelector(':scope>summary'); button.click(); if(!a.open) throw new Error('Analysis did not open'); const val=a.querySelector('[data-result]'); if(!val.getClientRects().length) throw new Error('Result not rendered'); const help=a.querySelector('.ex summary');help.click(); if(!help.parentNode.open) throw new Error('Missing analysis help'); const text=val.innerText; help.click();button.click();if(a.open)throw new Error('Analysis did not close');return {id:+a.dataset.analysis,text}; })""")
    assert len(actual)==175
    for d in actual:
     op=compare_by_id[d['id']];compare(d['text'],calculate(op['code'],op['kind'],op['params']),f'{lang} analysis {d["id"]:03d} {op["kind"]} {op["code"]} {op["params"]}')
    page.locator('#analysis-1>summary').click()
   if k=='sources':
    assert page.locator('details.guide').count()==12
    for d in page.locator('details.guide').all():
     d.locator('summary').first.click();assert d.get_attribute('open') is not None;assert d.locator('code').count()==3; nested=d.locator('.ex summary');nested.click();assert d.locator('.ex').get_attribute('open') is not None;nested.click();d.locator('summary').first.click()
   explain_test();screenshot(k,lang)
   print(lang,k,'ok',flush=True)
  page.keyboard.press('Tab')
 for lang in ['ar','en']:
  screen('overview');sel('lang',lang);page.set_viewport_size({'width':390,'height':844});screen('series');assert page.locator('.chart svg').is_visible();page.evaluate("document.querySelector('.panel').scrollIntoView({block:'start'})");page.screenshot(path=sc_dir/f'{lang}-mobile-series.png',animations='disabled');page.set_viewport_size({'width':1440,'height':1050})
 assert not js_errors and not console_errors and not network,(js_errors,console_errors,network)
 (ROOT/'out'/'CHECKS.json').write_text(json.dumps({'browser':b.version,'js_errors':js_errors,'console_errors':console_errors,'external_requests':network,'checked':checks,'tests':{'screens':12,'analysis_opens':350,'screenshot_count':14}},ensure_ascii=False,indent=2),encoding='utf8')
 print(f'{len(checks)} raw-to-rendered numeric checks passed; zero JavaScript errors, console errors or external requests.',flush=True);b.close()
