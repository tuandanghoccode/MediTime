
'use strict'
const $=s=>document.querySelector(s), main=$('#main'), modal=$('#modal'), art=$('#art').innerHTML
const pad=n=>String(n).padStart(2,'0'), esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';')
const hm=t=>pad(Math.floor(t/60)%24)+':'+pad(t%60), mins=t=>Number(t.slice(0,2))*60+Number(t.slice(3))
const today=n=>Math.floor(n/1440), local=()=>Math.floor(Date.now()/60000)+420
const date=n=>new Date(n*60000).toLocaleDateString('vi-VN',{weekday:'long',day:'2-digit',month:'2-digit',year:'numeric',timeZone:'UTC'}).replace(/^./,s=>s.toUpperCase())
const icons={home:'M3 3h7v7H3z M14 3h7v7h-7z M3 14h7v7H3z M14 14h7v7h-7z',clock:'M12 3a9 9 0 1 0 .001 0 M12 7v5l3 2',history:'M3 10a9 9 0 1 1 1.7 7 M3 4v6h6 M12 7v5l3 2',calendar:'M5 5h14q2 0 2 2v12q0 2-2 2H5q-2 0-2-2V7q0-2 2-2 M7 3v4m10-4v4M3 10h18M7 14h1m4 0h1m4 0h1M7 17h1m4 0h1',settings:'M4 7h6m4 0h6M4 17h10m4 0h2M10 7a2 2 0 1 0 .01-.01M14 17a2 2 0 1 0 .01-.01',plus:'M12 4v16M4 12h16',edit:'M4 16 16 4q2-2 4 0t0 4L8 20l-5 1z M14 6l4 4',more:'M5 12h.1M12 12h.1M19 12h.1',x:'M6 6l12 12M6 18 18 6',wifi:'M2 8q10-9 20 0M5 12q7-7 14 0M8 16q4-4 8 0M12 20h.1',bell:'M4 17h16l-2-3V9a6 6 0 0 0-12 0v5zM10 20q2 2 4 0M12 3V2',box:'M4 5h16l2 10v5H2v-5zM2 15h6l2 2h4l2-2h6',check:'M4 13l5 5L20 6',flask:'M9 3h6M10 3v7L4 19q-1 2 2 2h12q3 0 2-2l-6-9V3M8 14h8'}
function ic(k){return `<svg class="i" aria-hidden="true" viewBox="0 0 24 24"><path d="${icons[k]}" style="${k==='more'?'stroke-width:3.5':''}"/></svg>`}
function symbol(b){
 const [c,t]=[['#008b79','#dcf6ee'],['#4777d9','#e6efff'],['#9660cf','#f2eaff'],['#d78018','#fff1d9']][b-1]
 const drawing=[
 '<g transform="rotate(-43 18 18)"><rect x="3" y="11" width="30" height="14" rx="7" fill="white"/><path d="M18 11H10a7 7 0 0 0 0 14h8Z" fill="currentColor"/><path d="M18 11v14"/></g>',
 '<rect x="9" y="10" width="18" height="21" rx="5" fill="white"/><rect x="10" y="5" width="16" height="6" rx="2" fill="currentColor"/><path d="M18 16v9m-4.5-4.5h9"/>',
 '<circle cx="13" cy="20" r="9" fill="white"/><path d="M7 26l12-12"/><circle cx="24" cy="12" r="7" fill="currentColor"/><path stroke="white" d="M20 8l8 8"/>',
 '<g transform="rotate(23 18 18)"><rect x="8" y="4" width="20" height="28" rx="4" fill="white"/>'+[10,18,26].map(y=>[14,22].map(x=>`<circle cx="${x}" cy="${y}" r="2.1" fill="currentColor"/>`).join('')).join('')+'</g>'
 ][b-1]
 return `<span class="symbol" style="--t:${t};--c:${c}"><svg viewBox="0 0 36 36" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">${drawing}</svg></span>`
}
let s,tab=0,busy=false,offline=false,signature='',toastTimer,started=false
const tabs=['Tổng quan','Lịch uống','Nhật ký','Cài đặt'],btn=(text,action,style='primary',icon='')=>`<button class="${style}" data-do="${action}">${icon?ic(icon):''}${text}</button>`
const tag=(text,color='')=>`<span class="tag ${color}">${text}</span>`
const item=id=>s.items.find(x=>x.id===Number(id))
const active=()=>s.manual || s.active>=0
const priority=()=>s.items.slice().sort((a,b)=>mins(a.time)-mins(b.time)||a.box-b.box)
const dayKey=d=>new Date(d*86400000).toISOString().slice(0,10)
const dayText=d=>dayKey(d).split('-').reverse().join('/')
const groupOf=r=>r.group??r.id
const siblings=r=>priority().filter(x=>groupOf(x)===groupOf(r))
const applies=(r,d)=>d>=(r.start||0)&&(!r.end||d<=r.end)
const todays=()=>priority().filter(r=>applies(r,today(s.now)))
function info(r){
 const t=today(s.now)*1440+mins(r.time)
 const e=s.history.find(h=>h.when===t&&h.name===r.name&&h.box===r.box)
 const done=r.day===today(s.now)&&s.now>0
 const current=r.id===s.due && (s.occ===t || s.active===r.id)
 let state=!s.now?'Chờ đặt giờ':done?(e&&!e.yes?'Đã bỏ qua':e?'Đã xác nhận':'Đã xử lý'):current?'Đến giờ':s.now<t?'Sắp tới':s.now-t<30?'Đang chờ':'Quá giờ'
 if(s.now&&!current&&!applies(r,today(s.now)))state=r.start>today(s.now)?'Chưa bắt đầu':'Đã kết thúc'
 let d=Math.max(r.start||0,(r.day||0)+1,today(s.now)+(s.now>=t?1:0))
 const next=applies(r,d)?d*1440+mins(r.time):Infinity
 return {t,done,current,state,yes:done&&e?.yes,next,color:done?(e?.yes?'':'muted'):current?'warm':s.now<t?'blue':'muted'}
}
function hero(){
 let r=item(s.due),heading='Đến giờ uống thuốc',title='',sub='',actions='',time=''
 if(!s.now){heading='Đồng hồ tủ';title='Cần đồng bộ giờ';actions=btn('Đặt giờ theo điện thoại','sync')}
 else if(s.manual){heading='Đã gửi lệnh mở';title='Ngăn '+pad(s.manual);sub='Kiểm tra cửa trước khi đóng';actions=btn('Đóng ngăn','close')}
 else if(r){
   time=r.time; title=r.name;sub=tag('Ngăn '+pad(r.box))+(s.active>=0?'Đã gửi lệnh mở':'Đang nhắc')
   if(s.active>=0)actions=btn('Đã uống · Đóng ngăn','confirm')+btn('Đóng và bỏ qua','cancel','secondary')
   else actions=btn('Mở ngăn','open')+btn('Đã uống','ack','secondary')+btn('Bỏ qua','skip','secondary')
 }else if(s.items.some(x=>Number.isFinite(info(x).next))){
   r=priority().sort((a,b)=>info(a).next-info(b).next)[0]
   heading='Lần uống tiếp theo';title=r.name;time=r.time
   const delta=info(r).next-s.now
   sub=tag('Ngăn '+pad(r.box))+'<span>Còn '+(delta>=60?Math.floor(delta/60)+' giờ ':'')+(delta%60?delta%60+' phút':'')+'</span>'
   if(delta>=1440)sub=tag('Ngăn '+pad(r.box))+'<span>'+dayText(today(info(r).next))+'</span>'
 }else if(s.items.length){heading='Nhắc uống thuốc';title='Không còn giờ sắp tới';sub='Xem hoặc gia hạn trong Lịch uống.'}
 else{heading='Nhắc uống thuốc';title='Chưa có lịch';sub='Thêm giờ uống và chọn ngăn chứa thuốc.'}
 return `<div class="hero">${art}<div class="inline over">${ic('bell')}${heading}</div><div class="big">${time}</div><h2>${esc(title)}</h2><div class="inline small">${sub}</div><div class="actions">${actions}</div></div>`
}
function progress(){
 let all=todays().length,yes=todays().filter(x=>info(x).yes).length,miss=todays().filter(x=>['Quá giờ','Đã bỏ qua','Đã xử lý'].includes(info(x).state)).length
 let cols=['#049c87','#d9e5ed','#ffae63'],nums=[yes,all-yes-miss,miss]
 return `<div class="card progress"><h2>Tiến độ hôm nay</h2><div class="meter"><div class="donut"><svg viewBox="0 0 112 112"><circle r="48" cx="56" cy="56" fill="none" stroke="#e3edf2" stroke-width="11"/>${all?nums.map((n,i)=>n?`<circle r="48" cx="56" cy="56" fill="none" stroke="${cols[i]}" stroke-width="11" pathLength="100" stroke-dasharray="${n/all*100} 100" stroke-dashoffset="${-nums.slice(0,i).reduce((a,b)=>a+b,0)*100/all}"/>`:'').join(''):''}</svg><b>${yes}/${all}</b><small>lần uống</small></div><div class="legend">${['Đã xác nhận','Còn lại','Bỏ / quá giờ'].map((x,i)=>`<p><i style="background:${cols[i]}"></i>${x}<b>${nums[i]}</b></p>`).join('')}</div></div></div>`
}
function boxes(){return '<div class="boxes">'+s.motors.map((m,j)=>{
 const b=j+1,rr=priority().filter(r=>r.box===b&&(!r.end||r.end>=today(s.now)||s.due===r.id)),r=rr.find(x=>x.id===s.due)||rr.slice().sort((a,b)=>info(a).next-info(b).next)[0]
 const opening=s.manual===b||item(s.active)?.box===b
 return `<button class="box" data-do="box:${b}"><span class="spread"><strong>Ngăn ${pad(b)}</strong>${ic('more')}</span><span class="med">${symbol(b)}<span class="grow"><b>${r?esc(r.name):'Chưa có thuốc'}</b><small>${opening?'Đã gửi lệnh mở':r?rr.length+' khung giờ':'Thêm lịch uống'}</small></span></span><span class="boxfoot">${ic(r?'clock':'plus')}${r?rr.slice(0,3).map(a=>a.time).join(' · ')+(rr.length>3?' …':''):'Cài đặt ngăn'}</span></button>`
}).join('')+'</div>'}
function row(r){
 let f=info(r)
 return `<div class="row"><time>${r.time}</time>${symbol(r.box)}<div class="grow"><b>${esc(r.name)}</b><small>Ngăn ${pad(r.box)}${tab===1?'<br>'+(r.end?dayText(r.start)+' – '+dayText(r.end):r.start?'Từ '+dayText(r.start):'Hằng ngày'):''}</small></div>${tag(f.state,f.color)}<button class="icon" aria-label="Sửa lịch ${r.time}" data-do="edit:${r.id}">${ic('edit')}</button></div>`
}
function list(){return `<div class="card list">${(tab===0?todays():priority()).map(row).join('')||'<div class="empty">Chưa có lịch uống trong ngày.</div>'}</div>`}
function historyView(){return `<div class="card list history">${s.history.map(e=>`<div class="row"><time>${hm(e.at)}<br><small>${date(e.at).split(', ').pop()}</small></time>${symbol(e.box)}<div class="grow"><b>${esc(e.name)}</b><small>Ngăn ${pad(e.box)} · Hẹn ${hm(e.when)}</small></div>${tag(e.yes?'Đã xác nhận':'Đã bỏ qua',e.yes?'':'muted')}</div>`).join('')||'<div class="empty">Chưa có lần xác nhận nào.</div>'}</div>`}
function settings(){return `<div class="settings"><div class="card"><h2>Đồng hồ tủ</h2><div class="clock">${s.now?hm(s.now):'--:--'}</div><small>Việt Nam · UTC+7</small><p>Đồng bộ từ điện thoại sau khi mất nguồn nếu chưa cài Wi-Fi lấy giờ tự động.</p><div class="actions">${btn('Đồng bộ giờ','sync','secondary','clock')}</div><h3>Thiết bị</h3><p>MediTime MT-04<br>Đúng giờ, trọn sức khỏe.<br>ESP32 · TFT ILI9341<br>LED 1–4 · GPIO 13, 12, 14, 22<br>Nút xác nhận · ${s.button?'GPIO '+s.button:'Chưa bật'}</p>${DEMO?'<p>Dữ liệu mô phỏng, không điều khiển thiết bị.</p>':''}</div><div class="card"><h2>Điều khiển cửa</h2><p>Chạm từng ngăn để cài xung servo. Chỉ bật tự mở sau khi đã kiểm tra hành trình.</p>${s.motors.map((m,i)=>`<div class="row"><div class="grow"><b>Ngăn ${pad(i+1)}</b><small>GPIO ${m[0]} · ${m[1]} / ${m[2]} µs</small></div>${tag(m[3]?'Tự mở':'Thủ công',m[3]?'':'muted')}<button class="icon" data-do="motor:${i+1}" aria-label="Cài servo ${i+1}">${ic('settings')}</button></div>`).join('')}</div></div>`}
function render(force=false){
 let key=JSON.stringify([s,tab,offline])
 if(!force && key===signature)return
 signature=key
 $('nav').innerHTML=tabs.map((t,i)=>`<button class="${i===tab?'on':''}" data-tab="${i}">${ic(['home','calendar','history','settings'][i])}${t}</button>`).join('')
 $('#status').className=offline?'bad':''
 $('#status').innerHTML=ic(DEMO?'flask':'wifi')+(offline?'Mất kết nối':DEMO?'Bản mô phỏng':'Đã kết nối')
 if(!s){main.innerHTML='<div class="notice">Chưa đọc được tủ. Hãy kết nối Wi-Fi MediTime, sau đó mở lại trang.</div>';return}
 const warning=offline?'Mất kết nối với tủ. Đang hiển thị dữ liệu cũ.':!s.ok?'Lỗi bộ nhớ. Không thể ghi lịch.':s.fault?'Phiên mở cửa bị gián đoạn. Kiểm tra thực tế trước khi gửi lệnh đóng.':''
 main.innerHTML=`<div class="spread head"><div><h1>${tabs[tab]}</h1><p>${[s.now?date(s.now):'Chưa có giờ',s.items.length+' / 12 khung giờ','16 lần xử lý gần nhất','Thời gian và phần cứng'][tab]}</p></div>${tab<2?btn('Thêm lịch','add','primary','plus'):''}</div>${warning?'<div class="notice">'+warning+'</div>':''}`
 + (tab && (active()||s.due>=0)?'<button class="notice" data-tab="0">'+ic('bell')+(active()?'Kiểm tra ngăn đang mở':'Đến giờ uống thuốc')+' · Về tổng quan</button>':'')
 + (tab===0?`<section class="overview">${hero()}${progress()}</section><div class="spread section"><h2>Ngăn thuốc</h2><button class="link" data-tab="3">${ic('settings')}Cài đặt cửa</button></div>${boxes()}<div class="spread section"><h2>Lịch uống hôm nay</h2><button class="link" data-tab="1">Quản lý lịch</button></div>${list()}`:tab===1?list():tab===2?historyView():settings())
}


