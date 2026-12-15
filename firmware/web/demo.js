let demoData
function simulate(d){
 const now=local(),base=today(now)*1440
 if(!demoData){
 const times=[now-120,now+65,now+205,now+375]
 const items=['Vitamin C','Omega 3','Vitamin D3','Canxi'].map((name,id)=>({name,id,box:id+1,time:hm(times[id]),day:id?0:today(times[0])}))
 demoData={items,rev:1,token:'demo',ok:1,active:-1,manual:0,history:[{name:items[0].name,box:1,when:times[0],at:times[0]+2,yes:1}],motors:[26,25,33,32].map(i=>[i,1000,1900,0]),button:0}
 }
 let z=demoData
 z.now=now
 if(d){
 const id=+d.id,box=+d.box,op=d.op,r=z.items.find(a=>a.id===id)
 if(d.rev!==z.rev)throw Error('Dữ liệu đã thay đổi.')
 if(op==='edit'){
 const keep=z.items.filter(x=>!r||groupOf(x)!==groupOf(r)),slots=Array.from({length:12},(_,i)=>i).filter(i=>!keep.some(x=>x.id===i))
 const times=d.times.split(','),start=+d.start,end=d.days?start+(+d.days)-1:0
 if(times.length>slots.length)throw Error('Tối đa 12 khung giờ.')
 const add=times.map((time,i)=>{
 if(keep.some(x=>x.box===box&&x.time===time&&(!end||!x.start||x.start<=end)&&(!x.end||x.end>=start)))throw Error('Ngăn đã có lịch trùng giờ.')
 const prev=z.items.find(x=>r&&groupOf(x)===groupOf(r)&&x.time===time&&x.box===box)
 return {id:slots[i],group:slots[0],name:d.name,box,time,start,end,day:prev?.day||0}
 })
 z.items=keep.concat(add)
 }else if(op==='remove')z.items=z.items.filter(a=>groupOf(a)!==groupOf(r))
 else if(op==='motor')z.motors[box-1]=[z.motors[box-1][0],+d.shut,+d.opened,d.auto]
 else if(op==='open')z.active=id
 else if(op==='manual')z.manual=box
 else if(op==='close')z.manual=0
 else if(r){
  z.history.unshift({box:r.box,name:r.name,when:d.occ,at:now,yes:+['ack','confirm'].includes(op)})
  z.history=z.history.slice(0,16);r.day=today(d.occ);z.active=-1
 }
 z.rev++
 }
 if(z.active<0){
 let candidates=z.items.map(r=>{let t=base+mins(r.time);return [r,t>now?t-1440:t]}).filter(([r,t])=>applies(r,today(t))&&now-t<30&&today(t)>r.day).sort((a,b)=>a[1]-b[1])
 z.due=candidates[0]?.[0].id??-1;z.occ=candidates[0]?.[1]||0
 }
 return JSON.parse(JSON.stringify(z))
}
