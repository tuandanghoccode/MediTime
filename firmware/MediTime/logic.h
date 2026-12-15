#pragma once
#include <initializer_list>
#include <stdint.h>
#include <stddef.h>
#include <string.h>
#include <stdlib.h>

constexpr int COUNT=12, HISTORY=16, WINDOW=30;
struct Reminder {
  char name[49]{};
  int box=0, minute=0;
  uint32_t handledDay=0;
};
struct Motor { int pin=0, shut=0, opened=0; };
struct Event { char name[49]; int box; uint32_t scheduled, at; bool confirmed; };
inline bool validMotor(int,int);
struct Cabinet {
  uint32_t version=3, revision=1;
  bool automatic[4]{};
  int manual=0;
  Reminder list[COUNT];
  Motor motor[4]={{26,1000,1900},{25,1000,1900},{33,1000,1900},{32,1000,1900}};
  int button=0;
  Event history[HISTORY]{};
  int active=-1; // Persist before PWM, including across a reset.
  uint32_t occurrence=0;
  // Keep the complete v2 layout above intact for in-place migration.
  struct Course { uint32_t start=0,end=0; int group=0; };
  Course plan[COUNT]{};
  bool restore(size_t size){
    if(size==offsetof(Cabinet,plan) && version==2){
      for(int i=0;i<COUNT;i++)plan[i]={0,0,i};
      version=3;
    }else if(size!=sizeof(Cabinet))return false;
    return valid();
  }
  bool includes(int i,uint32_t day) const {
    auto p=plan[i];return day>=p.start && (!p.end || day<=p.end);
  }
  uint32_t nextTime(int i,uint32_t now) const {
    auto &r=list[i];if(!r.box||!now)return 0;
    uint32_t d=now/1440+(now%1440>=uint32_t(r.minute));
    if(d<=r.handledDay)d=r.handledDay+1;
    if(d<plan[i].start)d=plan[i].start;
    return includes(i,d)?d*1440+r.minute:0;
  }
  void eraseGroup(int id){
    int g=plan[id].group;
    for(int k=0;k<COUNT;k++)if(list[k].box && plan[k].group==g){
      list[k]=Reminder{};plan[k]=Course{};
    }
  }
  const char *editGroup(int id,int box,const char *name,int *times,int count,int start,int days){
    if(id != -1 && (id<0 || id>=COUNT || !list[id].box))return "Lịch không tồn tại.";
    if(count<1 || count>COUNT || box<1 || box>4 || !*name || strlen(name)>48)return "Kiểm tra thông tin lịch.";
    if(start<0 || start>100000 || days<0 || days>3650 || (days && !start))return "Kiểm tra ngày bắt đầu và số ngày.";
    uint32_t end=days?start+days-1:0;
    int old=id<0?-1:plan[id].group,slots[COUNT],freeCount=0;
    uint32_t handled[COUNT]={};
    for(int k=0;k<COUNT;k++)if(!list[k].box || plan[k].group==old)slots[freeCount++]=k;
    if(count>freeCount)return "Tủ chỉ lưu được 12 khung giờ. Hãy xóa lịch đã kết thúc.";
    for(int i=0;i<count;i++){
      if(times[i]<0 || times[i]>=1440)return "Giờ không hợp lệ.";
      for(int j=0;j<i;j++)if(times[i]==times[j])return "Các giờ uống phải khác nhau.";
      for(int k=0;k<COUNT;k++){
        auto &r=list[k];auto p=plan[k];
        if(r.box!=box || r.minute!=times[i])continue;
        if(p.group==old)handled[i]=r.handledDay;
        else if((!end || p.start<=end) && (!p.end || p.end>=uint32_t(start)))return "Ngăn đã có lịch trùng giờ trong khoảng ngày này.";
      }
    }
    if(id>=0)eraseGroup(id);
    for(int j=0;j<count;j++){
      int k=slots[j];auto &r=list[k];
      strcpy(r.name,name);r.box=box;r.minute=times[j];r.handledDay=handled[j];
      plan[k]={uint32_t(start),end,slots[0]};
    }
    return nullptr;
  }
  int due(uint32_t now) const {
    if(active>=0) return active;
    if(!now) return -1;
    int best=-1;
    uint32_t earliest=now+1;
    for(int i=0;i<COUNT;i++){
      const auto &r=list[i];
      if(!r.box) continue;
      uint32_t t=latest(i,now);
      if(includes(i,t/1440) && now-t<WINDOW && t/1440>r.handledDay && t<earliest){
        best=i; earliest=t;
      }
    }
    return best;
  }
  uint32_t latest(int i,uint32_t now) const {
    uint32_t t=now/1440*1440+list[i].minute;
    return t>now?t-1440:t;
  }
  void record(int i,uint32_t now,bool yes){
    uint32_t t=active>=0?occurrence:latest(i,now);
    auto &r=list[i];
    r.handledDay=t/1440;
    memmove(history+1,history,sizeof(Event)*(HISTORY-1));
    auto &e=history[0];
    strcpy(e.name,r.name);
    e.box=r.box; e.scheduled=t; e.at=now; e.confirmed=yes;
    active=-1; occurrence=0;
  }
  bool busy() const { return manual || active>=0; }
  int movingBox() const {return manual?manual:(active<0?0:list[active].box);}
  bool valid() const {
    if(version!=3 || active < -1 || active>=COUNT || manual<0 || manual>4 || (button!=0 && button!=21))return false;
    if(active>=0 && (manual || !occurrence || !list[active].box))return false;
    for(auto p:plan)if(p.group<0 || p.group>=COUNT || p.start>100000 || (p.end && (p.end<p.start || p.end-p.start>=3650)))return false;
    const int pins[]={26,25,33,32};
    for(int j=0;j<4;j++){
      auto m=motor[j];
      if(m.pin!=pins[j] || !validMotor(m.shut,m.opened))return false;
    }
    for(auto &r:list) if(r.box<0 || r.box>4 || r.minute<0 || r.minute>=1440 || r.name[48])return false;
    for(auto &e:history) if(e.box<0 || e.box>4 || e.name[48])return false;
    return true;
  }
  bool shouldOpen(uint32_t now,uint32_t previous) const {
    if(!previous || now!=previous+1 || busy())return false;
    int i=due(now);
    return i>=0 && latest(i,now)==now && automatic[list[i].box-1];
  }
  bool freePin(int pin,int except) const {
    if(!pin) return true;
    if(pin!=21 && pin!=25 && pin!=26 && pin!=32 && pin!=33) return false;
    if(except!=4 && button==pin) return false;
    for(int i=0;i<4;i++) if(i!=except && motor[i].pin==pin) return false;
    return true;
  }
};
inline bool validMotor(int a,int b){
  return a>=600 && a<=2400 && b>=600 && b<=2400 && abs(a-b)>=20 && abs(a-b)<=1000;
}
inline int parseTime(const char *s){
  if(strlen(s)!=5 || s[2]!=':') return -1;
  for(int i:{0,1,3,4}) if(s[i]<'0'||s[i]>'9') return -1;
  int h=atoi(s),m=atoi(s+3);
  return h<24 && m<60?h*60+m:-1;
}
