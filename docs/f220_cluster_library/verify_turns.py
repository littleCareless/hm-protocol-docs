from pathlib import Path
from hashlib import sha256
import capstone as cs
import re, csv
import sys
if not __debug__: raise RuntimeError('Assertions required')
d=Path(sys.argv[1]).read_bytes()
assert sha256(d).hexdigest()=='73c53c29694d534efb6f3ccb38a7bab828eaa4231c92c761756cf213cff89ece'
m=cs.Cs(cs.CS_ARCH_ARM,cs.CS_MODE_THUMB)
pattern=d[0x1b860:0x1b870]
found=[x.start() for x in re.finditer(re.escape(pattern),d) if 0x3960<=x.start()<0x4537d4]
assert len(found)==22
for i in found:
 seq=[(op,args) for _,_,op,args in m.disasm_lite(d[i:i+16],i)]
 assert seq==[('movw','r0, #0xa801'),('movt','r0, #0x2170'),('adds','r0, #0x15'),('movw','r1, #0xf2d0'),('str','r0, [r4, r1]')]
print('VHAL TP',hex(0x2170a801+0x15),len(found),*[hex(x) for x in found])
lines=Path(sys.argv[2]).read_text().splitlines()
codes={}
for i,l in enumerate(lines):
 if 'iput v6, v0' in l and 'NavigationClusterTurnType;.MCAN_TURN_' in l and ('ROUNDABOUT' in l or 'ROUDNABOUT' in l):
  match=re.search('const/16 v6, #int (\\d+)',lines[i-1])
  if match:codes[int(match[1])]=l.split(';.')[1].split(':')[0]
for n in [*range(96,108),*range(192,206)]:print(n,codes[n])
for root in [str(Path(__file__).resolve().parent.parent)]:
 with open(root+'/90_tables/mcan_turn_codes.csv') as f:
  rows=list(csv.reader(f))
  for n in [*range(96,108),*range(192,206)]:
   if [str(n),codes[n]] not in rows:raise ValueError(('Missing',root,n))
