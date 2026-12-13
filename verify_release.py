import hashlib,json,subprocess,sys
from pathlib import Path
for f,sha in json.loads(Path('FREEZE.json').read_text()).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==sha,f
for folder in ['first','fresh']:subprocess.run([sys.executable,'check.py',f'results/{folder}'],check=True)
for row in json.loads(Path('results/reproduction-proof.json').read_text())['files']:
 a=(Path('results/first')/row['file']).read_bytes();b=(Path('results/fresh')/row['file']).read_bytes();assert a==b and hashlib.sha256(a).hexdigest()==row['sha256']
subprocess.run([sys.executable,'check_website.py'],check=True)
subprocess.run(['node','check_browser_math.mjs'],check=True)
for f in ['website/app.mjs','website/math.mjs']:subprocess.run(['node','--check',f],check=True)
actual={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path('website').rglob('*')) if p.is_file()};assert len(actual)==29
assert actual==json.loads(Path('WEBSITE_RELEASE.json').read_text())
assert {k.removeprefix('website/'):v for k,v in actual.items()}==json.loads(Path('publication-manifest.json').read_text())['files']
def lum(h):
 rgb=[int(h[i:i+2],16)/255 for i in [1,3,5]];return sum(w*(x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4) for w,x in zip([.2126,.7152,.0722],rgb))
for a,b,minimum in [('#213b49','#edf2f4',4.5),('#425d6a','#edf2f4',4.5),('#225e83','#f8fafb',4.5),('#7a8e99','#f8fafb',3)]:
 lo,hi=sorted([lum(a),lum(b)]);assert (hi+.05)/(lo+.05)>=minimum
print('Release checks passed;',len(actual),'runtime files; frozen science unchanged')
