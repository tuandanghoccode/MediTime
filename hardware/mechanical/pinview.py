from assembly import *
ops=[]
for stage in [0,1]:
 for n in ['Cap','Door','Pin']:
  label=n+('Fitted' if stage else 'Raised')
  for o in deepcopy(jobs[n]):
   p=o['params']
   p['name']=label+' '+p.get('name','finish')
   if 'body_name' in p:p['body_name']=label
   for k in ('targets','bodies'):
    if k in p:p[k]=[label]
   if 'body' in p:p['body']=label
   ops.append(o)
  if n!='Pin':
   ops.append(dict(command='solid.box',params=dict(name='Section through hinge',corner=[96,14 if stage else 6,49],length=21,width=12 if stage else 20,height=13,operation='intersect',targets=[label])))
  if stage or n=='Pin':
   ops.append(dict(command='solid.move',params=dict(name='Show pin position',bodies=[label],translate=[30*stage,0,14 if not stage else 0])))
ops.append(dict(command='inspect.interference',params={}))
Path('Build/PinView.json').write_text(json.dumps(ops))
subprocess.run([cli,'run','Build/PinView.json','--results','--quiet','--save','CAD/PinView.sc','--json-out','Build/PinView.result.json'],check=True)
r=json.load(open('Build/PinView.result.json'))[-1]
print(r,flush=True)
assert r['count']==0 and r['checked']==6 and not r['pairs_not_checked'] and not r['skipped_pairs']
cam=dict(target=[121,15,60],yaw=.14,pitch=.42,distance=52,fov=.8)
subprocess.run([cli,'snapshot','CAD/PinView.sc','--no-grid','--no-axes','--width','1200','--height','740','--camera',json.dumps(cam),'--out','PinView.png'],check=True)
