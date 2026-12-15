from pathlib import Path
import numpy as np,struct,json,os,subprocess
from concurrent.futures import ThreadPoolExecutor
from collections import Counter
os.chdir(Path(__file__).resolve().parent)
data=json.load(open('Build/R5_1_slice.json'))
# lower left x, y of preoriented object in 220x220. Turn 90 in XY if needed.
plates={'A':([('Lower108',20,10,0),('Controls',17,126,1),('Pin',155,140,0),('Pin',178,140,0)],1),
 'B':([('Upper132',20,10,0),('Display',9,125,1),('Pin',32,197,0),('Pin',61,197,0),('Carrier',135,125,0)],1),
 'C':([('Cassette',16,11,0),('Cassette',16,115,0),('Door',151,57,1)],2),
 'D':([('Door',18,28,0),('Door',18,101,0),('Cap',141,28,0),('Cap',178,28,0),('Cap',141,101,0),('Cap',178,101,0)],1)}
dtype=np.dtype('3f4,(3,3)f4,u2')
assert Counter(n for items,num in plates.values() for _ in range(num) for n,*_ in items)==Counter({n:q for n,q,*_ in data['parts']})
def make(key):
 items,num=plates[key];bounds=[];meshes=[]
 for n,x,y,turn in items:
  a=np.fromfile(('Split/' if n.startswith(('Lower','Upper')) else 'STL/')+n+'.stl',dtype=dtype,offset=84)
  for f in ['f0','f1']:
   v=a[f].copy()
   if n in ['Display','Door','Controls']:v[...,1],v[...,2]=-a[f][...,2],a[f][...,1]
   if n in ['Upper132','Cap','Pin']:v[...,1:]*=-1
   if n=='Carrier':v[...,0],v[...,2]=a[f][...,2],-a[f][...,0]
   if turn:v[...,0],v[...,1]=-v[...,1].copy(),v[...,0].copy()
   a[f]=v
  t=a['f1'];t-=t.min(axis=(0,1));t+=[x,y,0]
  X,Y,Z=t.max(axis=(0,1))
  assert X<=212 and Y<=212 and Z<=133,(n,X,Y,Z)
  for l,r,b,u in bounds:assert x>=r+6 or y>=u+6 or l>=X+6 or b>=Y+6
  bounds.append((x,X,y,Y));meshes.append(a)
 alltri=np.concatenate(meshes)
 out='Print/'+key+'_x'+str(num)+'.stl'
 with open(out,'wb') as f:f.write(b'Mini180 R5_1 mm'.ljust(80)+struct.pack('<I',len(alltri))+alltri.tobytes())
 g=Path('Build/prusa/plate'+key+'.gcode')
 g.parent.mkdir(exist_ok=True,parents=True)
 p=subprocess.run([os.getenv('PS','prusa-slicer'),*data['settings'],'--output',str(g),out],text=True,capture_output=True)
 assert p.returncode==0,p.stderr[-500:]
 import re
 with g.open('rb') as f:
  f.seek(-50000,2)
  t=f.read().decode(errors='ignore')
 v=float(re.search(r'filament used \[cm3\] = ([\d.]+)',t)[1])
 print(key,num,v,p.stderr[-200:],flush=True)
 return (key,num,v)
with ThreadPoolExecutor(2) as pool:stats=list(pool.map(make,plates))
Path('Build/plates.json').write_text(json.dumps(dict(stats=stats,cm3=sum(q*v for k,q,v in stats),layout=plates),indent=2))
