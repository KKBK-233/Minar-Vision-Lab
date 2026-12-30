"""把与盲测相同的 JS 渲染器和字模内嵌到离线对照页。"""
from utils import *
src=P('paint.cjs').read_text().split('const W=')[1].split('module.exports')[0]
src='const W='+src.replace('Buffer.alloc(W*H*3,255)','new Uint8Array(W*H*3).fill(255)')
data={k:[' '.join([r['state'],*r['words']]) for r in load(k)['rows']]for k in ['T01','T02','L01','L02','Q01']}
obj=dict(font=load('font'),samples=data,base=load('policy')['base'],adjusted=load('policy')['adjusted'])
page=P('workbench.tpl').read_text().replace('/*RENDER*/',src).replace('/*DATA*/',json.dumps(obj,separators=(',',':')).replace('</','<\\/'))
P('Minar-single-lab.html').write_text(page)
