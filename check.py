"""Independent scalar reconstruction. Does not import collector or analyzer."""
import hashlib,itertools,json,math,sys
from pathlib import Path
EPS=1e-9

def main():
 p=Path(sys.argv[1]);cohort=json.loads(Path('cohort.json').read_text());raw=json.loads((p/'vectors.json').read_text());links=json.loads((p/'links.json').read_text());saved=json.loads((p/'evaluated.json').read_text());summary=json.loads((p/'summary.json').read_text())
 assert len(cohort['episodes'])==len(links)==len(saved)==24
 assert set(raw['texts'])=={m['text'] for ep in cohort['episodes'] for m in ep['moves']}
 index={s:i for i,s in enumerate(raw['texts'])};pairs=0;directions={model:[] for model in ['minilm','lexical']}
 for ep,lrow,srow in zip(cohort['episodes'],links,saved):
  assert ep['id']==lrow['id']==srow['id']
  for model in directions:
   v=[raw[model][index[m['text']]] for m in ep['moves']];n=len(v);mat=lrow['matrices'][model]
   for i,j in itertools.product(range(n),repeat=2):
    expected=math.fsum(x*y for x,y in zip(v[i],v[j]))/math.sqrt(math.fsum(x*x for x in v[i])*math.fsum(y*y for y in v[j]));expected=max(-1,min(1,expected))
    assert math.isclose(expected,mat[i][j],abs_tol=2e-12),(ep['id'],model,i,j)
    pairs+=1
   for d in ['fore','back']:
    r=srow['models'][model][d]
    def scores(t):
     totals=[0.0]*n
     for i in range(n):
      for j in range(i+1,n):
       w=0 if mat[i][j]<=t else (mat[i][j]-t)/(1-t)
       totals[i if d=='fore' else j]+=w
     return totals
    def checkrow(row):
     s=scores(row['threshold']);assert all(abs(a-b)<2e-12 for a,b in zip(s,row['scores']))
     order=sorted(range(n),key=lambda i:(-s[i],i));assert row['selected']==sorted(order[:3])
     gu=[i for i in range(n) if sum(s[j]>=s[i]-EPS for j in range(n) if i!=j)<3]
     po=[i for i in range(n) if sum(s[j]>s[i]+EPS for j in range(n) if i!=j)<3]
     assert row['guaranteed']==gu and row['possible']==po
     assert row['zero_selected']==sum(s[i]<=EPS for i in order[:3])
     assert row['boundary_tie']==(abs(s[order[2]]-s[order[3]])<=EPS)
    assert [z['threshold'] for z in r['grid']]==[.2,.25,.3,.35,.4,.45,.5]
    for row in r['grid']+r['interval']:checkrow(row)
    # Independently derive all linear comparison roots, using a different endpoint basis.
    relevant=lambda i:[mat[i][j] for j in range(i+1,n)] if d=='fore' else [mat[j][i] for j in range(i)]
    segments=sorted(set([.2,.5]+[c for i in range(n) for c in relevant(i) if .2<c<.5]));roots=list(segments)
    for left,right in zip(segments,segments[1:]):
     t=(left+right)/2;slopes=[-sum(c>t for c in relevant(i)) for i in range(n)];intercepts=[math.fsum(c for c in relevant(i) if c>t) for i in range(n)]
     for i in range(n):
      for j in range(i):
       if slopes[i]==slopes[j]:continue
       root=(intercepts[j]-intercepts[i])/(slopes[i]-slopes[j])
       if left<root<right:roots.append(root)
    roots=sorted(set(round(t,12) for t in roots));points=sorted(set(roots+[(a+b)/2 for a,b in zip(roots,roots[1:])]))
    got=[x['threshold'] for x in r['interval']];assert len(got)==len(points) and all(abs(a-b)<2e-11 for a,b in zip(got,points)),(ep['id'],model,d,'root projection')
    gridsets={tuple(x['selected']) for x in r['grid']};fullsets={tuple(x['selected']) for x in r['interval']}
    assert r['grid_stable']==(len(gridsets)==1) and r['interval_stable']==(len(fullsets)==1)
    assert r['grid_missed_change']==(len(gridsets)==1 and len(fullsets)>1)
    for scope in ['grid','interval']:
     assert r[scope+'_guaranteed']==sorted(set.intersection(*(set(x['guaranteed']) for x in r[scope])))
    directions[model].append(r)
 for model,rows in directions.items():
  expected={'episode_directions':48,'grid_stable':sum(r['grid_stable'] for r in rows),'interval_stable':sum(r['interval_stable'] for r in rows),'grid_missed_changes':sum(r['grid_missed_change'] for r in rows),'interval_guaranteed_moves':sum(len(r['interval_guaranteed']) for r in rows),'reference_boundary_ties':sum(r['grid'][3]['boundary_tie'] for r in rows),'reference_zero_selected':sum(r['grid'][3]['zero_selected'] for r in rows),'candidates_evaluated':sum(len(r['interval']) for r in rows)}
  assert expected==summary[model]
 print('Independent scalar check passed;',pairs,'cosines; all grid/interval ranks, candidates and summaries')
if __name__=='__main__':main()
