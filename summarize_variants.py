"""Declared variant comparison at the paper's reference threshold."""
import json
from pathlib import Path
for folder in ['first','fresh']:
 p=Path('results')/folder;rows=json.loads((p/'evaluated.json').read_text());idx={x['id']:x for x in rows};out=[]
 for i in range(1,9):
  base=idx[f'E{i:02d}-base']
  for v in ['exact-copy','paraphrase']:
   other=idx[f'E{i:02d}-{v}']
   for model in ['minilm','lexical']:
    for direction in ['fore','back']:
     def ordinal(row):
      scores=row['models'][model][direction]['grid'][3]['scores'];order=sorted(range(len(scores)),key=lambda k:(-scores[k],k));return order.index(8)+1
     out.append({'scene':i,'variant':v,'model':model,'direction':direction,'base_move9_rank':ordinal(base),'variant_move9_rank':ordinal(other),'rank_change':ordinal(other)-ordinal(base)})
 (p/'variant-comparison.json').write_text(json.dumps(out,indent=2)+'\n')
 # Independent direct rank check uses each saved score and earlier-index tie counts.
 for row in out:
  for v,key in [('base','base_move9_rank'),(row['variant'],'variant_move9_rank')]:
   scores=idx[f'E{row["scene"]:02d}-{v}']['models'][row['model']][row['direction']]['grid'][3]['scores']
   assert row[key]==1+sum(s>scores[8] or (s==scores[8] and j<8) for j,s in enumerate(scores) if j!=8)
 print(folder, '64 variant rank comparisons independently checked')
