import importlib.machinery, importlib.util, os, tempfile, sys
sys.dont_write_bytecode=True
d=tempfile.mkdtemp(); os.environ.update(VEGAS_BATTERY_DIR=d,VEGAS_BATTERY_DRY="1",VEGAS_BATTERY_FAST="1")
l=importlib.machinery.SourceFileLoader("g","./vegas-battery-guard"); g=importlib.util.module_from_spec(importlib.util.spec_from_loader("g",l)); l.exec_module(g)
said=[]; g.tell=lambda t,x,b=0: said.append(t); call=[False]; g.in_call=lambda: call[0]
def put(level=50,volt=3800000,status="Discharging"):
    for n,v in (("capacity",level),("voltage_now",volt),("status",status)):
        open(d+"/"+n,"w").write(str(v))
G=g.Guard()
def step(n=1,**k): put(**k); said.clear(); return [G.step() for _ in range(n)][-1], list(said)
assert step(level=50)==(False,[]) and step(level=15)==(False,["Battery low"]) and step(level=14)==(False,[])
assert step(level=5)==(False,["Battery low"]) and step(level=4)==(False,[])
assert step(level=3)==(True,["Switching off"])
call[0]=True; assert step(level=3)==(False,[]) and step(level=1)[0]; call[0]=False
assert step(level=2,status="Charging")==(False,[]) and step(level=14)==(False,["Battery low"])
assert step(level=3,status="Full")==(False,[])
G=g.Guard(); assert step(level=4)==(False,["Battery low"])                    # starts low: one warning, not two
G=g.Guard(); assert step(2,level=40,volt=3200000)[0] is False and step(level=40)[0] is False and step(3,level=40,volt=3200000)[0]
G=g.Guard(); assert step(5,level="",volt="")==(False,[]) and step(5,level=40,volt=0)==(False,[])   # unreadable: nothing
os.unlink(d+"/status"); assert G.step() is False
put(level=3); said.clear(); n=[0]; old=g.pause                                # charger during the countdown
def p(s):
    n[0]+=1
    if n[0]==5: put(level=3,status="Charging")
g.pause=p; assert G.step() is False and said==["Switching off","Charging"] and n[0]==5
print("guard ok")
