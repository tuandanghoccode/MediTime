from live import *
name=sys.argv[1]
views={'PinView':([121,15,60],.14,.42,55),'Cassette':([61,47,20],-.52,.73,230),'Chassis':([90,42,120],-.44,.27,500),'Service_R5_1':([88,6,120],.83,.58,515),'Mini180_R5_1':([90,42,120],.73,.29,490)}
target,yaw,pitch,distance=views[name]
print(str(call('open',path=str(root/'CAD'/(name+'.sc')),new_tab=True))[:200])
print(str(exe('view.apply',camera=dict(target=target,yaw=yaw,pitch=pitch,distance=distance,fov=.8)))[:200])
