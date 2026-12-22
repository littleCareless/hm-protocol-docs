"""Offline T3113C sender checks. Requires Python 3 and unicorn."""
import argparse
if not __debug__: raise RuntimeError("Assertions required")
parser=argparse.ArgumentParser()
for key in ("vhal","lib","output"):
 parser.add_argument("--"+key,required=True)
args=parser.parse_args()
from pathlib import Path
import hashlib,csv
v=Path(args.vhal).read_bytes()
d=Path(args.lib).read_bytes()
assert hashlib.sha256(v).hexdigest()=='73c53c29694d534efb6f3ccb38a7bab828eaa4231c92c761756cf213cff89ece'
assert hashlib.sha256(d).hexdigest()=='a68e2d74dac54ec3ea7fd0822d5f967a33d43635628629ac6aadf9f016cd872b'
import struct,unicorn as u
from unicorn.arm_const import *
m=u.Uc(u.UC_ARCH_ARM,u.UC_MODE_THUMB)
m.mem_map(0,0x200000)
for i in range(struct.unpack_from('<H',d,44)[0]):
 t,off,va,_,sz=struct.unpack_from('<5I',d,52+i*32)
 if t==1:m.mem_write(va,d[off:off+sz])
def bits(m,a,n,t):m.reg_write(UC_ARM_REG_PC,0x252b9)
m.hook_add(u.UC_HOOK_CODE,bits,begin=0x10c84,end=0x10c84)
def call(f,x):
 m.reg_write(UC_ARM_REG_LR,0x180001);m.reg_write(UC_ARM_REG_SP,0x170000);m.reg_write(UC_ARM_REG_R0,x)
 m.emu_start(f+0x1001,0xfd78 if f in (0x69b70,0x69b30) else 0x180000,count=200)
 pc=m.reg_read(UC_ARM_REG_PC)
 if pc==0x180000:return m.reg_read(UC_ARM_REG_R0)
 if pc==0xfd78:
  a=m.reg_read(UC_ARM_REG_R4)
  return bytes(m.mem_read(a,110)).split(b'\0')[0].decode()
 return hex(pc)
a=u.Uc(u.UC_ARCH_ARM,u.UC_MODE_THUMB)
a.mem_map(0,0x600000)
a.mem_write(0,v)
for model in range(1,7):
 a.reg_write(UC_ARM_REG_SP,0x590000)
 a.reg_write(UC_ARM_REG_LR,0x580001)
 a.reg_write(UC_ARM_REG_R0,model)
 a.reg_write(UC_ARM_REG_R1,1179)
 a.reg_write(UC_ARM_REG_R2,0x510000)
 a.mem_write(0x510000,b'\xff'*4)
 a.emu_start(0x448fa5,0x580000,count=80)
 result=int.from_bytes(a.mem_read(0x510000,4),'little')
 print(model,hex(a.reg_read(UC_ARM_REG_PC)),a.reg_read(UC_ARM_REG_R0),hex(result))
 assert result==1179 and a.reg_read(UC_ARM_REG_R0)==0 and a.reg_read(UC_ARM_REG_PC)==0x580000
rows=[]
for p in range(0x474570,0x474e24,12):
 x,y,z=struct.unpack_from('<III',v,p-4)
 if 0x21406800<=y<=0x21406850 or x in (0x100002,0x130002,0x130005):
  frame=call(0x69b30,x>>16); name=call(0x69b70,x); bits=call(0x7ea94,x)
  assert isinstance(bits,int) and 0<bits<=64 and frame.startswith('CAN_TXFRAME') and name.startswith('CAN_TX_SIGNAL')
  rows.append([hex(p-4),hex(y),hex(x),frame,name,bits])
assert len(rows)==39
with open(args.output,"x",newline="") as f:
 w=csv.writer(f,lineterminator='\n');w.writerow(['vhal_row_offset','property_id','signal_key','frame_name','signal_name','bits']);w.writerows(rows)
print(len(rows),'mapped rows')
# Stop at branch targets before any IPC or logging.
def block(start,stop,regs):
 for reg,val in regs:m.reg_write(reg,val)
 m.emu_start(start+0x1001,stop+0x1000,count=20)
 return m.reg_read(UC_ARM_REG_PC)-0x1000
