from assembly import *
def probe(ops,name,expected):
 path=Path('Build/'+name+'.json')
 path.write_text(json.dumps(ops))
 result='Build/'+name+'.result.json'
 subprocess.run([cli,'run',str(path),'--results','--json-out',result,'--quiet'],check=True)
 vals=[v for v in json.load(open(result)) if 'interferences' in v]
 for i,v in enumerate(vals):print(name,i,v['checked'],v['count'],v['pairs_not_checked'],[(h['a'],h['b']) for h in v['interferences']])
 assert len(vals)==expected
def test():return dict(command='inspect.interference',params={})
def move(name,parts,**kw):return dict(command='solid.move',params=dict(name=name,bodies=parts,**kw))
def pull():
 ops=deepcopy(jobs['Chassis']+jobs['Cassette']+jobs['Cap']+jobs['Pin']+jobs['Door'])
 for angle in range(0,101,5):
  if angle:ops.append(move('Release '+str(angle),['Cassette','Cap','Door','Pin'],translate=[0,-5,0]))
  ops.append(test())
 probe(ops,'Pull',21)
def swing():
 ops=assembly(stage=True)
 for angle in range(0,93,2):
  if angle:
   common=dict(origin=[106,14,0],axis=[0,0,1])
   ops.append(dict(command='occurrence.move',params=dict(occurrence='Horn4:1',space='world',angle='2 deg',**common)))
   ops.append(move('Swing '+str(angle),['Door4','Label4'],angle=2,**common))
  ops.append(dict(command='inspect.interference',params=dict(exclude_pairs=[['Зеркальное отражение1','Скругление1']])))
 probe(ops,'Swing',47)
def drop():
 ops=deepcopy(jobs['Cassette']+jobs['Door']+jobs['Pin']+jobs['Cap'])
 ops.append(move('Align pin from above',['Pin'],translate=[0,0,12]))
 for i in range(25):
  if i:ops.append(move('Lower pin',['Pin'],translate=[0,0,-.5]))
  ops.append(test())
 probe(ops,'Drop',25)
def lid():
 ops=deepcopy(jobs['Cassette']+jobs['Door']+jobs['Cap'])
 for i in range(14):
  if i:ops.append(move('Lift off locating pins',['Cap'],translate=[0,0,.5]))
  ops.append(test())
 probe(ops,'Lid',14)
def panel(which='Controls'):
 ops=deepcopy(jobs['Chassis']+jobs[which])
 moving=[which]
 def add(n,box):
  q=Part(n,mint)
  q.b(n,*box);ops.extend(q.ops);moving.append(n)
 for z in (29.5,88.5):
  q=Part('LED'+str(int(z)),mint)
  q.c('lamp',126.5,0,z,1.5,5,'Y','new')
  q.c('Flange',126.5,3,z,2,1.2,'Y','join')
  ops.extend(q.ops);moving.append(q.n)
 if which=='Display':
  add('Glass',[131.5,0,29,175.5,3,89])
  add('PCB',[131.5,3,20.5,175.5,5,97.5])
 else:
  q=Part('Button',gold);q.c('button',152,0,91,6,12,'Y','new')
  ops.extend(q.ops);moving.append(q.n)
 ops.append(test())
 # Rotate left edge forward as rear lugs leave the right wall.
 for i in range(10):
  ops.append(move('Swing out',moving,axis=[0,0,1],origin=[178-i*.075,7.8,0],angle=1,translate=[-.075,-.009,0]))
  ops.append(test())
 for i in range(8):
  ops.append(move('Unhook',moving,translate=[-.45,0,0]))
  ops.append(test())
 probe(ops,which+'Tilt',19)
if __name__=='__main__':
 with ThreadPoolExecutor(3) as t:list(t.map(lambda f:f(),[drop,lid,panel,lambda:panel('Display'),pull,swing]))
