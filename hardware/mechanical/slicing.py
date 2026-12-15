import subprocess,os,sys,re,json,shutil
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.chdir(Path(__file__).resolve().parent)
exe=os.getenv('PS','prusa-slicer')
arg='--threads 3 --export-gcode --layer-height 0.2 --first-layer-height 0.2 --nozzle-diameter 0.4 --filament-diameter 1.75 --perimeters 3 --fill-density 15% --fill-pattern gyroid --bottom-solid-layers 4 --top-solid-layers 4 --skirts 0 --support-material --support-material-threshold 45 --support-material-contact-distance 0.2 --bed-shape 0x0,220x0,220x220,0x220 --max-print-height 250'.split()
run=sys.argv[1]
base=Path('.')
work=Path('Build/prusa');work.mkdir(parents=True,exist_ok=True)
def estimate(key):
 n,qty=key
 path=base/('Split' if n.startswith(('Lower','Upper')) else 'STL')/(n+'.stl')
 angle={'Display':90,'Controls':90,'Door':90,'Upper132':180,'Pin':180,'Cap':180 if run.startswith('R5_1') else 0}.get(n,0)
 extra=['--rotate-x',str(angle)] if angle else ['--rotate-y','90'] if n=='Carrier' else []
 output=work/(run+n+'.gcode')
 p=subprocess.run([exe,*arg,*extra,'--output',str(output),str(path)],text=True,capture_output=True)
 if p.returncode:raise RuntimeError(str(path)+p.stderr[-500:]+p.stdout[-300:])
 with output.open('rb') as f:
  f.seek(max(0,output.stat().st_size-50000))
  tail=f.read().decode(errors='ignore')
 v=float(re.search(r'filament used \[cm3\] = ([\d.]+)',tail)[1])
 print(run,n,qty,v,flush=True)
 return (n,qty,v,angle,p.stderr[-200:])
parts={'Lower108':1,'Upper132':1,'Cassette':4,'Door':4,'Pin':4,'Cap':4,'Display':1,'Controls':1,'Carrier':1}
with ThreadPoolExecutor(2) as pool:res=list(pool.map(estimate,parts.items()))
total=sum(q*v for n,q,v,a,w in res)
print(run,total)
Path('Build/'+run+'_slice.json').write_text(json.dumps(dict(cm3=total,settings=arg,parts=res),indent=2))
