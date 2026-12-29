#!/usr/bin/python3
"""livegrab: stream raw pictures from the fingerprint sensor to /run/user/1000/fp-live/frame (root, own code; no FPC code).
Stops when the viewer stops touching /run/user/1000/fp-live/alive."""
import json, os, pwd, struct, subprocess, sys, time
LOCKED="/run/user/1000/vegas-locked"; D="/run/user/1000/fp-live"; here=os.path.dirname(os.path.abspath(__file__))
SEQ=[bytes.fromhex(x) for x in json.load(open(here+"/live-seq.json"))]
while os.path.exists(LOCKED):
    time.sleep(1)
p=subprocess.Popen([here+"/fpsrv"],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL)
def rd(n):
    b=b""
    while len(b)<n:
        k=p.stdout.read(n-len(b))
        if not k: raise SystemExit("sensor tool stopped")
        b+=k
    return b
def x(t): p.stdin.write(b"X"+struct.pack("<I",len(t))+t); p.stdin.flush(); return rd(len(t))
def setup():
    x(b"\xf8"); time.sleep(.001); x(b"\x1c\0"); x(b"\x1c\0")
    for s in SEQ: x(s)
def frame():
    x(b"\xc0")
    for _ in range(300):
        s=x(b"\x18\0")[1]
        if s==0xff: return None        # the sensor restarted
        if s&0x20: break
        time.sleep(.0002)
    else: return None
    x(b"\x1c\0"); r=x(b"\xc4"+bytes(6001)); e=x(b"\x1c\0")[1]
    if e==0xff: return None
    return b"".join(r[2+60*i:2+60*i+32] for i in range(100))
u=pwd.getpwnam("alarm"); os.path.isdir(D) or sys.exit("no viewer")
try: os.remove(D+"/new")
except OSError: pass
# the lock screen needs the sensor: wait with it closed
once=len(sys.argv)>1; setup(); n=bad=0; t0=time.time(); start=t0
while True:
    f=frame(); n+=1
    if f is None: bad+=1; setup(); continue
    fd=os.open(D+"/new",os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600); os.write(fd,f); os.fchown(fd,u.pw_uid,u.pw_gid); os.close(fd); os.rename(D+"/new",D+"/frame")
    if os.path.exists(LOCKED): break
    if once and time.time()-t0>5:
        print(n,"frames,",bad,"bad, %.1f per second"%(n/(time.time()-t0)),"values",min(f),max(f),round(sum(f)/3200,1)); break
    if not once and time.time()-start>4:
        try: stale=time.time()-os.stat(D+"/alive").st_mtime>3
        except OSError: stale=True
        if stale: break
p.stdin.close(); p.wait()
for f in ("frame",) if os.path.exists(LOCKED) else ("frame","alive"):
    try: os.remove(D+"/"+f)
    except OSError: pass
