import subprocess,json,sys,os
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root)
cli=os.environ.get("SC","solidcraft-cli")
proc=subprocess.Popen([cli,'mcp','--allow-path',str(root)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
def ask(m,p,i=1):
 d=dict(jsonrpc='2.0',method=m,params=p)
 if i:d.update(id=i)
 print(json.dumps(d),file=proc.stdin,flush=True)
 if not i:return
 for l in proc.stdout:
  res=json.loads(l)
  if res.get('id')==i:return res.get('result',res)
ask('initialize',dict(protocolVersion='2024-11-05',capabilities={},clientInfo=dict(name='Mini180',version='2')))
ask('notifications/initialized',{},0)
def call(n,**kw):
 r=ask('tools/call',dict(name=n,arguments=kw))
 v=r.get('content',[{}])[0].get('text',str(r))
 if r.get('isError'):raise ValueError(v[:1300])
 try:return json.loads(v)
 except:return v
if __name__=='__main__':print(str(call('documents'))[:700])
def exe(cmd,**p):return call('execute',command=cmd,params=p)
def new(name):
 print(call('new_design',new_tab=True,name=name),flush=True)
def fit():exe('view.fit')
def guard():
 d=call('documents')
 assert d['documents'][d['active']]['name']=='R2 - MG90S and horn',d
