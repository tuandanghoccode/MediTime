from pathlib import Path
import math
def insert(arm=False,z=0,a=0,num=1):
 # rotate X=>-Y, Y=>Z, Z=>-X
 c=round(math.cos(math.radians(a)),10);s=round(math.sin(math.radians(a)),10)
 mat=[c,0,s,106,s,0,-c,14,0,1,0,z+36.5] if arm else [0,0,-1,106,-1,0,0,19.375,0,1,0,z+16]
 file='shoulder-unidir' if arm else 'mg90s'
 return dict(path=str(Path('Vendor/'+file+'.step').resolve()),name=('Horn' if arm else 'MG90S')+str(num),matrix=mat,flatten=True)
