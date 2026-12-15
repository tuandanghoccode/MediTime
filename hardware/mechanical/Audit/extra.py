exec(open('Audit/fit.py').read().split('for y in [5.625')[0])
for i in range(4):
 z=i*60
 # rectangular plug exits sideways before servo is installed in the free tray
 check('plug-in-cassette-'+str(i),box(101.8,12,7.5+z,42,8,4.7),[49-i*7,50,18,19])
 # Envelope entering from front of cabinet, before fascia. Plug held in empty service bay
 check('lead-bay-'+str(i),box(130,-1,6.5+z,14,35,4.7),[49-i*7,50,18,19])
 check('lead-stub-'+str(i),box(113.6,-1,7+z,19,36,3.8),[50])
 check('barrel-'+str(i),cyl(126.5,3,29.5-(i%2)+z,1.9,1.2,(0,1,0)),[50])
 bead=cyl(126.5,3,29.5-(i%2)+z,1.9,1.2,(0,1,0))
 print('flange D3.8 to housing mm',bead.distToShape(s[50])[0])
for i in (0,120):
 check('Full thread panel through',cyl(126.8,1.9,i+59,1.5,2.1,(0,1,0)),[14,15])
check('M3 full thread through',cyl(105,46,55.5,1.5,2.1),[45])
check('arm mount 1.6 shank',cyl(91.5,14,38.55,.8,3.2),[47])
check('arm mount 1.6 shank',cyl(97.5,14,38.55,.8,3.2),[47])
check('plug 8 x 4.7 anchored cable through front opening',box(111.5,31.0,7.5,33,4.7,8),[50])
# flange during front cover removal
for z in (29.5,88.5,149.5,208.5):
 for dia in (3.8,4):
  f=cyl(126.5,3,z,dia/2,1.2,(0,1,0))
  mind=5;mx=0
  for j in range(19):
   mind=min(mind,f.distToShape(s[50])[0])
   if mind<1e-5:mx=max(mx,f.common(s[50]).Volume)
   if j<10:
    f.rotate(p(178-j*.075,7.8,0),p(0,0,1),1)
    f.translate(p(-.075,-.009,0))
   else:f.translate(p(-.45,0,0))
  print('LED removal',z,dia,mind,mx,flush=True)
