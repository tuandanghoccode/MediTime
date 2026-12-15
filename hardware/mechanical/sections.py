from assembly import *
# Two cutaways for the shop instructions. No new manufactured parts.
def section(name,cross):
 ops=[]
 for n in ['Chassis','Cassette']:
  ops+=deepcopy(jobs[n])
  ops.append(dict(command='solid.box',params=dict(name='Section '+n,corner=[-1,23 if cross else -1,-1],length=131,width=104,height=61,operation='intersect',targets=[n])))
 if not cross:ops+=deepcopy(jobs['Cap'])
 r=Part('SideScrew',gold)
 r.c('M3 core',1.9,23,10.5,1.23,10,'X','new')
 r.c('M3 head',.25,23,10.5,2.85,1.65,'X','join')
 if cross:r.cut('Expose the M3 screw',-1,18,5,14,23,16)
 r.export()
 ops+=r.ops
 ops.append(dict(command='inspect.interference',params={}))
 js='Build/'+name+'.json'
 Path(js).write_text(json.dumps(ops))
 report='Build/'+name+'.result.json'
 subprocess.run([cli,'run',js,'--save','CAD/'+name+'.sc','--quiet','--results','--json-out',report],check=True)
 q=json.load(open(report))[-1]
 assert q['count']==0 and not q['pairs_not_checked'] and not q['skipped_pairs'],q
 cam=dict(target=[10,23,10],yaw=0,pitch=0,distance=47,fov=.8) if cross else dict(target=[63,45,22],yaw=.40,pitch=1.0,distance=217,fov=.8)
 subprocess.run([cli,'snapshot','CAD/'+name+'.sc','--no-grid','--no-axes','--width','1024','--height','780','--camera',json.dumps(cam),'--out',name+'.png'],check=True)
section('SideM3',True)
section('SingleWall',False)
