from door import leaf,pivot
from cradle import cradle
"""Mini180, mm. Run with Python 3 and SolidCraft CLI."""
import os,json,subprocess,sys,math
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
os.chdir(Path(__file__).resolve().parent)
cli=os.getenv('SC','solidcraft-cli')
for d in ['CAD','Build','STL']:Path(d).mkdir(exist_ok=True)
ice='#e1ebec';mint='#69d4c5';blue='#114359';deep='#102e40';gold='#fbb558'
jobs={}
class Part:
 def __init__(s,n,color):
  s.n=n;s.color=color;s.ops=[]
 def add(s,k,**p):s.ops.append(dict(command=k,params=p))
 def shape(s,k,a,op,**kw):
  p=dict(name=a,**kw)
  if not s.ops:p.update(body_name=s.n)
  else:p.update(operation=op,targets=[s.n])
  s.add('solid.'+k,**p)
 def b(s,a,x,y,z,X,Y,Z,op='join'):
  s.shape('box',a,op,corner=[x,y,z],length=round(X-x,5),width=round(Y-y,5),height=round(Z-z,5))
 def cut(s,*v):s.b(*v,'cut')
 def c(s,a,x,y,z,r,h,ax='Z',op='cut'):
  s.shape('cylinder',a,op,base=[x,y,z],radius=r,height=h,axis=ax)
 def fil(s,a,r,edges):s.add('solid.fillet',body=s.n,name=a,radius=r,edges=edges)
 def export(s):
  s.add('appearance.assign',bodies=[s.n],color=s.color)
  jobs[s.n]=s.ops
# datum: front lower left. Each module occupies 60 mm of height.
pitch=60
p=Part('Chassis',blue)
p.b('Solid rear skin',0,94,0,180,96.2,240)
p.b('Left cheek',0,0,0,4,100,240)
p.b('Fixed guide',120,3.2,0,124,100,240)
p.b('Electrical wall',177.8,3.4,0,180,100,240)
for z in (0,238):p.b('End',123,3.4,z,179,95,z+2)
# Single ceiling shaped around the bearing bridge on tray 1.
p.b('Top over storage',2,0,238,95.85,95,240)
p.b('Top behind motor',95,54,238,121,95,240)
for i in range(4):
 z=i*pitch
 for x in (1.45,119.8):p.cut('Floor guide',x,-1,z+2.4,x+2.75,94,z+5.2)
 p.cut('Plug to electrical bay',119,-1,z+6.4,125,37,z+17.6)
 p.c('Side M3 through',-1,23,z+10.5,1.75,7,'X')
 p.c('Side M3 low head',-1,23,z+10.5,3.3,2.9,'X')
 p.cut('Thin centre of left wall',2.25,4,z+15,5,92,z+40)
 p.cut('Thin centre of shared partition',119,48,z+8,121.7,92,z+40)
 p.b('Cable bridge',123.6,36,z+20,127.5,46,z+34)
 p.cut('Tie eye',124.55,38,z+19,126.45,44,z+35)
for h in (0,120):
 for z in (10,108):
  p.cut('Panel hook',177,5.6,h+z-4.7,181,10.2,h+z+4.7)
 p.b('Panel fastening ear',123.5,4,h+55,130.5,14.2,h+63)
 p.c('M3 pilot 2.5',126.8,3,h+59,1.25,10.3,'Y')
p.c('M12 entry',152,93,20,6.2,6,'Y')
p.export()
p=Part('Cassette',ice)
p.b('Single floor',4.4,0,0,119.6,93.7,2.2)
for x in [4.4,117.2]:
 p.b('Guide root',x,8,1,x+2.4,91,4.6)
