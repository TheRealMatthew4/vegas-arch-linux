import datetime as D, json, os, struct, tempfile, sims as s
d=D.date
assert s.period(d(2027,1,5),10)==d(2026,12,10) and s.period(d(2027,3,1),28)==d(2027,2,28) and s.period(d(2026,12,31),1)==d(2026,12,1) and s.period(d(2026,5,10),10)==d(2026,5,10)
p=tempfile.mktemp(); c={"x":[1000,500],"y":[0,0]}; cnt=lambda i:list(c[i])
u=s.Usage(p,lambda:"A",cnt); t=d(2026,12,31)
u.tick("x",today=t); assert u.used(today=t)==0                      # history before the start is not counted
c["x"]=[3000,700]; u.tick("x",today=t); assert u.used(today=t)==2200
u.tick("x",today=t); assert u.used(today=t)==2200
c["y"]=[50,50]; u.tick("y",today=t); assert u.used(today=t)==2300
u.save(1000); u=s.Usage(p,lambda:"A",cnt); c["x"]=[3100,700]; u.tick("x",today=t); assert u.used(today=t)==2400   # service restarted
u.save(2000); u=s.Usage(p,lambda:"B",cnt); c["x"]=[5000,5000]; u.tick("x",today=t); assert u.used(today=t)==12400  # phone restarted
c["x"]=[10,10]; u.tick("x",today=d(2027,1,1)); assert u.used(today=d(2027,1,1))==20 and u.used(day=15,today=d(2027,1,1))==12420
assert u.recent(today=d(2027,1,1))[0]==["2027-01-01",10,10] and len(u.recent(today=d(2027,1,1)))==2
open(p,"w").write("broken{"); assert s.Usage(p,lambda:"A",cnt).used()==0
# APN
ok=s.check_apn({"apn":"example","user":"u","password":"pw","auth":3}); assert ok["name"]=="example"
assert s.check_apn({"apn":"a.b","user":"u","auth":1},ok)["password"]=="pw" and s.check_apn({"apn":"a.b","password":""},ok)["password"]==""
for bad in ({"apn":""},{"apn":"a b"},{"apn":"x\n"+"y"},{"apn":"-a"},{"apn":"a","auth":9},{"apn":"a","user":"x\ny"},{"apn":"a"*64},{"apn":"a","password":"é"}):
    try: s.check_apn(bad); raise SystemExit("accepted %r"%bad)
    except ValueError: pass
blob=b"\0\x11\0\0"+b"fast.metropcs.com".ljust(100,b"\0")+b"Z"*568
body=s.field(0x8106,b"\0")+s.field(0x101,b"fast.metropcs.com\0")+s.field(0x8107,b"\0")+s.field(0x103,b"\2")+s.field(0x10d,blob)+s.field(0x105,b"\0")
fr=s.MAGIC+struct.pack("<IHHHH",0,1,0x201,7,len(body))+body
same=s.frame_with(fr,{"apn":"fast.metropcs.com","auth":0,"user":"","password":""}); assert same==fr
new=dict((t&0x7fff,v) for t,v in s.fields(s.frame_with(fr,ok))); assert new[0x101]==b"example\0" and new[0x106]==b"u\0" and new[0x107]==b"pw\0" and new[0x105]==b"\3" and new[0x103]==b"\2"
assert new[0x10d][1]==7 and new[0x10d][4:12]==b"example\0" and new[0x10d][104:]==blob[104:] and len(new[0x10d])==672
src=tempfile.mktemp(); open(src,"w").write("INTERNAL_OPEN_REQ 00\nDATA_ACT_CALL_REQ %s\n"%fr.hex()); dst=tempfile.mktemp()
for _ in range(2): s.write_frames(src,dst,ok,2)
assert oct(os.stat(dst).st_mode&0o777)=="0o600" and len(open(dst).readlines())==3
assert s.close_frame(2).hex()=="84195424"+"00000000"+"0100"+"0302"+"7100"+"1000"+"0101010001000000"+"0201010002000000"
print("all good")
