import hashlib,json
from pathlib import Path
p=Path('website');p.mkdir(exist_ok=True);(p/'cases').mkdir(exist_ok=True)
cohort=json.loads(Path('cohort.json').read_text());links=json.loads(Path('results/first/links.json').read_text());evaluated=json.loads(Path('results/first/evaluated.json').read_text());idx=[]
for ep,link,ev in zip(cohort['episodes'],links,evaluated):
 assert ep['id']==link['id']==ev['id']
 payload={'episode':ep,'matrices':link['matrices'],'evaluation':ev['models']}
 body=(json.dumps(payload,separators=(',',':'))+'\n').encode();path=p/'cases'/f'{ep["id"]}.json';path.write_bytes(body);idx.append({'id':ep['id'],'scene':ep['scene'],'variant':ep['variant'],'file':str(path.relative_to(p)),'sha256':hashlib.sha256(body).hexdigest()})
(p/'data.json').write_text(json.dumps({'cases':idx,'summary':json.loads(Path('results/first/summary.json').read_text()),'freeze':json.loads(Path('FREEZE.json').read_text()),'study':'authored threshold-stability diagnostic'},indent=2)+'\n')
print('Projected24 cases and48 MiniLM episode/direction combinations')
