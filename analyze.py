import itertools,json,math,sys
from pathlib import Path
GRID=[.2,.25,.3,.35,.4,.45,.5]
TOL=1e-9
def weights(matrix,direction,t):
 n=len(matrix)
 return [sum(max(0,(matrix[i][j]-t)/(1-t)) for j in (range(i+1,n) if direction=='fore' else range(i))) for i in range(n)]
def rank(scores):
 order=sorted(range(len(scores)),key=lambda i:(-scores[i],i))
 guaranteed=[i for i,s in enumerate(scores) if 1+sum(v>=s-TOL for j,v in enumerate(scores) if j!=i)<=3]
 possible=[i for i,s in enumerate(scores) if 1+sum(v>s+TOL for j,v in enumerate(scores) if j!=i)<=3]
 return {'selected':sorted(order[:3]),'guaranteed':guaranteed,'possible':possible,'scores':scores,'zero_selected':sum(scores[i]<=TOL for i in order[:3]),'boundary_tie':abs(scores[order[2]]-scores[order[3]])<=TOL}
def scan(matrix,direction):
 n=len(matrix);links=[[matrix[i][j] for j in (range(i+1,n) if direction=='fore' else range(i))] for i in range(n)]
 cuts=sorted(set([.2,.5]+[c for xs in links for c in xs if .2<c<.5]));cross=[]
 for lo,hi in zip(cuts,cuts[1:]):
  mid=(lo+hi)/2;ab=[(sum(c for c in xs if c>mid),sum(c>mid for c in xs)) for xs in links]
  for i,j in itertools.combinations(range(n),2):
   ai,bi=ab[i];aj,bj=ab[j]
   if bi!=bj:
    x=(ai-aj)/(bi-bj)
    if lo<x<hi:cross.append(x)
 points=sorted(set(round(t,12) for t in cuts+cross))
 candidates=sorted(set(points+[(a+b)/2 for a,b in zip(points,points[1:])]))
 return candidates

def evaluate(matrix,direction):
 grid=[{'threshold':t,**rank(weights(matrix,direction,t))} for t in GRID]
 pts=scan(matrix,direction);full=[{'threshold':t,**rank(weights(matrix,direction,t))} for t in pts]
 sets=lambda rows:{tuple(x['selected']) for x in rows}
 intersect=lambda rows:sorted(set.intersection(*(set(x['guaranteed']) for x in rows)))
 return {'grid':grid,'interval':full,'grid_stable':len(sets(grid))==1,'interval_stable':len(sets(full))==1,'grid_guaranteed':intersect(grid),'interval_guaranteed':intersect(full),'grid_missed_change':len(sets(grid))==1 and len(sets(full))>1}
def main():
 p=Path(sys.argv[1]);links=json.loads((p/'links.json').read_text());out=[]
 for ep in links:
  out.append({'id':ep['id'],'models':{name:{d:evaluate(matrix,d) for d in ['fore','back']} for name,matrix in ep['matrices'].items()}})
 summary={}
 for name in ['minilm','lexical']:
  rows=[ep['models'][name][d] for ep in out for d in ['fore','back']]
  summary[name]={'episode_directions':len(rows),'grid_stable':sum(r['grid_stable'] for r in rows),'interval_stable':sum(r['interval_stable'] for r in rows),'grid_missed_changes':sum(r['grid_missed_change'] for r in rows),'interval_guaranteed_moves':sum(len(r['interval_guaranteed']) for r in rows),'reference_boundary_ties':sum(r['grid'][3]['boundary_tie'] for r in rows),'reference_zero_selected':sum(r['grid'][3]['zero_selected'] for r in rows),'candidates_evaluated':sum(len(r['interval']) for r in rows)}
 summary['limits']=['authored traces only','no human creative-quality or influence ground truth','lexical thresholds not calibrated to embedding thresholds','numerical interval scan, tolerance1e-9; not formal proof','original participant study not reproduced']
 (p/'evaluated.json').write_text(json.dumps(out,indent=2)+'\n');(p/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2))
if __name__=='__main__':main()
