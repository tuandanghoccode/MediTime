def cradle(p):
 for y,y0,y1,tag in [(5.625,1.6,7.35,'Front'),(33.125,31.4,37,'Rear')]:
  p.b(tag+' servo seat',99,y0,2,113,y1,23.125)
  p.c(tag+' screw pilot',106,y,14.5,0.9,10)
  p.cut(tag+' cable entry',101,y0-1,3.5,114,y1+1,12.5)
