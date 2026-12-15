import numpy as np,glob,json
from pathlib import Path
for path in sorted(Path('STL').glob('*.stl')):
 t=np.fromfile(path,dtype='3f4,(3,3)f4,u2',offset=84)['f1'].astype(float)
 edges=np.concatenate([t[:,[i,(i+1)%3]] for i in range(3)])
 pts,ind=np.unique(edges.reshape(-1,3),axis=0,return_inverse=True)
 e=ind.reshape(-1,2)
 ue,count=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
 v=np.einsum('ij,ij->',t[:,0],np.cross(t[:,1],t[:,2]))/6
 b=json.load(open('Build/'+path.stem+'.measure.json'))['bodies'][0]
 print(path.stem,'mm',np.round(np.ptp(pts,axis=0),2),'bad edges',sum(count!=2),'cm3',round(v/1000,2),'volume delta %',round(100*(v/b['volume_mm3']-1),4),'closed',b['closed'])
