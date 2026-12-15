from pathlib import Path
import tempfile,subprocess
for sketch in [Path('MediTime/MediTime.ino')]:
 if not sketch.exists():continue
 src=sketch.read_text()
 code=src[src.index('  // Four 80 px zones'):src.index('  static uint32_t last')]
 with tempfile.TemporaryDirectory() as tmp:
  test=Path(tmp)/'dots.cpp'
  test.write_text('''
#include <stdint.h>
#include <cassert>
constexpr int LED_PINS[]={13,12,14,22},LED_ON=0,LED_OFF=1,green=0x4F36,amber=0xFE46;
int tick=0,led[40],calls=0,dot[4];
int millis(){return tick;}
struct {bool open=false;bool busy(){return open;}} db;
void digitalWrite(int p,int v){led[p]=v;}
struct {void fillCircle(int x,int y,int r,int c){
 assert(x==15&&r==8&&y%80==40&&y<320);dot[y/80]=c;calls++;
}} tft;
void show(int box){
'''+code+'''
}
int main(){
 for(int b=0;b<=4;b++)for(bool open:{false,true})for(int t:{0,499,500,999,1000}){
  db.open=open;tick=t;show(b);
  for(int j=0;j<4;j++){
   bool lit=(j+1==b)&&(open||t%1000<500);
   assert(led[LED_PINS[j]]==!lit);
   assert(dot[j]==(lit?(open?green:amber):0x428D));
  }
  int before=calls;show(b);assert(before==calls);
 }
}
'''.replace('int main()', '#include <initializer_list>\nint main()'))
  subprocess.run(['g++','-std=c++17',test,'-o',tmp+'/test'],check=True)
  subprocess.run([tmp+'/test'],check=True)
  print('Dot/LED checks passed',sketch)
