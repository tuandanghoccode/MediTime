from motion import insert
from build import *
from copy import deepcopy
def assembly(opened=False,pull=0,stage=False):
 ops=[]
 def ins(name,src,z=0,angle=0,y=0):
  for op in deepcopy(src):
   p=op['params']
   p['name']=name+' '+p.get('name','finish')
   if 'body_name' in p:p['body_name']=name
   for k in ('targets','bodies'):
    if k in p:p[k]=[name]
   if 'body' in p:p['body']=name
   ops.append(op)
  if z or angle or y:
   ops.append(dict(command='solid.move',params=dict(name='Place '+name,bodies=[name],translate=[0,y,z],angle=angle,origin=[106,14,0],axis=[0,0,1])))
 def ref(name,color,box=None,cyl=None,z=0,a=0):
  part=Part(name,color)
  if box:part.b('Envelope',*box)
  if cyl:part.c('Envelope',*cyl)
  part.add('appearance.assign',bodies=[name],color=color)
  ins(name,part.ops,z,a)
 ins('Housing',jobs['Chassis'])
 for i in range(1 if stage else 4):
  z=i*pitch;id=str(4-i);a=90 if opened and i==2 else 0
  dy=-pull if i==2 else 0
  ins('Module'+id,jobs['Cassette'],z,y=dy)
  r=Part('RoofScrew'+id,gold)
  r.c('M3 core only',105,46,47.6,1.23,10,'Z','new')
  r.c('M3 head',105,46,57.6,2.85,1.65,'Z','join')
  r.export()
  ins(r.n,r.ops,z,y=dy)
  for isarm in (False,True):
   item=insert(isarm,z,a,id)
   item['matrix'][7]+=dy
   ops.append(dict(command='file.insert_step',params=item))
  ins('Door'+id,jobs['Door'],z,a,dy)
  ins('Pin'+id,jobs['Pin'],z,y=dy)
  ins('Roof'+id,jobs['Cap'],z,y=dy)
  if dy:
   p=Part('Label2','#f6f9f8');p.b('Name plate',12.5,0.15,23.5,69.5,0.45,38.5);p.export();ins('Label2',p.ops,z,y=dy)
   continue
  lamp=Part('LED'+id,gold if a else mint)
  lamp.c('Barrel',126.5,0,29.5-(i%2),1.5,5,'Y','new')
  lamp.c('LED flange 4.0 by 1.2',126.5,3,29.5-(i%2),2,1.2,'Y','join')
  lamp.export()
  ins(lamp.n,lamp.ops,z)
  ref('Label'+id,'#f6f9f8',[12.5,0.15,23.5,69.5,0.45,38.5],z=z,a=a)
 # Screw removed before withdrawing its tray
 for j in range(1 if stage else 4):
  if pull and j==2:continue
  r=Part('SideScrew'+str(4-j),gold)
  r.c('M3 core',1.9,23,10.5,1.23,10,'X','new')
  r.c('M3 head',.25,23,10.5,2.85,1.65,'X','join')
  r.export()
  ins(r.n,r.ops,60*j)
 if stage:return ops
 for h in ([0] if pull else [0,120]):
  r=Part('PanelScrew'+str(h),gold)
  r.c('M3 thread core',126.8,1.9,59,1.23,10,'Y','new')
  r.c('M3 head',126.8,.25,59,2.85,1.65,'Y','join')
  r.export()
  ins(r.n,r.ops,h)
 ins('ControlPanel',jobs['Controls'])
 ins('ScreenPanel',jobs['Display'],120)
 ref('TFT_PCB','#285655',[131.5,3,140.5,175.5,5,217.5])
 ref('TFT_GLASS','#092132',[131.5,0,149,175.5,3,209])
 ins('BoardMount',jobs['Carrier'])
 ref('ESP32_Keepout',deep,[151,48.5,21,168.8,78.5,77])
 ref('Confirm',gold,cyl=[152,0,91,6,12,'Y'])
 ref('Diffuser',mint,[138,3,37,166,4,65])
 if pull:ops=[op for op in ops if not op['params']['name'].replace('Place ','').startswith(('ScreenPanel','TFT_','LED1'))]
 return ops
if __name__=='__main__':
 variants={'Stage':(False,0,True),'Mini180_R5_1':(False,0),'Open_R5_1':(True,0),'Service_R5_1':(False,100)}
 run([(k,assembly(*variants[k])) for k in (sys.argv[1:] or list(variants)[1:])])
