"""o200k_base for plain printable ASCII + LF, using OpenAI's mergeable ranks."""
import re,base64,functools,hashlib
from pathlib import Path
f=Path("o200k_base.tiktoken")
if f.exists():
 data=f.read_bytes()
 assert hashlib.sha256(data).hexdigest()=="446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d"
 ranks={base64.b64decode(t):int(n) for t,n in (line.split()for line in data.splitlines() if line)}
 assert len(ranks)==199998
 pat=re.compile(r"""[^\r\nA-Za-z0-9]?[A-Z]*[a-z]+(?i:'s|'t|'re|'ve|'m|'ll|'d)?|[^\r\nA-Za-z0-9]?[A-Z]+[a-z]*(?i:'s|'t|'re|'ve|'m|'ll|'d)?|[0-9]{1,3}| ?[^\sA-Za-z0-9]+[\r\n/]*|\s*[\r\n]+|\s+(?!\S)|\s+""")
 @functools.lru_cache(50000)
 def bpe(s):
  data=s.encode('ascii')
  if data in ranks:return 1
  l=[data[i:i+1] for i in range(len(data))]
  while len(l)>1:
   rank,pos=min((ranks.get(l[i]+l[i+1],999999),i) for i in range(len(l)-1))
   if rank>=999999:break
   l[pos:pos+2]=[l[pos]+l[pos+1]]
  return len(l)
 def count(s):
  assert all(c=='\n' or 32<=ord(c)<=126 for c in s)
  pieces=pat.findall(s)
  assert ''.join(pieces)==s
  return sum(bpe(p) for p in pieces)
else:
 import tiktoken
 enc=tiktoken.get_encoding('o200k_base')
 def count(s):return len(enc.encode_ordinary(s))
assert count('antidisestablishmentarianism')==6
assert count('2 + 2 = 4')==7
if __name__=='__main__':
 from sentences import materials
 texts=[Path('source',n+'.txt').read_text() for n in ('code-1','commits-1','commits-2')]
 lst=materials()
 texts+=['\n'.join(t['text'] for t in lst),'\n'.join(str(t['id'])+'|'+t['text']for t in lst)]
 counts=list(map(count,texts))
 assert counts==[3176,4259,2670,1191,1404],counts
 print('o200k_base',counts)
