import FreeCAD as App, Part
for n in ('Mini180_R5_1','Open_R5_1','Service_R5_1'):
 s=Part.read('CAD/'+n+'.step')
 print(n,len(s.Solids),s.BoundBox, sum(x.isValid() for x in s.Solids),flush=True)