let editRev,editToken,pending
function show(title,content){
 $('#body').innerHTML=`<div class="spread"><h2>${title}</h2><button class="icon" aria-label="Đóng" data-do="dismiss">${ic('x')}</button></div>${content}`
 $('#err').textContent='';editRev=s.rev;editToken=s.token
 if(!modal.open)modal.showModal()
}
function notice(msg){
 clearTimeout(toastTimer);$('#toast').textContent=msg;$('#toast').hidden=false
 toastTimer=setTimeout(()=>$('#toast').hidden=true,3400)
}
function error(msg){if(modal.open)$('#err').textContent=msg;else notice(msg)}
function timeInput(t){
 return `<div class="slot"><input aria-label="Giờ uống" type="time" name="time" required value="${t}"><button type="button" class="icon" aria-label="Bỏ giờ này" data-do="dropTime">${ic('x')}</button></div>`
}
function editor(r,b){
 const group=r?siblings(r):[], start=r?.start||today(s.now||local())
 show(r?'Sửa lịch uống':'Thêm lịch uống',`<form id="edit">
 <input type="hidden" name="id" value="${r?.id??'new'}">
 <label for="name">Tên thuốc</label><input id="name" name="name" required maxlength="48" placeholder="Nhập tên trên nhãn" value="${esc(r?.name||'')}">
 <div class="inline"><label>Ngăn thuốc<select name="box">${[1,2,3,4].map(i=>`<option value="${i}" ${(r?.box||b)===i?'selected':''}>Ngăn ${pad(i)}</option>`).join('')}</select></label>
 <label>Tần suất<select id="repeat" name="repeat"><option value="daily">Hằng ngày</option><option value="course" ${r?.end?'selected':''}>Theo số ngày</option></select></label></div>
 <div class="inline"><label>Ngày bắt đầu<input required type="date" name="first" value="${dayKey(start)}"></label>
 <label id="duration" ${r?.end?'':'hidden'}>Số ngày<input name="lengthDays" type="number" min="1" max="3650" required ${r?.end?'':'disabled'} value="${r?.end?r.end-start+1:5}"></label></div>
 <p class="small" id="until"></p>
 <div class="spread hours">Giờ uống<button type="button" class="link" data-do="addTime">${ic('plus')}Thêm giờ</button></div>
 <div id="times">${(r?group.map(x=>x.time):['08:00']).map(timeInput).join('')}</div>
 <p class="small">${group.length>1?'Sửa hoặc xóa áp dụng cho cả nhóm giờ. ':''}Mỗi giờ được xác nhận riêng.</p>
 <div class="actions">${r?'<button type="button" class="danger" data-do="delete:'+r.id+'">Xóa lịch</button>':'<button type="button" class="secondary" data-do="dismiss">Hủy</button>'}<button class="primary" type="submit">Lưu lịch</button></div></form>`)
 updateDates()
}
function updateDates(){
 const form=$('#edit')
 if(!form?.elements)return
 const e=form.elements,limited=e.repeat.value==='course'
 $('#duration').hidden=!limited;e.lengthDays.disabled=!limited
 const end=e.first.valueAsNumber/86400000+Number(e.lengthDays.value)-1
 $('#until').textContent=limited&&Number.isFinite(end)&&e.lengthDays.validity.valid?'Đến hết '+dayText(end):limited?'Chọn số ngày, tính cả ngày bắt đầu.':'Lặp lại mỗi ngày, không giới hạn.'
}
document.addEventListener('input',updateDates)
function motor(b){
 const m=s.motors[b-1]
 show('Cửa ngăn '+pad(b),`<form id="motor"><input type="hidden" name="box" value="${b}"><p>MG90S · GPIO ${m[0]} · Xung tính bằng µs</p><div class="inline">${['Đóng','Mở'].map((l,i)=>`<label>${l}<input type="number" min="600" max="2400" required name="${i?'opened':'shut'}" value="${m[i+1]}"></label>`).join('')}</div><p class="small">Đảo hai giá trị nếu tay quay ngược. Kiểm tra khi tháo tay đòn trước. Lưu cài đặt không làm cửa di chuyển.</p><label class="inline"><input name="auto" type="checkbox" ${m[3]?'checked':''}>Tự mở đúng phút nhắc</label><p class="small">Chỉ một ngăn mở mỗi lần. Các lịch chờ cần được mở thủ công.</p><div class="actions"><button type="button" class="secondary" data-do="dismiss">Hủy</button><button class="primary">Lưu cài đặt</button></div></form>`)
}
function viewBox(b){
 let m=s.motors[b-1],rr=priority().filter(x=>x.box===b)
 show('Ngăn '+pad(b),`<p>LED ${[13,12,14,22][b-1]} · Servo ${m[0]} · ${m[3]?'Tự mở':'Mở thủ công'}</p>${rr.map(row).join('')||'<p>Chưa có lịch uống.</p>'}<div class="actions">${btn('Thêm lịch','add:'+b,'secondary','plus')}${btn('Cài cửa','motor:'+b,'secondary','settings')}${s.manual===b?btn('Đóng ngăn','close'):!active()&&s.due<0?btn('Mở ngăn','manual:'+b):'<button class="link" data-tab="0">Xem nhắc giờ</button>'}</div>`)
}
const api=async(data)=>{
 if(DEMO)return simulate(data)
 let ctl=new AbortController(),id=setTimeout(()=>ctl.abort(),6000)
 try{
 let res=await fetch('/api',{method:data?'POST':'GET',body:data?new URLSearchParams(data):undefined,cache:'no-store',signal:ctl.signal})
 if(!res.ok)throw Error(await res.text()||'Không thể kết nối')
 return await res.json()
 }finally{clearTimeout(id)}
}
async function read(){
 if(busy)return;busy=true
 try{
 s=await api()
 if(!s.now&&started!==s.token&&s.ok){started=s.token;s=await api({op:'sync',epoch:Math.floor(Date.now()/1000),token:s.token,rev:s.rev})}
 offline=false
 }catch(e){offline=true}
 finally{busy=false;render()}
}
async function send(data){
 if(busy){error('Đang kết nối. Vui lòng thử lại.');return}
 if(offline){error('Mất kết nối.');return}
 busy=true
 try{
 s=await api({...data,token:modal.open?editToken:s.token,rev:modal.open?editRev:s.rev})
 modal.close();render(true)
 notice(({open:'Đã gửi lệnh mở',manual:'Đã gửi lệnh mở',close:'Đã gửi lệnh đóng',confirm:'Đã ghi xác nhận và gửi lệnh đóng',ack:'Đã xác nhận',skip:'Đã bỏ qua',cancel:'Đã đóng phiên',sync:'Đã đồng bộ giờ',remove:'Đã xóa lịch'})[data.op]||'Đã lưu')
 }catch(e){error(e.name==='AbortError'?'Hết thời gian chờ. Kiểm tra tủ trước khi thử lại.':e.message)}
 finally{busy=false;read()}
}
function ask(title,detail,data,yes,danger=false){
 pending=data
 show(title,`<p>${esc(detail)}</p><div class="actions">${btn('Quay lại','dismiss','secondary')}${btn(yes,'proceed',danger?'danger':'primary')}</div>`)
}
document.addEventListener('click',e=>{
 let a=e.target.closest('button')
 if(!a||!s)return
 if(a.dataset.tab!==undefined){modal.close();tab=+a.dataset.tab;render(true);window.scrollTo(0,0);return}
 if(!a.dataset.do)return
 let [op,n]=a.dataset.do.split(':'),id=Number(n),r=item(s.due)
 if(op==='addTime'){
   const list=$('#times')
   if(list.children.length>=12)return error('Tối đa 12 khung giờ.')
   list.insertAdjacentHTML('beforeend',timeInput(''))
   list.lastElementChild.querySelector('input').focus();return
 }
 if(op==='dropTime'){if($('#times').children.length>1)a.closest('.slot').remove();return}
 if(op==='dismiss')return modal.close()
 if(op==='proceed')return send(pending)
 if(op==='sync')return send({op,epoch:Math.floor(Date.now()/1000)})
 if(op==='box')return viewBox(id)
 if(['motor','edit','add','delete'].includes(op)&&active())return error('Về Tổng quan và đóng ngăn trước.')
 if(op==='motor')return motor(id)
 if(op==='add')return editor(null,id||1)
 if(op==='edit')return editor(item(id))
 if(op==='delete')return ask('Xóa toàn bộ lịch này?',item(id).name+' · '+siblings(item(id)).map(x=>x.time).join(' · '),{op:'remove',id},'Xóa lịch',true)
 if(op==='manual'||op==='open'){
   const b=op==='manual'?id:r.box
   return ask('Mở ngăn '+pad(b)+'?', 'Kiểm tra khoảng trống trước cửa và giữ tay bên ngoài hành trình servo.',{op,box:b,id:s.due,occ:s.occ},'Mở ngăn')
 }
 if(op==='close')return ask('Đóng ngăn?', 'Đảm bảo không có vật cản trong hành trình cửa.',{op},'Đóng ngăn')
 const title={skip:'Bỏ qua lần này?',cancel:'Đóng cửa và bỏ qua?',confirm:'Đã uống và đóng cửa?',ack:'Đã uống thuốc?'}[op]
 if(title&&r)return ask(title,r.name+' · '+r.time+' · Ngăn '+pad(r.box)+(s.active>=0?' — Kiểm tra khoảng trống khi đóng cửa.':''),{op,id:r.id,occ:s.occ},'Xác nhận')
})
document.addEventListener('submit',e=>{
 e.preventDefault()
 let f=e.target,d=Object.fromEntries(new FormData(f))
 const op=f.getAttribute('id')
 if(op==='edit'){
  const fields=new FormData(f),times=fields.getAll?fields.getAll('time'):[d.time]
  if(new Set(times).size!==times.length)return error('Các giờ uống phải khác nhau.')
  d.times=times.sort().join(',')
  d.start=d.first?Date.parse(d.first+'T00:00:00Z')/86400000:today(s.now)
  d.days=d.repeat==='course'?Number(d.lengthDays):0
  delete d.time;delete d.first;delete d.lengthDays;delete d.repeat
  d.name=d.name.trim().normalize('NFC')
  if(!d.name||new TextEncoder().encode(d.name).length>48)return error('Tên cần từ 1 đến 48 byte UTF-8.')
 }else{
  d.auto=d.auto?1:0
  if(Math.abs(d.opened-d.shut)<20||Math.abs(d.opened-d.shut)>1000)return error('Hai xung phải lệch 20–1000 µs.')
 }
 send({...d,op})
})
read();setInterval(read,3000)
