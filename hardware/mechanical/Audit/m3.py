import FreeCAD as App,Part
from math import isclose
s=Part.read('CAD/Mini180_R5_1.step').Solids
def verify(ix,axis,point,lo,hi,r):
 for face in s[ix].Faces:
  cyl=face.Surface
  if not isinstance(cyl,Part.Cylinder) or abs(cyl.Radius-r)>1e-5:continue
  a=cyl.Axis
  if abs(abs(a[axis])-1)>1e-5:continue
  if any(abs(cyl.Center[i]-point[i])>1e-5 for i in range(3) if i!=axis):continue
  bb=face.BoundBox
  if abs((bb.XMin,bb.YMin,bb.ZMin)[axis]-lo)<.001 and abs((bb.XMax,bb.YMax,bb.ZMax)[axis]-hi)<.001:return
 raise AssertionError((ix,axis,point,lo,hi,r))
for i in range(4):
 h=60*i
 pt=(105,46,h)
 verify(49-i*7,2,pt,h+46,h+55.5,1.25)
 verify(45-i*7,2,pt,h+55.5,h+57.6,1.75)
 verify(45-i*7,2,pt,h+57.6,h+59.55,3.3)
 verify(48-i*7,2,pt,h+47.6,h+57.6,1.23)
 verify(48-i*7,2,pt,h+57.6,h+59.25,2.85)
 print('Cap',4-i,'OK: M3x10, D2.5 x 9.5, grip 2.1, bottom clearance 1.6, D6.6 x 1.95',flush=True)
for i in range(2):
 pt=(126.8,0,59+120*i)
 verify(50,1,pt,4,13.3,1.25)
 verify(14+i,1,pt,1.9,4,1.75)
 verify(14+i,1,pt,0,1.9,3.3)
 verify(12+i,1,pt,1.9,11.9,1.23)
 verify(12+i,1,pt,.25,1.9,2.85)
 print('Panel',i,'OK: M3x10, D2.5 x 9.3, grip 2.1, bottom clearance 1.4, D6.6 x 1.9',flush=True)

for i in range(4):
 pt=(0,23,10.5+60*i)
 verify(50,0,pt,0,1.9,3.3)
 verify(50,0,pt,1.9,4,1.75)
 verify(49-7*i,0,pt,4.35,13.65,1.25)
 verify(8+i,0,pt,1.9,11.9,1.23)
 verify(8+i,0,pt,.25,1.9,2.85)
 print('Side',4-i,'OK: M3x10, D2.5 x 9.3, grip 2.1, bottom clearance after clamping 1.4')
for i in range(4):
 h=60*i; pt=(106,14,h)
 pin,cap,door=(n-7*i for n in (44,45,47))
 verify(pin,2,pt,h+48.45,h+58.15,2.5)
 verify(pin,2,pt,h+58.15,h+59.35,4)
 verify(cap,2,pt,h+56.9,h+58.15,2.7)
 verify(cap,2,pt,h+58.15,h+59.55,4.3)
 verify(door,2,pt,h+50,h+56,2.8)
 assert abs(s[cap].BoundBox.ZMax-s[pin].BoundBox.ZMax-.20)<.001
 if i<3:
  assert abs(s[42-i*7].BoundBox.ZMin-s[pin].BoundBox.ZMax-.65)<.001
 print('Checked drop-in pin and seat',4-i,'head below top by 0.20, through bore D5.4, door D5.6')
