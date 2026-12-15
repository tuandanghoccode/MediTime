#include "../MediTime/logic.h"
#include <cassert>
int main(){
  Cabinet c;
  uint32_t day=21000*1440;
  assert(c.due(0)==-1);
  c.list[0]={"A",1,1435};
  c.list[1]={"B",2,0};
  assert(c.due(day-6)==-1 && c.due(day)==0);
  c.record(0,day,true);
  assert(c.due(day)==1 && c.history[0].scheduled==day-5);
  c.record(1,day,false);
  assert(c.due(day)==-1 && c.due(day-1)==-1);
  assert(c.due(day+1440+30)==-1);
  assert(c.due(day+1440+29)==1);
  c.active=1; c.occurrence=day+1440;
  assert(c.due(day+1550)==1);
  c.record(1,day+1550,true);
  assert(c.history[1].box==2 && !c.history[1].confirmed);
  c.button=21;
  assert(!c.freePin(21,0)&&!c.freePin(32,0)&&c.freePin(32,3)&&!c.freePin(12,0));
  assert(validMotor(1900,1000)&&!validMotor(500,1200)&&!validMotor(900,2100));
  assert(parseTime("23:59")==1439 && parseTime("24:00")==-1 && parseTime("00:60")==-1 && parseTime("-1:00")==-1);

  Cabinet t;
  assert(t.valid());
  assert(t.motor[0].pin==26 && t.motor[1].pin==25 && t.motor[2].pin==33 && t.motor[3].pin==32);
  t.list[0]={"Sáng",3,75};
  t.list[1]={"Khác",2,75};
  assert(!t.shouldOpen(day+75,day+74));
  t.automatic[2]=true;
  assert(t.shouldOpen(day+75,day+74) && !t.shouldOpen(day+75,0));
  assert(!t.shouldOpen(day+76,day+75) && !t.shouldOpen(day+75,day+72));
  t.manual=4;assert(!t.shouldOpen(day+75,day+74)); t.manual=0;
  t.active=0;t.occurrence=day+75;
  Cabinet restored=t;
  assert(restored.valid() && restored.movingBox()==3 && restored.due(day+200)==0);
  restored.record(0,day+78,true);
  assert(restored.due(day+78)==1);
  restored.record(1,day+80,false);
  assert(restored.due(day+80)==-1 && restored.due(day+1440+75)==0);
  assert(restored.history[1].confirmed && !restored.history[0].confirmed);
  restored.active=500; assert(!restored.valid());
  restored.active=-1;restored.motor[1].pin=26;assert(!restored.valid());

  Cabinet course;
  int times[]={480,1200},dup[]={480,480};
  const int start=21000;
  assert(!course.editGroup(-1,1,"A",times,2,start,5));
  course.automatic[0]=true;
  assert(course.nextTime(0,day-2000)==day+480);
  assert(course.due(day-1440+480)<0);
  for(int n=0;n<5;n++)for(int i=0;i<2;i++){
    uint32_t when=day+1440*n+times[i];
    assert(course.due(when)==i && course.shouldOpen(when,when-1));
    course.record(i,when,true);assert(course.due(when)<0);
  }
  assert(!course.nextTime(0,day+5*1440));
  assert(course.due(day+5*1440+480)<0);
  assert(course.editGroup(1,1,"A",dup,2,start,5));
  assert(course.editGroup(-1,1,"A",times,2,start+4,5));
  assert(!course.editGroup(-1,1,"A",times,2,start+5,0));
  assert(course.due(day+5*1440+480)==2);
  assert(!course.editGroup(1,1,"B",times,2,start,5));
  assert(course.list[0].handledDay==start+4 && course.list[1].handledDay==start+4);
  course.eraseGroup(1);assert(!course.list[0].box && course.list[2].box);
  Cabinet old;
  old.version=2;old.list[3]={"A",1,480,20999};old.list[5]={"B",2,480};
  assert(old.restore(offsetof(Cabinet,plan)) && old.due(day+480)==3);
  old.eraseGroup(3);assert(old.due(day+480)==5);
  int late[]={1435};Cabinet midnight;
  assert(!midnight.editGroup(-1,1,"A",late,1,start,1));
  assert(midnight.due(day+1441)==0 && midnight.due(day+1440+25)<0);
}
