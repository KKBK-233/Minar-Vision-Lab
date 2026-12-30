"""离线 HTML 只内嵌一张样例及前一轮扫描曲线。"""
from utils import *
import base64
demo=next(j['name'] for j in load('C') if j['page']==1 and j['method']=='origin')
text=P('pad.tpl').read_text()
text=text.replace('@BASE@',base64.b64encode(P(demo+'.png').read_bytes()).decode('ascii'))
text=text.replace('@PRIOR@',json.dumps([round(float(x['acc'])*100,2)for x in getcsv('prior')]))
P('Minar-padding.html').write_text(text)
