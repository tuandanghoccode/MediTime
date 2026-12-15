from pathlib import Path
import json,numpy as np
for path in [*Path('STL').glob('*.stl'),*Path('Test').glob('*.stl'),*Path('Split').glob('*.stl')]:
 t=np.fromfile(path,dtype='3f4,(3,3)f4,u2',offset=84)['f1'].astype(float)
 pts,ind=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 t1=ind.reshape(-1,3)
 edges=np.concatenate([t1[:,[i,(i+1)%3]] for i in range(3)])
 assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2),path
 assert len(np.unique(edges,axis=0))==len(edges),path
 b=json.load(open(('Build/' if path.parent.name=='STL' else str(path.parent)+'/')+path.stem+'.measure.json'))['bodies']
 assert len(b)==1 and b[0]['closed'] and b[0]['kernel']['shells']==1
 print(path,'OK',np.ptp(pts,axis=0).round(2))
for n,count in [('Mini180_R5_1',51),('Open_R5_1',51),('Service_R5_1',44)]:
 d=json.load(open('Build/'+n+'.check.json'))[0]
 assert d['count']==4 and d['checked']==count and not(d['pairs_not_checked'] or d['skipped_pairs'])
 for x in d['interferences']:
  assert x['a_part']['component'].startswith('MG90S') and x['b_part']['component'].startswith('Horn') and x['volume_mm3']<3
 print(n,count,'OK, four original spline pairs')
for n,cnt in [('Drop',25),('Pull',21),("DisplayTilt",19),("ControlsTilt",19),("Lid",14),("Swing",47)]:
 v=[r for r in json.load(open('Build/'+n+'.result.json')) if 'interferences' in r]
 assert len(v)==cnt and not any(x['count'] or x['pairs_not_checked'] or x['skipped_pairs'] for x in v)
 print(n,cnt,'OK')
for path in Path('Print').glob('*.stl'):
 t=np.fromfile(path,dtype='3f4,(3,3)f4,u2',offset=84)['f1'].astype(float)
 pts,ind=np.unique(t.reshape(-1,3),axis=0,return_inverse=True)
 t1=ind.reshape(-1,3)
 edges=np.concatenate([t1[:,[i,(i+1)%3]] for i in range(3)])
 assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2),path
 assert len(np.unique(edges,axis=0))==len(edges),path
 print(path,'OK',np.ptp(pts,axis=0).round(2))