p.b('Left runner',2,8,2.4,5.5,91,4.6)
p.b('Right runner',118,8,2.4,122,91,4.6)
p.b('Side M3 lug',4.35,18,1,15.1,28,14.9)
p.c('M3 pilot into side lug',3,23,10.5,1.25,10.65,'X')
p.b('Servo shield only',96.4,4,1,98.6,39.4,57.95)
p.cut('Rotating arm relief',96,3,30,100,23,60)
cradle(p)
p.b('Lower shroud',96.4,0,1,119.6,1.6,35.2)
p.b('Front edge column',118.2,0,1,119.6,4.5,57.95)
p.b('Locating column',114,22,1,119.6,28,57.95)
p.c('Bridge locator',116.8,25,57.5,1.55,1.8,'Z','join')
p.b('Bridge',96.4,0,43.5,119.5,1.6,48.7)
p.b('Door rebate',91.4,7,1,98,10,30)
p.b('Hinge backing',98,37,1,119.6,39.4,57.95)
p.b('M3 post near pivot',101,42,1,109,50,55.5)
p.b('Post brace',104,39,1,106,43,54)
p.c('M3 direct 2.5 pilot',105,46,46,1.25,11)
# move unused lower polymer out of a long tapping post
p.cut('Hollow post lower',103,44,3,110,48,40)
p.export()
p=Part('Cap',ice)
p.b('Bearing bridge',96.4,0,57.95,119.6,53.4,59.55)
p.c('Bridge location hole',116.8,25,57,1.85,4)
p.b('Pivot pad',100,7,56.9,112,22,58.5)
p.b('Hinge stiffener',102,21,56.9,108,36.5,58.5)
p.b('Single retaining screw land',100.5,41.5,55.5,109.5,50.5,58.5)
p.c('M3 slip',105,46,55,1.75,6)
p.c('Button head seat',105,46,57.6,3.3,3)
p.c('Through bore for drop-in pin',106,14,56,2.7,5)
p.c('Recess for 8 mm head',106,14,58.15,4.3,2)
for y in (8,17.5):p.cut('Lift slot for tweezers',104.6,y,57.75,107.4,y+2.5,61)
p.export()
p=Part('Door',mint)
leaf(p)
p.export()
p=Part('Pin',gold)
pivot(p)
p.export()
for screen in (True,False):
 p=Part('Display' if screen else 'Controls',blue)
 p.b('Face plate',122.4,0,.35,180,3,119.65)
 for z in (10,108):
  p.b('Hook leg',174.6,2.6,z-4,176.55,9.45,z+4)
  p.b('Engage right wall',176.1,6.25,z-4,179.6,9.45,z+4)
 p.b('M3 local bearing pad',124.5,2.5,55,130.5,4,63)
 p.c('Single M3 clearance',126.8,-1,59,1.75,6,'Y')
 p.c('Button head recess',126.8,-1,59,3.3,2.9,'Y')
 for z in (29.5,88.5):p.c('LED',126.5,-1,z,1.65,5,'Y')
 if screen:
  p.cut('TFT window',131.2,-1,28.7,175.8,4,89.3)
  for x in (129,176.1):
   for h in (23,73):p.b('Board guide',x,2.5,h,x+(1 if x>170 else 1.9),6,h+22)
  for z in (18.3,98):p.b('Locator',134,2.5,z,173,6,z+1.7)
 else:
  p.c('Button',152,-1,91,6.2,6,'Y')
  p.cut('Cross',149,-1,39,155,4,63)
  p.cut('Cross',140,-1,48,164,4,54)
  for i in range(5):
   x=140+6*i
   p.cut('Sound grille',x-1,-1,15+abs(2-i)*2,x+1,4,31-abs(2-i)*2)
 p.export()
p=Part('Carrier',blue)
p.b('Board plate',172.2,39,13,174.2,88,90)
for y in (44,83):
 for z in (29,69):p.cut('Cable tie',171,y-1.2,z-2,175,y+1.2,z+2)
for z in (16,77):p.b('Adhesive land',174,42,z,177,85,z+7)
for y in (52,73):p.b('PCB support',168.8,y,21,173,y+3,77)
p.cut('Relief',171,56,26,175,70,74)
p.export()
def make(pair):
 name,ops=pair
 js='Build/'+name+'.json'
 Path(js).write_text(json.dumps(ops,indent=1))
 out='CAD/'+name
 flags=['--out',out+'.step','--save',out+'.sc']
 if name not in ['Mini180_R5_1','Open_R5_1','Service_R5_1','Joint','Harness','Stage','Rear']: flags+=['--out','STL/'+name+'.stl']
 cmd=[cli,'run',js,*flags,'--quiet','--json-out','Build/'+name+'.measure.json']
 r=subprocess.run(cmd,capture_output=True,text=True)
 print(name,r.returncode,r.stderr[-500:],flush=True)
 return r.returncode
def run(items):
 with ThreadPoolExecutor(5) as pool:
  if any(list(pool.map(make,items))):sys.exit(1)
if __name__=='__main__':run(jobs.items())
