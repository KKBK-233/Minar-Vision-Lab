import random,string,json
from pathlib import Path as P
from schema import extract,restore,template
legend="0 O Q o  1 I l i  2 Z  5 S  8 B  6 G  9 g  U V  c C  rn"
head="n   time     host   path        id       code ms size"
random_rows=[3,4,9,10,17,18,24,25,32,33]
log_rows=[7,8,23,24,42,43,64,65,80,81,95,96]
def payload(domain,i):
 rng=random.Random((993720 if domain=='R' else 352618)+i)
 def code():return ''.join(rng.choices(string.ascii_letters+string.digits,k=8))
 if domain=='R':
  body=['%02d '%j+' '.join(code() for _ in range(6)) for j in range(1,36)]
  return [legend]+body,body
 def entry(k):
  val=code()
  city=rng.choice('tok sea lax chi fra ams syd lon'.split())
  path=rng.choice('auth recv blob sync list send ping push read save info post cart load item data'.split())
  status=rng.choice([200,201,204,301,304,400,401,403,404,409,429,502,503,504])
  ri=rng.randint
  return f'{k:03} {ri(0,23):02}:{ri(0,59):02}:{ri(0,59):02} {city}-{ri(1,89):02} /v{ri(1,5)}/{path}/{ri(11,99)} {val} {status} {ri(100,999)} {ri(1000,9999)}'
 body=[entry(k) for k in range(1,101)]
 assert [extract(restore(t)) for t in body]==body
 return [template,legend,head+' | '+head]+[a+' | '+b for a,b in zip(body[:50],body[50:])],body
