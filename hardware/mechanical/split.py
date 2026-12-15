from build import *
from copy import deepcopy
def section(data):
 name,n,box=data
 path=Path('Split' if name in ('Lower108','Upper132') else 'Test')
 path.mkdir(exist_ok=True)
 ops=deepcopy(jobs[n])
 x,y,z,L,W,H=box
 ops.append(dict(command='solid.box',params=dict(corner=[x,y,z],length=L,width=W,height=H,targets=[n],operation='intersect',name='Section '+name)))
 if str(path)=='Split':
  for xx,yy in [(2,12),(2,85),(122,12),(122,85)]:
   ops.append(dict(command='solid.cylinder',params=dict(base=[xx,yy,101.5],height=13,radius=1.13,operation='cut',targets=[n],name='Dowel 2 x 12')))
 f=str(path/name)
 Path(f+'.json').write_text(json.dumps(ops))
 subprocess.run([cli,'run',f+'.json','--quiet','--out',f+'.stl','--save',f+'.sc','--json-out',f+'.measure.json'],check=True)
 b=json.load(open(f+'.measure.json'))['bodies']
 print(name,[(v['closed'],v['kernel']['shells']) for v in b],flush=True)
 assert len(b)==1 and b[0]['kernel']['shells']==1 and b[0]['closed']
if __name__=='__main__':
 with ThreadPoolExecutor(3) as pool:
  list(pool.map(section,[('Lower108','Chassis',(-1,-1,-1,182,102,109)),('Upper132','Chassis',(-1,-1,108,182,102,133))]))