for n in (0,1,4,256,494,495,512):
 m.mem_write(0x145000,struct.pack('<III',1179,n,0x150000))
 target=0x22ce2 if n==0 else 0x22d2c if n<=494 else 0x22c5c
 actual=block(0x22c48,target,[(UC_ARM_REG_R4,0x145000)])
 assert actual==target and m.reg_read(UC_ARM_REG_R8)==n
 print('PAL length',n,hex(actual))
for ident in (1179,1180):
 m.mem_write(0x145000,struct.pack('<III',1179,4,0x150000))
 m.mem_write(0x146000,struct.pack('<III',ident,20,0x151000))
 assert block(0x22f34,0x17f000,[(UC_ARM_REG_R0,0x145000),(UC_ARM_REG_R1,0x146000),(UC_ARM_REG_LR,0x180001)])==0x17f000
 print('queue match',ident,m.reg_read(UC_ARM_REG_R0))
 assert m.reg_read(UC_ARM_REG_R0)==(ident==1179)

# Exercise only the VHAL length gate, after vehicle ID lookup.
for n,total,stop in [(0,8,0x447316),(4,11,0x4472fc),(4,13,0x4472fc),
                     (4,12,0x384c),(256,264,0x384c),(495,503,0x384c)]:
 a.mem_write(0x510000,struct.pack(">II",1179,n))
 a.reg_write(UC_ARM_REG_R4,0x510000)
 a.reg_write(UC_ARM_REG_R6,total)
 a.reg_write(UC_ARM_REG_SP,0x590000)
 a.emu_start(0x4472e1,stop,count=14)
 assert a.reg_read(UC_ARM_REG_PC)==stop
 if stop==0x384c:
  assert a.reg_read(UC_ARM_REG_R1)==n and a.reg_read(UC_ARM_REG_R2)==0x510008
 print("VHAL",n,total,hex(stop))

# Supply allocator result, model memcpy, stop before IPC.
for payload in (bytes.fromhex("f4000000"),b"\xf4\0"+"测".encode("utf-16be")*127):
 n=len(payload)
 dst,src,sp=0x150000,0x151000,0x170000
 m.mem_write(src,payload)
 assert block(0x12832,0x12850,[(UC_ARM_REG_R0,dst),(UC_ARM_REG_R7,1179),
  (UC_ARM_REG_R5,n),(UC_ARM_REG_R6,src),(UC_ARM_REG_R8,n+6),(UC_ARM_REG_SP,sp)])==0x12850
 assert [m.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]==[dst+6,src,n]
 m.mem_write(dst+6,bytes(m.mem_read(src,n)))
 assert block(0x12854,0x1286a,[])==0x1286a
 assert m.mem_read(dst,n+6)==struct.pack(">IH",1179,n)+payload
 assert m.mem_read(sp+8,12)==struct.pack("<III",0x30400,dst,n+6)
 assert m.reg_read(UC_ARM_REG_R0)==3
 print("DI",n,bytes(m.mem_read(dst,6)).hex(),"IPC not called")
 # Reproduce DI_IPCC_Write serialization only, with a local output buffer.
 buf=0x152000
 assert block(0x109d8,0x10a00,[(UC_ARM_REG_R5,sp+8),(UC_ARM_REG_R4,n+6),
  (UC_ARM_REG_R6,buf)])==0x10a00
 assert [m.reg_read(r) for r in (UC_ARM_REG_R0,UC_ARM_REG_R1,UC_ARM_REG_R2)]==[buf+7,dst,n+6]
 header=bytes(m.mem_read(buf,7))
 assert header==bytes.fromhex('000403')+struct.pack('>I',n+6)
 print('IPC header',header.hex(),'total',n+13)

# Check the send-in-progress latch with synthetic DI return values.
for status in (0,1,0xffffffff):
 latch=0xe8658+0x1000
 m.mem_write(latch,bytes(4))
 assert block(0x22e96,0x22cfe,[(UC_ARM_REG_R0,status)])==0x22cfe
 assert int.from_bytes(m.mem_read(latch,4),'little')==int(status==0)
 print('DI return',status,'waiting',status==0)
