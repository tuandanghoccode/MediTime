"""Compare all four print plates with individual STL meshes, from hardware/mechanical."""
from pathlib import Path
from collections import Counter
import hashlib,json
import numpy as np
cnt=Counter()
def triangles(b):
 return np.frombuffer(b,offset=84,dtype='3f4,(3,3)f4,u2')['f1'].astype(float)
def sig(t):
 l=np.sort(np.round(np.ptp(t.reshape(-1,3),0),3))
 v=abs(np.einsum('ij,ij->',t[:,0],np.cross(t[:,1],t[:,2]))/6)
 return len(t),l,v
for k,(items,q) in json.load(open('Build/plates.json'))['layout'].items():
 f='Print/'+k+'_x'+str(q)+'.stl'
 b=Path(f).read_bytes()
 t=triangles(b)
 print(f,hashlib.sha256(b).hexdigest(),len(t))
 for name,x,y,turn in items:
  leaf=triangles(Path(('Split' if name.startswith(('Lower','Upper')) else 'STL')+'/'+name+'.stl').read_bytes())
  part,t=t[:len(leaf)],t[len(leaf):]
  _,l1,v1=sig(leaf);_,l2,v2=sig(part)
  assert np.allclose(l1,l2,atol=.002) and abs(v1-v2)/v1<.0001
  assert np.allclose(part.min((0,1)),[x,y,0],atol=.0001)
  le=np.linalg.norm(leaf-np.roll(leaf,1,axis=1),axis=2)
  pe=np.linalg.norm(part-np.roll(part,1,axis=1),axis=2)
  assert np.max(abs(le-pe))<.00004
  cnt[name]+=q
  if name in ['Display','Controls']:
   for h in [29.5,88.5]:
    r=np.linalg.norm(part[:,:,:2]-[x+h-.35,y+4.1],axis=2)
    assert r.min()>1.649 and abs(np.ptp(part[(abs(r-1.65)<.001).all(axis=1),:,2])-3)<.001
 assert len(t)==0
assert sum(cnt.values())==21
print(cnt)
