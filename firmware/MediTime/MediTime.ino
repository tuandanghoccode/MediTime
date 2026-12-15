#include "settings.h"
#include "page.h"
#include <WiFi.h>
#include <WebServer.h>
#include <Preferences.h>
#ifndef TFT_DRIVER
#define TFT_DRIVER 9341  // 9341 = ILI9341, 7789 = ST7789
#endif

#include <SPI.h>
#include <Adafruit_GFX.h>

constexpr int PIN_SCK = 18, PIN_SDI = 23, PIN_SDO = 19;
constexpr int PIN_CS = 27, PIN_DC = 17, PIN_RST = 16;
constexpr uint32_t SPI_HZ = 16000000;
// LED active LOW. GPIO12 (MTDI) phai o muc LOW khi reset, truoc setup().
constexpr uint8_t LED_PINS[] = {13, 12, 14, 22};
constexpr uint8_t LED_ON = LOW, LED_OFF = HIGH;

#if TFT_DRIVER == 9341
#include <Adafruit_ILI9341.h>
Adafruit_ILI9341 tft(PIN_CS, PIN_DC, PIN_RST);
#elif TFT_DRIVER == 7789
#include <Adafruit_ST7789.h>
Adafruit_ST7789 tft(PIN_CS, PIN_DC, PIN_RST);
#else
#error "Chon 9341 hoac 7789"
#endif
#include "logic.h"
#include "font.h"
#include "footer.h"
#include <esp_random.h>
#include <sys/time.h>

Preferences prefs;
Cabinet db;
WebServer web(80);
String pass,webPass,token,bootTicket,browserKey,lan;
bool allowWeb(){
  if(web.client().localIP()==WiFi.softAPIP())return true;
  if(browserKey.length() && web.header("Cookie").indexOf("MediTime="+browserKey)>=0)return true;
  if(web.authenticate("admin",webPass.c_str()))return true;
  web.requestAuthentication(DIGEST_AUTH,"MediTime");
  return false;
}
bool storageOK=false, clockOK=false, recovery=false, apOK=false;
constexpr uint16_t bg=0x08E5, card=0x11E8, green=0x4F36, white=0xFFFF, amber=0xFE46;

uint32_t minutesNow(){
  return clockOK ? (time(nullptr)+7*3600)/60 : 0;
}
String hm(uint32_t t){
  char buf[8];
  snprintf(buf,sizeof buf,"%02u:%02u",unsigned(t/60%24),unsigned(t%60));
  return buf;
}
void label(int x,int y,String s,uint16_t color=white){
  const uint8_t *p=(const uint8_t*)s.c_str();
  while(*p && x<(y==15?230:216)){
    unsigned code=*p++;
    if(code>=128){
      int n=code<224?1:code<240?2:3;
      code&=127>>(n+1);
      while(n-- && (*p&192)==128) code=(code<<6)|(*p++&63);
    }
    auto g=&glyphs['?'-32];
    for(auto &v:glyphs) if(v.code==code){g=&v;break;}
    tft.drawBitmap(x,y,g->data,24,24,color);
    x+=g->width;
  }
}
bool save(){
  ++db.revision;
  storageOK=prefs.putBytes("cabinet",&db,sizeof db)==sizeof db;
  return storageOK;
}
// One finite PWM burst per command. No holding torque after detach.
bool moveDoor(Motor m,bool open){
  if(!m.pin || !validMotor(m.shut,m.opened) || !ledcAttach(m.pin,50,16)) return false;
  int a=open?m.shut:m.opened, b=open?m.opened:m.shut;
  bool ok=true;
  for(int j=0;j<=50 && ok;j++){
    int us=a+(b-a)*j/50;
    ok=ledcWrite(m.pin,(us*65536UL+10000)/20000);
    delay(20);
  }
  delay(250);
  ledcWrite(m.pin,0);
  bool detached=ledcDetach(m.pin);
  pinMode(m.pin,OUTPUT); digitalWrite(m.pin,LOW);
  return ok && detached;
}
bool act(String action,int i,uint32_t occurrence){
  uint32_t now=minutesNow();
  if(!storageOK || db.manual || !now || i<0 || i>=COUNT || i!=db.due(now)) return false;
  if(occurrence!=(db.active>=0?db.occurrence:db.latest(i,now))) return false;
  auto m=db.motor[db.list[i].box-1];
  if(action=="open" && db.active<0 && m.pin){
    db.active=i; db.occurrence=occurrence;
    if(!save()) return false;
    recovery=!moveDoor(m,true);
    return !recovery;
  }
  if(action=="ack" && db.active<0) db.record(i,now,true);
  else if(action=="skip" && db.active<0) db.record(i,now,false);
  else if((action=="confirm" || action=="cancel") && db.active==i){
    if(!moveDoor(m,false)){recovery=true;return false;}
    db.record(i,now,action=="confirm"); recovery=false;
  } else return false;
  return save();
}

