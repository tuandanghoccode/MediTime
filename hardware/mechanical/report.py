import sys,json
for f in sys.argv[1:]:
 for v in json.load(open(f)):
  if 'interferences' not in v:continue
  print(f,v['checked'],len(v['unchecked']),[(o['a'],o['b'],round(o['volume_mm3'],3)) for o in v['interferences']])
