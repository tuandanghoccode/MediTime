from pathlib import Path
import gzip
def html(demo):
 js='const DEMO='+str(demo).lower()+';\n'
 if demo:js+=Path('web/demo.js').read_text()
 js+=Path('web/app.js').read_text()
 return Path('web/template.html').read_text().replace('%%JS%%',js).replace('%%ART%%',Path('web/art.svg').read_text())
Path('dist').mkdir(exist_ok=True)
Path('dist/index.html').write_text(html(True))
data=gzip.compress(html(False).encode(),mtime=0)
Path('MediTime/page.h').write_text('#pragma once\nstatic const unsigned char PAGE[] PROGMEM = {\n'+'\n'.join(','.join(map(str,data[i:i+24]))+',' for i in range(0,len(data),24))+'\n};\n')
print('Embedded web',len(data),'bytes')
