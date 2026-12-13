import hashlib,json
from pathlib import Path
index=json.loads(Path('website/data.json').read_text());cohort=json.loads(Path('cohort.json').read_text());links=json.loads(Path('results/first/links.json').read_text());ev=json.loads(Path('results/first/evaluated.json').read_text())
assert index['summary']==json.loads(Path('results/first/summary.json').read_text())
assert index['freeze']==json.loads(Path('FREEZE.json').read_text())
assert len(index['cases'])==24
for row,ep,l,r in zip(index['cases'],cohort['episodes'],links,ev):
 b=(Path('website')/row['file']).read_bytes();assert hashlib.sha256(b).hexdigest()==row['sha256'];d=json.loads(b)
 assert row['id']==ep['id']==l['id']==r['id'];assert d=={'episode':ep,'matrices':l['matrices'],'evaluation':r['models']}
for file,sha in index['freeze'].items():assert hashlib.sha256(Path(file).read_bytes()).hexdigest()==sha,file
print('All24 projected payloads, model matrices, evaluations, summary and7 frozen inputs match')
