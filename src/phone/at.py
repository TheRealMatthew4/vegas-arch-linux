import os,sys,time,select,termios,tty
import modemat
# ttyC0 may belong to ModemManager; then the same commands go through a message channel
fd=modemat.open_at(3) if sys.argv[1]=="/dev/ttyC0" else os.open(sys.argv[1],os.O_RDWR|os.O_NOCTTY)
try: tty.setraw(fd)
except Exception: pass
for c in sys.argv[2:]:
    os.write(fd,(c+"\r").encode()); buf=b""; end=time.time()+8
    while time.time()<end:
        if select.select([fd],[],[],0.3)[0]:
            buf+=os.read(fd,4096)
            if b"OK\r" in buf or b"ERROR" in buf: break
    print(c,"->",buf.decode(errors="replace").strip().replace("\r","").replace("\n"," | "))