uint32_t previousMinute=0;
bool synced=false;
String msgToken(){
  char s[34]; snprintf(s,sizeof s,"%08lx%08lx%08lx%08lx",(unsigned long)esp_random(),(unsigned long)esp_random(),(unsigned long)esp_random(),(unsigned long)esp_random());
  return String(s);
}
void footerLine(int y, const String &text, uint16_t color){
  int x=135-int(text.length())*4;
  for(char c:text){
    tft.drawBitmap(x,y,footerFont[(c>=32 && c<=126?c:'?')-32],8,16,color);
    x+=8;
  }
}
void displayState(){
  uint32_t n=minutesNow();
  int i=db.due(n), box=db.movingBox();
  if(!box && i>=0)box=db.list[i].box;
  // Four 80 px zones, top to bottom. Update only a dot whose LED changed.
  static uint16_t dots[4]={};
  const bool lit=db.busy() || millis()%1000<500;
  for(int j=0;j<4;j++){
    bool on=box==j+1 && lit;
    digitalWrite(LED_PINS[j],on?LED_ON:LED_OFF);
    uint16_t color=on?(db.busy()?green:amber):0x428D;
    if(dots[j]!=color){
      tft.fillCircle(15,40+80*j,8,color);
      dots[j]=color;
    }
  }
  static uint32_t last=UINT32_MAX,rev=0;
  static bool fault=false;
  IPAddress ip=WiFi.localIP();
  String addr=WiFi.status()==WL_CONNECTED && uint32_t(ip)!=0?ip.toString():String("");
  if(n==last && rev==db.revision && fault==recovery && addr==lan)return;
  lan=addr;
  if(lan.length())Serial.println("LAN "+lan);
  last=n; rev=db.revision; fault=recovery;
  tft.fillRect(30,0,210,320,bg);
  // Keep the existing "mini180" NVS namespace across the rename.
  tft.fillRoundRect(33,13,27,27,7,green);
  tft.fillRect(43,16,7,21,bg);tft.fillRect(36,23,21,7,bg);
  tft.fillCircle(46,26,6,green);tft.fillCircle(46,26,5,bg);
  tft.drawFastVLine(46,22,5,green);tft.drawLine(46,26,49,28,green);
  label(64,15,"MediTime",white);
  const bool onlineNow=lan.length()>0;
  const uint16_t netColor=onlineNow?0x47ED:0x94B2;
  if(strlen(HOME_SSID)){
    int width=0;
    for(const unsigned char *c=(const unsigned char*)HOME_SSID;*c;c++){
      if(*c<32 || *c>126){width=100;break;}
      width+=glyphs[*c-32].width;
    }
    if(width<=72)label(232-width,15,HOME_SSID,netColor);
    else {
      String ssid=String(HOME_SSID).substring(0,12);
      tft.setTextSize(1);tft.setTextColor(netColor);
      tft.setCursor(232-6*ssid.length(),23);tft.print(ssid);
    }
  }else label(202,15,"AP",apOK?green:amber);
  tft.setTextSize(4); tft.setTextColor(white); tft.setCursor(75,55); tft.print(n?hm(n):"--:--");
  tft.fillRoundRect(35,104,200,140,12,card);
  if(!storageOK || !apOK)label(44,113,!storageOK?"Lỗi bộ nhớ NVS":"Lỗi Wi-Fi",amber);
  else if(db.busy() || i>=0){
    label(44,120,"NGĂN "+String(box)+(db.manual?"": "    "+hm(db.list[i].minute)),amber);
    label(44,160,db.manual?"Mở thủ công":String(db.list[i].name));
    label(44,200,recovery?"Kiểm tra cửa":db.busy()?"Chờ đóng ngăn":"Đến giờ uống",green);
  }else{
    uint32_t next=0;int j=-1;
    for(int k=0;k<COUNT;k++){
      uint32_t t=db.nextTime(k,n);
      if(t && (!next || t<next)){j=k;next=t;}
    }
    label(44,120,!n?"Cần đặt giờ":j<0?"Chưa có lịch":"Lịch tiếp theo",green);
    label(44,160,n && j>=0?String(db.list[j].name):"Mở web để cài đặt");
    if(n && j>=0)label(44,200,hm(next)+"  Ngăn "+String(db.list[j].box)+(next/1440>n/1440?" +"+String(next/1440-n/1440)+"d":""));
  }
  tft.drawFastHLine(42,255,62,card);tft.drawFastHLine(166,255,62,card);
  footerLine(248,"MT-04",0x94B2);
  footerLine(266,lan.length()?lan:"192.168.4.1",0xBDF7);
  footerLine(287,lan.length()?"admin / "+webPass:"MediTime / "+pass,green);
}
String quote(const char *p){
  String out="\"";
  while(*p){char c=*p++;if(c=='"' || c=='\\')out+='\\'; if(uint8_t(c)>=32)out+=c;}
  return out+"\"";
}
void state(){
  String s; s.reserve(4200);
  uint32_t n=minutesNow();
  int i=db.due(n);
  s="{\"token\":"+quote(token.c_str())+",\"rev\":"+String(db.revision)+",\"now\":"+String(n)+",\"due\":"+String(i)+",\"occ\":"+String(i<0?0:db.active>=0?db.occurrence:db.latest(i,n));
  s+=",\"active\":"+String(db.active)+",\"manual\":"+String(db.manual)+",\"fault\":"+String(recovery)+",\"ok\":"+String(storageOK)+",\"ntp\":"+String(synced)+",\"button\":"+String(db.button)+",\"items\":[";
  bool first=true;
  for(int k=0;k<COUNT;k++){
    auto &r=db.list[k]; if(!r.box)continue;
    if(!first)s+=',';first=false;
    s+="{\"id\":"+String(k)+",\"name\":"+quote(r.name)+",\"box\":"+String(r.box)+",\"time\":"+quote(hm(r.minute).c_str())+",\"day\":"+String(r.handledDay)+",\"start\":"+String(db.plan[k].start)+",\"end\":"+String(db.plan[k].end)+",\"group\":"+String(db.plan[k].group)+"}";
  }
  s+="],\"motors\":[";
  for(int k=0;k<4;k++){
    auto &m=db.motor[k]; if(k)s+=',';
    s+="["+String(m.pin)+","+String(m.shut)+","+String(m.opened)+","+String(db.automatic[k])+"]";
  }
  s+="],\"history\":[";first=true;
  for(auto &e:db.history)if(e.box){
    if(!first)s+=',';first=false;
    s+="{\"name\":"+quote(e.name)+",\"box\":"+String(e.box)+",\"when\":"+String(e.scheduled)+",\"at\":"+String(e.at)+",\"yes\":"+String(e.confirmed)+"}";
  }
  web.sendHeader("Cache-Control","no-store");
  web.send(200,"application/json",s+"]}");
}
int number(const char* key){
  String v=web.arg(key);
  if(!v.length() || v.length()>10)return -1;
  for(char c:v)if(c<'0'||c>'9')return -1;
  return v.toInt();
}
void fail(const char *s){web.send(409,"text/plain; charset=utf-8",s);}
void command(){
  if(!storageOK)return fail("Lỗi bộ nhớ. Kiểm tra tủ.");
  if(web.arg("token")!=token || number("rev")!=int(db.revision))return fail("Dữ liệu đã thay đổi. Vui lòng tải lại.");
  String op=web.arg("op");
  int id=number("id"),box=number("box");
  if(op=="sync"){
    int epoch=number("epoch");
    if(epoch<1704067200 || epoch>=2147483647)return fail("Giờ không hợp lệ.");
    timeval tv{epoch,0};
    if(settimeofday(&tv,nullptr))return fail("Không thể đặt giờ.");
    clockOK=true; synced=false; previousMinute=minutesNow(); return state();
  }
  if(op=="open" || op=="ack" || op=="skip" || op=="confirm" || op=="cancel"){
    if(!act(op,id,number("occ")))return fail("Không thực hiện được. Kiểm tra giờ, cửa và tải lại.");
    return state();
  }
  if(op=="close" && db.manual){
    if(!moveDoor(db.motor[db.manual-1],false)){recovery=true;return fail("Kiểm tra cửa và thử đóng lại.");}
    db.manual=0;recovery=false;
  }else if(db.busy())return fail("Đóng ngăn đang hoạt động trước.");
  else if(op=="remove" && id>=0 && id<COUNT && db.list[id].box){
    db.eraseGroup(id);
  }else if(op=="edit"){
    String name=web.arg("name");name.trim();
    for(char c:name)if((uint8_t)c<32)return fail("Tên thuốc không hợp lệ.");
    if(web.arg("id")=="new")id=-1;
    else if(id<0)return fail("Lịch không tồn tại.");
    String times=web.arg("times");
    if(!times.length() || times.length()>71 || times.length()%6!=5)return fail("Tải lại trang để chọn giờ.");
    int at[COUNT],count=0;
    for(int k=0;k<int(times.length());k+=6){
      if(k && times[k-1]!=',')return fail("Giờ không hợp lệ.");
      at[count++]=parseTime(times.substring(k,k+5).c_str());
    }
    const char *err=db.editGroup(id,box,name.c_str(),at,count,number("start"),number("days"));
    if(err)return fail(err);
  }else if(op=="motor" && box>=1 && box<=4){
    int a=number("shut"),b=number("opened"),autoMode=number("auto");
    if(!validMotor(a,b) || autoMode<0 || autoMode>1)return fail("Xung 600–2400 µs, chênh lệch 20–1000 µs.");
    auto &m=db.motor[box-1];m.shut=a;m.opened=b;db.automatic[box-1]=autoMode;
  }else if(op=="manual" && box>=1 && box<=4){
    if(db.due(minutesNow())>=0)return fail("Hãy xử lý lịch đang nhắc trước.");
    db.manual=box;
    if(!save())return fail("Lỗi lưu trạng thái.");
    recovery=!moveDoor(db.motor[box-1],true);
    if(recovery)return fail("Lỗi PWM. Kiểm tra cửa.");
    return state();
  }else return fail("Yêu cầu không hợp lệ.");
  if(!save())return fail("Lỗi bộ nhớ.");
  state();
}
void handleButton(){
  if(!db.button || !storageOK || recovery || !clockOK)return;
  static bool raw=false,pressed=false;
  static uint32_t changed=0;
  bool reading=digitalRead(db.button)==LOW;
  if(raw!=reading){raw=reading;changed=millis();}
  if(millis()-changed<60 || raw==pressed)return;
  pressed=raw;
  if(!pressed || db.manual)return;
  auto n=minutesNow();int i=db.due(n);
  if(i>=0)act(db.active>=0?"confirm":"open",i,db.active>=0?db.occurrence:db.latest(i,n));
}
void setup(){
  Serial.begin(115200);
  for(int pin:LED_PINS){pinMode(pin,OUTPUT);digitalWrite(pin,HIGH);}
  SPI.begin(PIN_SCK,PIN_SDO,PIN_SDI,PIN_CS);
#if TFT_DRIVER == 9341
  tft.begin(SPI_HZ);
#else
  tft.init(240,320);tft.setSPISpeed(SPI_HZ);
#endif
  tft.setRotation(0);tft.setTextWrap(false);tft.fillScreen(bg);
  storageOK=prefs.begin("mini180",false);
  if(storageOK && prefs.getBytesLength("cabinet")){
    size_t len=prefs.getBytesLength("cabinet");
    storageOK=len<=sizeof db && prefs.getBytes("cabinet",&db,len)==len && db.restore(len);
    if(!storageOK)db=Cabinet{};
  }
  db.button=CONFIRM_BUTTON==21?21:0;
  if(db.button)pinMode(db.button,INPUT_PULLUP);
  recovery=db.busy();
  pass=prefs.getString("wifi","");
  if(pass.length()!=10){pass=msgToken().substring(0,10);prefs.putString("wifi",pass);}
  webPass=prefs.getString("webpass","");
  if(webPass.length()!=8){
    webPass=msgToken().substring(0,8);
    prefs.putString("webpass",webPass);
  }
  token=msgToken();
  WiFi.persistent(false);
  WiFi.setHostname("MediTime");
  WiFi.mode(strlen(HOME_SSID)?WIFI_AP_STA:WIFI_AP);
  apOK=WiFi.softAP("MediTime",pass.c_str());
  if(strlen(HOME_SSID)){WiFi.begin(HOME_SSID,HOME_PASSWORD);configTime(0,0,"pool.ntp.org","time.google.com");}
  WiFi.setAutoReconnect(true);
  const char *keys[]={"Cookie"};
  web.collectHeaders(keys,1);
  web.on("/",HTTP_GET,[](){
    if(bootTicket.length() && millis()<180000 && web.arg("once")==bootTicket){
      bootTicket="";
      browserKey=msgToken();
      web.sendHeader("Set-Cookie","MediTime="+browserKey+"; HttpOnly; SameSite=Strict; Path=/; Max-Age=3600");
      web.sendHeader("Cache-Control","no-store");
      web.sendHeader("Location","/");
      web.send(303);
      return;
    }
    if(!allowWeb())return;
    web.sendHeader("Content-Encoding","gzip");web.sendHeader("Cache-Control","no-store");
    web.send_P(200,"text/html; charset=utf-8",(const char*)PAGE,sizeof PAGE);
  });
  web.on("/api",HTTP_GET,[](){if(!allowWeb())return;state();});
  web.on("/api",HTTP_POST,[](){if(!allowWeb())return;command();});
  web.begin(); displayState();
}
void loop(){
  if(Serial.available()){
    int ch=Serial.read();
    if(ch=='?' && WiFi.status()==WL_CONNECTED){
      Serial.println("LAN "+WiFi.localIP().toString());
      if(millis()<180000){
        bootTicket=msgToken();
        Serial.println("ONCE "+bootTicket);
      }
    }
  }
  if(millis()>=180000)bootTicket="";
  web.handleClient();
  if(!clockOK && time(nullptr)>1704067200){clockOK=true;synced=true;previousMinute=minutesNow();}
  uint32_t n=minutesNow();
  if(n!=previousMinute){
    if(storageOK && db.shouldOpen(n,previousMinute)){
      int i=db.due(n); act("open",i,n);
    }
    previousMinute=n;
  }
  handleButton(); displayState();delay(5);
}
