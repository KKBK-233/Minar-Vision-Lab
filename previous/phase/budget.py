from utils import *
from count_ascii import count
hint='Read rows by number. Use the top legend for ID style. Red 0 and blue 1 mark digits only.'
tokens=[]
for j in load('logs'):
 if j['method']!='text':continue
 s=P(j['name']+'.txt').read_text()
 v=math.ceil(math.ceil(364/32)*math.ceil(603/32)*1.2)
 tokens.append(dict(page=j['page'],plain=count(s),visual=v,hint=count(hint),image_total=v+count(hint),reading_hint=hint))
dump('budget',tokens)
print('Compact direct text mean',mean(z['plain']for z in tokens),'visual approx',v,'guide',count(hint),'ratio',1-(v+count(hint))/mean(z['plain']for z in tokens))
