import FreeCAD as App,Part
s=Part.read("CAD/Mini180_R5_1.step")
for i,b in enumerate(s.Solids):
 print(i,tuple(round(a,2) for a in (b.BoundBox.XMin,b.BoundBox.YMin,b.BoundBox.ZMin,b.BoundBox.XMax,b.BoundBox.YMax,b.BoundBox.ZMax)),b.isValid(),round(b.Volume,2),flush=True)
