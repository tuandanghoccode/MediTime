import FreeCAD as App,Part,math
p=App.Vector
def cyl(x,y,z,r,h,d=(0,0,1)):return Part.makeCylinder(r,h,p(x,y,z),p(*d))
def box(x,y,z,a,b,c):return Part.makeBox(a,b,c,p(x,y,z))
s=Part.read('CAD/Mini180_R5_1.step').Solids
assert len(s)==51 and abs(s[47].BoundBox.ZMax-56.1)<.02
def check(key,tool,idx):
 for i in idx:
  if not tool.BoundBox.intersect(s[i].BoundBox):continue
  v=tool.common(s[i]).Volume
  assert abs(v)<1e-5, (key,i,v)
 print('tested',key,flush=True)
for y in [5.625,33.125]:
 check('MG90S driver D4.8 y='+str(y),cyl(106,y,25.7,2.4,70),[0,49])
 check('ear shank D2.3 y='+str(y),cyl(106,y,23.125,1.15,2.5),[0])
for x in [91.5,97.5]:
 check('horn driver D4 x='+str(x),cyl(x,14,41.8,2,50),[44,47,49])
 check('horn head D3.5 x='+str(x),cyl(x,14,41.75,1.75,1.4),[44,47,49])
check('horn centre driver D4 before door',cyl(106,14,38.95,2,50),[49])
check('M3 cap driver D5',cyl(105,46,57.6,2.5,65),[45,49])
for z,panel in [(59,14),(179,15)]:
 check('M3 panel D5 '+str(z),cyl(126.8,-32,z,2.5,33.9,(0,1,0)),[panel,50,16,17])
for z in [29.5,88.5,149.5,208.5]:
 check('LED flange D4.0 '+str(z),cyl(126.5,3,z,2,1,(0,1,0)),[14,15,16,17,50])
# path of a representative male/female servo plug. Thread before seating motor.
for z in [0,60,120,180]:
 check('plug transverse rear exit z='+str(z),box(101.8,12,7.5+z,42,8,4.7),[49-z//60*7,50,18,19])
check('servo wire 3.8x2 rear feed',box(104.1,30.72,6.2,3.8,4.3,2),[49,0])
check('servo wire 2x3.8 clearance along X',box(106,33,7.2,29,2,3.8),[49,0,50])
check('lead vertical chase 12x18',box(133,44,5,12,18,230),[18,19,50,49,42,35,28])
check('gland shank M12x10',cyl(152,86.2,20,6,10,(0,1,0)),[50,18,19])
# Insert door through front at raised height; lower onto stationary horn.
for j in range(27):
 shift=p(0,min(-25+j,0),1.3 if j<26 else 0)
 for ix in (47,):
  part=s[ix].copy();part.translate(shift)
  for ii in (49,0,1):
   if not part.BoundBox.intersect(s[ii].BoundBox):continue
   v=part.common(s[ii]).Volume
   assert abs(v)<1e-4,(j,ix,ii,v)
print('done',flush=True)
