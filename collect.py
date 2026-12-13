"""Collect a fixed local embedding run. No downloaded executable model code."""
import hashlib,json,os,sys
from pathlib import Path
os.environ['HF_HUB_OFFLINE']='1';os.environ['TOKENIZERS_PARALLELISM']='false'
import numpy as np
import torch
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
PIN='1110a243fdf4706b3f48f1d95db1a4f5529b4d41'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=False)
 cohort=json.loads(Path('cohort.json').read_text());texts=sorted({m['text'] for e in cohort['episodes'] for m in e['moves']})
 snapshot=Path.home()/'.cache/huggingface/hub/models--sentence-transformers--all-MiniLM-L6-v2/snapshots'/PIN
 assert snapshot.is_dir(),snapshot
 inputs={str(p.relative_to(snapshot)):digest(p) for p in sorted(snapshot.rglob('*')) if p.is_file()}
 torch.set_num_threads(1);torch.manual_seed(0)
 model=SentenceTransformer(str(snapshot),device='cpu',local_files_only=True,trust_remote_code=False)
 model.eval()
 vec=model.encode(texts,batch_size=16,show_progress_bar=True,normalize_embeddings=True,convert_to_numpy=True).astype(np.float32)
 assert vec.shape==(len(texts),384) and np.isfinite(vec).all()
 tf=TfidfVectorizer(ngram_range=(1,2));lex=tf.fit_transform(texts).toarray()
 embeddings={'texts':texts,'minilm':vec.tolist(),'lexical':lex.tolist(),'lexical_terms':tf.get_feature_names_out().tolist()}
 (out/'vectors.json').write_text(json.dumps(embeddings,separators=(',',':'))+'\n')
 idx={t:i for i,t in enumerate(texts)};rows=[]
 for e in cohort['episodes']:
  ids=[idx[m['text']] for m in e['moves']];matrices={}
  for name,v in [('minilm',vec.astype(float)),('lexical',lex)]:
   norms=np.linalg.norm(v[ids],axis=1);assert (norms>0).all()
   a=v[ids]/norms[:,None];matrix=np.clip(a@a.T,-1,1)
   matrices[name]=matrix.tolist()
  rows.append({'id':e['id'],'matrices':matrices})
 (out/'links.json').write_text(json.dumps(rows,indent=2)+'\n')
 (out/'environment.json').write_text(json.dumps({'model':'sentence-transformers/all-MiniLM-L6-v2','revision':PIN,'device':'cpu','threads':1,'model_inputs':inputs,'cohort_sha256':digest(Path('cohort.json')),'unique_texts':len(texts),'move_instances':sum(len(e['moves']) for e in cohort['episodes']),'torch':torch.__version__},indent=2)+'\n')
 print('Collected',len(rows),'episodes;',len(texts),'unique text vectors',flush=True)
if __name__=='__main__':main()
