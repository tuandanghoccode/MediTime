exec(open('Audit/fit.py').read().split('for y in [5.625')[0])
for i in range(4):
 h=60*i
 check('side driver D5',cyl(-60,23,10.5+h,2.5,61.9,(1,0,0)),[50])
 check('side M3 full diameter',cyl(1.9,23,10.5+h,1.5,2.1,(1,0,0)),[50])
 # 0.35 mm between left wall and fastening lug before clamping
 for idx in [49,48,47,45,44]:
  part=s[idx-7*i].copy();part.translate(p(-.35,0,0))
  check('tight tray %d, part %d'%(4-i,idx),part,[50,8+i])
 for angle in range(0,93,2):
  door=s[47-7*i].copy()
  door.rotate(p(106,14,0),p(0,0,1),angle)
  door.translate(p(-.35,0,0))
  check('clamped door %d, angle %d'%(4-i,angle),door,[50])
