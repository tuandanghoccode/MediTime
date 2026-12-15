"""Check shipped firmware, the partition offsets and code included in flash."""
import gzip
import re
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

binary = Path('bin/9341')
merged = (binary/'MediTime.ino.merged.bin').read_bytes()
assert len(merged) == 4 * 1024 * 1024
for line in (binary/'flash_args').read_text().splitlines()[1:]:
    offset, filename = line.split()
    start = int(offset, 16)
    chunk = (binary/filename).read_bytes()
    assert merged[start:start+len(chunk)] == chunk, filename
    print(offset, filename, 'OK')
payload = bytes(map(int, re.findall(r'\d+',Path('MediTime/page.h').read_text().split('{',1)[1])))
assert payload in (binary/'MediTime.ino.bin').read_bytes()
page = gzip.decompress(payload).decode()
assert 'const DEMO=false' in page and 'Vitamin C' not in page and 'function simulate' not in page
assert Path('web/app.js').read_text() in page
with TemporaryDirectory() as d:
    js = Path(d)/'embedded.js'
    js.write_text(page.split('<script>')[1].split('</script>')[0])
    subprocess.run(['node','--check',js],check=True)
    exe = Path(d)/'logic'
    subprocess.run(['g++','-Wall','-Wextra','-std=c++17','tests/test.cpp','-o',exe],check=True)
    subprocess.run([exe],check=True)
    sweep = Path(d)/'sweep'
    subprocess.run(['g++','-std=c++17','-IMediTime','tests/sweep.cpp','-o',sweep],check=True)
    subprocess.run([sweep],check=True)
    subprocess.run(['node','tests/web.cjs'],check=True)
print('Firmware, web payload and logic checks OK.')
