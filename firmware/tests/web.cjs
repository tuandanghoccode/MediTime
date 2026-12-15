const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const html=fs.readFileSync('dist/index.html','utf8'), code=html.match(/<script>([\s\S]+)<\/script>/)[1]
const els={},events={}
const document={querySelector:k=>els[k]??={innerHTML:'',showModal(){this.open=true},close(){this.open=false}},addEventListener:(k,v)=>events[k]=v}
const env=vm.createContext({document,Date,console,TextEncoder,setInterval(){},setTimeout(){},clearTimeout(){},window:{scrollTo(){}},FormData:class{constructor(f){const fields=Object.entries(f.vals);fields.getAll=k=>[f.vals[k]].flat();return fields}}})
const run=s=>vm.runInContext(s,env),wait=()=>new Promise(r=>setImmediate(r))
const click=async d=>{events.click({target:{closest:()=>({dataset:d})}});await wait()}
const submit=async(id,vals)=>{events.submit({preventDefault(){},target:{id:vals.id?{value:vals.id}:id,getAttribute:k=>k==='id'?id:null,vals}});await wait()}
;(async()=>{
 run(code);await wait()
 assert.match(els['#main'].innerHTML,/Lần uống tiếp theo/)
 assert.equal(run('s.items.length'),4)
 for(let i=0;i<4;i++){await click({tab:String(i)});assert(els['#main'].innerHTML.includes(run('tabs[tab]')))}
 await click({tab:'0'});await click({do:'add'})
 assert(els['#modal'].open)
 await submit('edit',{id:'new',name:'paradol',time:'08:00',box:'1'});assert.equal(run('item(4).name'),'paradol');assert.equal(run('item(4).time'),'08:00');assert.equal(run('item(4).box'),1)
 await click({do:'edit:4'});await click({do:'delete:4'});await click({do:'proceed'});await click({do:'add'})
 await submit('edit',{id:'new',name:'Thuốc mẫu <b>',time:run('hm(s.now)'),box:'3'})
 assert.equal(run('s.due'),4);assert(!els['#main'].innerHTML.includes('Thuốc mẫu <b>'))
 await click({do:'open'});await click({do:'proceed'});assert.equal(run('s.active'),4)
 await click({do:'confirm'});await click({do:'proceed'});assert.equal(run('s.history[0].yes'),1);assert.equal(run('s.active'),-1)
 await click({do:'edit:4'});await submit('edit',{id:'4',name:'Đổi ngăn',box:'4',time:'20:12'})
 assert.equal(run('item(4).box'),4)
 await click({do:'edit:4'});await click({do:'delete:4'});await click({do:'proceed'});assert.equal(run('s.items.length'),4)
 await click({do:'box:2'});await click({do:'manual:2'});await click({do:'proceed'});assert.equal(run('s.manual'),2)
 await click({do:'close'});await click({do:'proceed'});assert.equal(run('s.manual'),0)
 await click({do:'motor:2'});await submit('motor',{box:'2',opened:'1100',shut:'1850',auto:'on'})
 assert.equal(run('s.motors[1][3]'),1)
 await click({do:'add'})
 const start=run('today(s.now)+1')
 await submit('edit',{id:'new',name:'Hai giờ',time:['20:00','08:00'],first:run('dayKey(today(s.now)+1)'),repeat:'course',lengthDays:'5',box:'1'})
 assert.equal(run('item(4).start'),start);assert.equal(run('item(5).end'),start+4)
 assert.equal(run('todays().length'),4);assert.equal(run('info(item(5)).state'),'Chưa bắt đầu')
 await click({do:'edit:5'});assert.match(els['#body'].innerHTML,/08:00/);assert.match(els['#body'].innerHTML,/20:00/)
 await click({do:'delete:5'});await click({do:'proceed'});assert.equal(run('s.items.length'),4)
 run('s.items=[];s.history=[];render(true)');assert.match(els['#main'].innerHTML,/Chưa có lịch/)
 console.log('Web logic OK: 4 tabs, add/edit/delete, Unicode, escape, open/confirm, history, manual, motor, empty')
})().catch(e=>{console.error(e);process.exit(1)})
