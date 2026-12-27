from pathlib import Path
from collections import defaultdict,Counter
from decimal import Decimal, ROUND_HALF_UP
import csv,json,statistics
from indicators import IND, COUNTRIES, MEMBERS, SECTIONS
ROOT=Path(__file__).resolve().parent
R=ROOT/'raw'; results={}; audit={}; sections={}; evidence=[]
def J(x):return json.dumps(x,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('\u2028','\\u2028')
def D(x):return Decimal(str(x))
def fmt(x):
 x=D(x); q=x.quantize(D('0.000001'),rounding=ROUND_HALF_UP); return (f'{q:,.6f}'.rstrip('0').rstrip('.') if q else '0')
def emit(section,code,kind,params,h, formula, val, units,a,b,scope):
 sections.setdefault(section,[]).append(dict(code=code,kind=kind,params=params,title=h,formula=formula,val=fmt(val),unit=units,assumption=a,conclusion=b,scope=scope))
def title(c): return COUNTRIES[c]
def paired(c,d,ph1,ph2): return [f'{title(c)[0]} {ph1} {title(d)[0]}',f'{title(c)[1]} {ph2} {title(d)[1]}']
ASS={
'change':['Same definition at both endpoints. Intermediate years do not enter this difference.','التعريف نفسه في السنتين. السنوات الوسطى لا تدخل في هذا الفرق.'],
'break':['Only adjacent years with national totals are compared. A sharp change does not identify its cause.','تُقارن السنوات المتتالية ذات الإجماليات الوطنية فقط. القفزة لا تكشف السبب.'],
'peer':['National totals from the same indicator and year; no adjustment for population or composition.','قيم وطنية لنفس المؤشر والسنة، بلا تعديل حسب عدد السكان أو التركيبة.'],
'median':['One vote per reporting AFRO member, not a population-weighted regional rate.','وزن متساوٍ لكل بلد مُبلّغ في إقليم أفريقيا، دون ترجيح بعدد السكان.'],
'panel':['Only countries with a usable value at both endpoints; each counts once. No within-period extrapolation.','البلدان التي لديها قيمة صالحة في السنتين فقط؛ كل بلد يُحسب مرة واحدة. لا استقراء للسنوات الوسطى.'],
'mass':['The denominator includes only single-country AFRO member rows with non-missing reported counts. Different reporting and testing systems affect shares.','المقام يشمل البلدان الأعضاء ذات الأعداد المتاحة فقط، دون إدخال المجاميع. اختلاف نظم الإبلاغ والفحص يؤثر على الحصص.'],
'dose':['Same year and country. Estimates are not linked individual records; the gap is not a measured dropout rate.','البلد والسنة نفسيهما. التقديرات لا تربط سجلات الأطفال، لذلك الفرق ليس معدل تسرّب مقاساً.']}
for k,sect,en,ar,u,direction,de,da in IND:
 with (R/f'{k}.csv').open(encoding='utf-8-sig',newline='') as f: rows=list(csv.DictReader(f))
 m=json.loads((R/f'{k}.json').read_text()); assert m['license_id']=='cc-by'; assert len({r['IndicatorCode'] for r in rows})==1
 data=defaultdict(dict); seen=set(); skipped=Counter(); known_origin=sorted({r['DATA_SOURCE'] for r in rows if r.get('DATA_SOURCE')}); assert all(r['NumericType']=='A' and r['UnitMult']=='0' for r in rows)
 for r in rows:
  c=r['ADMIN_0_ISO3_CODE']; y=int(r['YEAR']);
  if not(r['SpatialDimType']=='COUNTRY' and r['TimeDimType']=='ANNUAL' and r['AgeDim']==r['SexDim']=='_T' and r['SpatialDim']==c and r['TimeDim']==r['YEAR'] and c in COUNTRIES): skipped['not_single_national_total']+=1; continue
  assert (c,y) not in seen; seen.add((c,y));
  if y<2000: skipped['before2000']+=1; continue
  if not r['NumericValue'].strip(): skipped['blank']+=1; continue
  v=D(r['NumericValue']); assert v.is_finite() and v>=0 and (u!='percent' or v<=100) and (u!='cases' or v==int(v)); data[c][y]=v
 if k=='dpc0117':
  for c,t in list(data.items()):
   for y,v in list(t.items()):
    if v==0:
     assert not any(year<y and val>0 for year,val in t.items())
     del t[y];skipped['zero_unconfirmed']+=1
 data={c:t for c,t in data.items() if t}; latest=max(y for t in data.values() for y in t); series_end=max(y for _,y in seen); all_years=range(2000,series_end+1)
 measure=['historical published estimate','تقدير تاريخي منشور'] if u!='cases' else ['historical published count','عدد تاريخي منشور']
 if k=='hss0899': known_origin=['WHO Global Health Expenditure Database (identified in the resource path and catalogue; row source field absent)']
 if k=='dpc9011': known_origin=['IHME Global Burden of Disease (the WHO AFRO file labels this IHME_GBD)']
 audit[k]={'raw':len(rows),'used':sum(map(len,data.values())),'excluded':dict(skipped),'countryCount':len(data),'countryCodes':list(data),'first':2000,'last':series_end,'latest':latest,'blanksByYear':{y:sum(y not in data.get(c,{}) for c in MEMBERS) for y in all_years},'benchmarkCount':len([c for c in MEMBERS if latest in data.get(c,{})]),'unitCsv':sorted({r['UnitDim'] for r in rows})}
 focus=next(c for c in COUNTRIES if c in data and latest in data[c]);
 results[k]=dict(key=k,section=sect,name=[en,ar],unit=u,direction=direction,description=[de,da],origin=known_origin,metadata=m,measure=measure,focus=focus,**audit[k],values={c:{y:float(v) for y,v in t.items()} for c,t in data.items()})
 def diff(c,y0,y1):
  a,b=data[c][y0],data[c][y1]; v=b-a; n1,n2=title(c); result='pp' if u=='percent' else u
  goal=' The newer value is below the baseline, so the earlier coverage level has not been restored.' if direction>0 and u=='percent' and v<0 else (' Higher spending share alone cannot show better care.' if k=='hss0899' else (' A smaller reported count may reflect changes in transmission, testing or reporting.' if k=='dpc0100' and v<0 else (' The lower estimate indicates less estimated risk per unit of exposure, not fewer people at risk.' if k=='dpc0099' and v<0 else '')))
  ga=' لم تعد التغطية إلى مستوى سنة المقارنة.' if direction>0 and u=='percent' and v<0 else (' ارتفاع حصة الإنفاق لا يكفي لإثبات تحسّن الرعاية.' if k=='hss0899' else (' انخفاض العدد المبلّغ عنه لا يحدد أثر انتقال العدوى أو الفحص أو الإبلاغ.' if k=='dpc0100' and v<0 else (' الانخفاض يدل على تراجع الخطر المقدّر لكل وحدة تعرض، لا على انخفاض عدد المعرّضين للخطر.' if k=='dpc0099' and v<0 else '')))
  if not goal:
   if direction==1 and k=='dpc9011': goal=' Expected years in full health '+('increased between the endpoints.' if v>0 else ('fell between the endpoints.' if v<0 else 'did not change between the endpoints.')); ga=' سنوات الصحة الكاملة المتوقعة '+('زادت بين السنتين.' if v>0 else ('انخفضت بين السنتين.' if v<0 else 'لم تتغير بين السنتين.'))
   elif direction==1: goal=' '+('A larger share of the target population was reached.' if v>0 else ('A smaller share of the target population was reached.' if v<0 else 'The later share shows no net gain.'));ga=' '+('وصلت الخدمة إلى حصة أكبر من السكان المستهدفين.' if v>0 else ('وصلت الخدمة إلى حصة أصغر من السكان المستهدفين.' if v<0 else 'لم ترتفع حصة التغطية الصافية.'))
   elif direction==-1: goal=' '+('The later estimate indicates lower risk than at the baseline.' if v<0 else ('The later estimate does not show lower risk than at the baseline.' if v>=0 else ''));ga=' '+('يشير التقدير الأحدث إلى خطر أقل من سنة المقارنة.' if v<0 else 'لا يشير التقدير الأحدث إلى خطر أقل من سنة المقارنة.')
   else: goal=' A higher reported count is not proof of higher transmission.';ga=' العدد المبلّغ عنه وحده لا يثبت زيادة انتقال العدوى.'
  emit('geo' if k=='dpc9011' and c in ['EGY','MAR','SDN'] else sect,k,'change',[c,y0,y1],[f'{n1}: change since {y0}',f'{n2}: التغير منذ {y0}'],f'{fmt(b)} − {fmt(a)}',v,result,ASS['change'],[goal.strip(),ga.strip()],f'{c} · {y0} → {y1}')
 def brk(c):
  t=data[c]; options=[(abs(t[y]-t[y-1]),y) for y in t if y-1 in t and y>=2001]
  if not options:return
  _,y=max(options); v=t[y]-t[y-1]; en,ar=title(c)
  info=(['A sudden step dominates the local history; a smooth trend would conceal it. Investigate reporting or events around these years before forecasting.','تغلب قفزة حادة على السجل المحلي؛ الاتجاه السلس يخفيها. افحص الإبلاغ والأحداث في هاتين السنتين قبل التنبؤ.'] if v else ['No adjacent change was found, so this series does not establish a direction.','لم يظهر تغير بين السنوات المتجاورة، لذا لا يثبت هذا السجل اتجاهاً.'])
  emit('geo' if k=='dpc9011' and c=='EGY' else sect,k,'break',[c,y-1,y],[f'{en}: largest annual break',f'{ar}: أكبر تغير سنوي'],f'{fmt(t[y])} − {fmt(t[y-1])}',v,'pp' if u=='percent' else u,ASS['break'],info,f'{c} · {y-1} → {y}')
 def peer(c,d,y):
  a,b=data[c][y],data[d][y]; v=a-b
  if u=='cases': tip=['The higher total reflects more confirmed cases recorded, not an equivalent difference in individual risk.','العدد الأعلى يعني حالات مؤكدة مُسجّلة أكثر، وليس فرقاً مماثلاً في الخطر الفردي.']
  elif k=='hss0899':tip=['The two economies allocate different shares; this does not rank health systems by care quality.','تختلف حصة الإنفاق بين الاقتصادين؛ هذا لا يرتب جودة الرعاية.']
  elif v==0:tip=['These values tie at the published precision; neither country leads on this measure.','تعادل البلدان بدقة المصدر؛ لا يتقدم أحدهما في هذا المؤشر.']
  elif direction*v>0:tip=[f'{title(c)[0]} has the more favourable level on this measure, not necessarily a better health system overall.',f'مستوى {title(c)[1]} أفضل في هذا المؤشر، وليس بالضرورة في النظام الصحي كله.']
  else:tip=[f'{title(d)[0]} has the more favourable level on this measure, not necessarily a better health system overall.',f'مستوى {title(d)[1]} أفضل في هذا المؤشر، وليس بالضرورة في النظام الصحي كله.']
  emit('geo' if k=='dpc9011' else sect,k,'peer',[c,d,y],paired(c,d,'compared with','مقارنةً بـ'),f'{fmt(a)} − {fmt(b)}',v,'pp' if u=='percent' else u,ASS['peer'],tip,f'{c} / {d} · {y}')
 if k=='dpc9011': ordered=[c for c in ('EGY','MAR','ZAF','SDN','DZA','SSD') if c in data]
 else: ordered=[c for c in ('ZAF','SSD','ETH','DZA','NAM','BWA','NGA','KEN','GHA','CIV') if c in data and latest in data[c]]
 for c in ordered[:4]:
  t=data[c]; first=2019 if 2019 in t and latest>2019 else min(t); diff(c,first,latest)
 brk(focus)
 if len(ordered)>1: brk(ordered[1]); peer(focus,ordered[1],latest)
 if len(ordered)>2: peer(focus,ordered[2],latest)
 if k=='dpc9011': peer('EGY','SDN',latest); diff('EGY',2000,latest)
 a=[(t[latest],c) for c,t in data.items() if c in MEMBERS and latest in t]; a.sort(); n=len(a); lo,hi=a[0],a[-1]; mid=statistics.median(a1 for a1,_ in a); x=data[focus][latest]; gap=x-mid; central=(f'({fmt(a[n//2-1][0])} + {fmt(a[n//2][0])}) ÷ 2' if n%2==0 else fmt(a[n//2][0])); q=title(focus)
 emit(sect,k,'median',[focus,latest],[f'{q[0]}: gap to AFRO reporting-country median',f'{q[1]}: الفرق عن وسيط بلدان الإقليم المبلّغة'],f'{fmt(x)} − ({central})',gap,'pp' if u=='percent' else u,ASS['median'],['The country is '+('above' if gap>0 else ('below' if gap<0 else 'at'))+' the typical reporting-country value. This is not a regional population average.','قيمة البلد '+('أعلى من' if gap>0 else ('أقل من' if gap<0 else 'تساوي'))+' القيمة الوسطية بين البلدان المبلّغة. هذا ليس متوسطاً مرجحاً بالسكان.'],f'{focus} / AFRO · {latest} · n={n}')
 spread=hi[0]-lo[0]
 emit(sect,k,'range',[latest],[f'Reporting-country spread: {title(hi[1])[0]} vs {title(lo[1])[0]}',f'المدى بين البلدان المبلّغة: {title(hi[1])[1]} مقابل {title(lo[1])[1]}'],f'{fmt(hi[0])} − {fmt(lo[0])}',spread,'pp' if u=='percent' else u,ASS['median'],['The endpoints show how much variation a single regional midpoint hides; the range is not a measure of the share of people at either extreme.','يوضح الطرفان حجم التفاوت الذي تخفيه القيمة الوسطية للإقليم؛ ولا يقيس المدى حصة السكان عند أي من الطرفين.'],f'AFRO · {latest} · n={n}')
 for y0 in (2015,2019,2021):
  if latest<=y0:continue
  panel={c:(t[y0],t[latest]) for c,t in data.items() if c in MEMBERS and y0 in t and latest in t}; n=len(panel); up=sum(b>a for a,b in panel.values()); down=sum(b<a for a,b in panel.values()); equal=n-up-down
  if not n:continue
  count=down if direction==-1 else up; w=D(100)*count/n
  if count>n/2: insight=['The change was broad across the matched countries, not limited to a minority. Its size still varies by country.','شمل اتجاه التغير أغلبية البلدان المطابقة، ولم يقتصر على أقلية. وظل حجم التغير متفاوتاً.']
  else: insight=['There is no majority shift in this direction among countries with both endpoints. A single regional movement would hide that split.','لا يوجد تحول للأغلبية في هذا الاتجاه بين البلدان ذات القيم في السنتين. وصف الإقليم بحركة واحدة يخفي الانقسام.']
  emit(sect,k,'panel',[y0,latest,direction==-1],[f'Matched countries with a {"fall" if direction==-1 else "rise"} since {y0}',f'البلدان المطابقة التي سجلت {"انخفاضاً" if direction==-1 else "ارتفاعاً"} منذ {y0}'],f'100 × {count} ÷ {n}',w,'percent',ASS['panel'],[f'{insight[0]} Up: {up}; down: {down}; unchanged: {equal}.',f'{insight[1]} ارتفع: {up}؛ انخفض: {down}؛ بلا تغير: {equal}.'],f'AFRO · {y0} → {latest} · n={n}')
 if k=='dpc0100':
  for y in (2019,2020,2021,2022,2023,2024):
   by=[(t[y],c) for c,t in data.items() if c in MEMBERS and y in t];by.sort(reverse=True); top=by[:3]; total=sum(v for v,c in by); numerator=sum(v for v,c in top); n=len(by); v=100*numerator/total
   emit('mass',k,'concentration',[y],[f'Top three reporting countries: {", ".join(title(c)[0] for _,c in top)}',f'أعلى ثلاثة بلدان إبلاغاً: {"، ".join(title(c)[1] for _,c in top)}'],f'100 × ({" + ".join(fmt(x) for x,_ in top)}) ÷ {fmt(total)}',v,'percent',ASS['mass'],['A small group drives a large part of the reported count. Reporting changes in those countries can strongly move the aggregate.','تسهم مجموعة صغيرة بحصة كبيرة من العدد المبلّغ عنه. قد تؤثر تغيّرات الإبلاغ في هذه البلدان بقوة على مجموع الحالات المسجّلة.'],f'AFRO · {y} · n={n}')
for c in ('ZAF','DZA','SSD','ETH'):
 for y in (2019,2022,2025):
  a=D(results['dpc0112']['values'][c][y]); b=D(results['dpc0118']['values'][c][y]); n,ar=title(c);g=a-b
  tip=(['The first dose reached more of the target cohort than the third. Check both initiation and follow-through before planning outreach.','وصلت الجرعة الأولى إلى نسبة أكبر من الثالثة. افحص بدء التطعيم واستكمال الجرعات قبل تخطيط حملات الوصول.'] if g>0 else ['These aggregate values do not show a shortfall of later-dose coverage; they cannot confirm individual follow-through.','لا تظهر القيم الإجمالية نقصاً في تغطية الجرعة اللاحقة؛ ولا تؤكد متابعة كل طفل.'])
  emit('dose','dpc0118','dose',[c,y],[f'{n}: first-dose minus third-dose coverage',f'{ar}: تغطية الجرعة الأولى ناقص الثالثة'],f'{fmt(a)} − {fmt(b)}',g,'pp',ASS['dose'],tip,f'{c} · {y}')
flat=[]
for s in SECTIONS:
 for a in sections.get(s,[]): flat.append(dict(a,id=len(flat)+1,section=s));
assert len(flat)>=100
out={'items':results,'countries':COUNTRIES,'members':MEMBERS,'sections':SECTIONS,'analyses':flat}
(ROOT/'out').mkdir(exist_ok=True); (ROOT/'out'/'snapshot.json').write_text(J(out),encoding='utf8')
html=(ROOT/'app.html').read_text(encoding='utf8').replace('@STYLE@',(ROOT/'style.css').read_text()).replace('@SNAPSHOT@',J(out)).replace('@APP@',(ROOT/'app.js').read_text()); (ROOT/'out'/'WHO-AFRO-Offline.html').write_text(html,encoding='utf8'); print(f'{len(flat)} analyses; {sum(m["used"] for m in audit.values())} values; {len(results)} indicators'); print(json.dumps(audit,indent=2,ensure_ascii=False))
