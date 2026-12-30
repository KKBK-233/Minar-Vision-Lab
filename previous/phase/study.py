from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics as fm
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from pathlib import Path as P
import fitz,io,csv,json
fm.registerFont(TTFont("c",io.BytesIO(fitz.Font(fontname='cjk').buffer)))
for n,file in [('b','DejaVuSans-Bold'),('r','DejaVuSans'),('m','DejaVuSansMono')]:
 fm.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+file+'.ttf'))
W,H=612,846
c=canvas.Canvas('Minar-single-study.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Minar · 单层文字的位置扫描与同图对照')
c.setAuthor('OpenAI')
ink='#102e40';sub='#486276';green='#007163';brick='#a74526';mist='#ecf6f4';rule='#d4e1e5';paper='#f3f6f8'
def box(x,y,w,h,fill):
 c.setFillColor(HexColor(fill));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def text(x,y,s,sz=11,col=ink,strong=False,font='c',al='l',limit=0):
 s=str(s);width=fm.stringWidth(s,font,sz)
 if al=='r':x-=width
 elif al=='m':x-=width/2
 if (limit and width>limit+.2) or x+width>W-24 or x<24:print('overflow',s,x,width,limit)
 c.setLineWidth(sz*.031);c.setStrokeColor(HexColor(col));c.setFillColor(HexColor(col))
 o=c.beginText(x,H-y);o.setFont(font,sz)
 if strong:o.setTextRenderMode(2)
 o.textOut(s)
 if strong:o.setTextRenderMode(0)
 c.drawText(o)
def para(y,lines,sz=11.2,col=sub,x=43,space=19):
 for j,s in enumerate(lines):text(x,y+j*space,s,sz,col,limit=526)
def head(p,title,section):
 box(0,0,W,6,green)
 text(43,38,'MINAR    /    VISUAL CONTEXT',9,green,font='b')
 text(W-43,38,section,10,sub,al='r')
 box(43,51,526,0.8,rule)
 text(43,92,title,24,ink,True,limit=526)
 box(43,796,526,0.8,rule)
 text(43,817,'单层文字    /    364 × 603 px    /    2026.12.29',9,sub)
 text(569,817,f'0{p}   /   05',9,green,font='b',al='r')
def h2(y,s):text(43,y,s,15,ink,True)
def table(y,headers,lines,widths,mark=(),dy=29,sz=10.7):
 assert sum(widths)==526
 for r,vals in enumerate([headers]+lines):
  top=y+r*dy
  if not r:box(43,top,526,dy,ink)
  elif r in mark:box(43,top,526,dy,mist)
  x=43
  for j,(v,ww)in enumerate(zip(vals,widths)):
   value=str(v)
   font='r'if r and j and all(ord(a)<127 for a in value)else 'c'
   text(x+10 if not j else x+ww-9,top+dy/2+3.6,value,sz,'#ffffff'if r==0 else green if r in mark else ink,r in mark and font=='c',font,'l'if j==0 else 'r',ww-14)
   x+=ww
  if r:box(43,top+dy-.5,526,.5,rule)
 return y+dy*(len(lines)+1)
def note(y,title,lines):
 h=40+18*len(lines);box(43,y,526,h,mist);box(43,y,3,h,green)
 text(56,y+22,title,12,green,True)
 para(y+42,lines,10.3,ink,56,17.5)
def pic(fn,x,y,w,h):
 c.drawImage(fn,x,H-y-h,w,h,preserveAspectRatio=True,anchor='c')
from utils import getcsv,load
def pct(x):return f'{float(x):.1f}%'
def pp(x):return f'{float(x):+.2f}'
def pct_n(n,total):return pct(int(n)*100/int(total))
def f(k,s):return f"{int(k):,} / {int(s):,}"
r=getcsv('results')
a,b,g,d=r
e=getcsv('effects')
def effect(unit,a='base',b='combined'):
 return next(v for v in e if v['task']==unit and v['a']==a and v['b']==b)
def ci(x):return f"{pp(x['low'])} 至 {pp(x['high'])}"
labels=['原版','只调行距','四色直立','行距与四色组合']
head(1,'同样的画布能多读对多少？','01   /   留出测试')
para(122,['24 份新内容，每页 50 行 × 6 列。字模、字号、画布尺寸、字段数和问题相同。','只写一层文字。原版用黑紫两色和 18° 右倾编码四种状态。四色版改用黑、绿、紫、橙，全部直立。'],10.5)
for j,(stem,t)in enumerate([('base','原版  /  固定 11 px 行距'),('combined','组合版  /  调整行距并换为四色直立')]):
 x=43+j*267
 box(x,167,259,25,paper)
 text(x+129.5,184,t,10.1,ink,True,al='m')
 pic('test-'+stem+'.png',x,200,259,86)
h2(327,'从样式识别到逐字抄写')
table(342,['方案','单格分类','整行全对','字符正确','整串全对'],[[title,*[pct_n(z['chars'if k=='char'else k],z[k+'_n']) for k in ('cell','row','char','word')]]for title,z in zip(labels,r)],[134,98,98,98,98],mark=(4,),dy=27)
para(503,['每种方案抽查 288 行，每行 6 格，共 1,728 个样式判断。另从不同的行抄写 192 个八位混合串，','共 1,536 个字符。逐位置比较并区分大小写。整行要求六个类别全部正确，整串要求八位全部正确。'],10.6)
h2(566,'组合版相对原版的变化')
table(582,['指标','原版答对','组合版答对','变化（百分点）','按页重抽 95% 区间'],[[t,f(a[k],a[k+'_n']),f(d[k],d[k+'_n']),pp(effect(k)['diff']),ci(effect(k))]for k,t in [('cell','单格分类'),('row','整行全对'),('word','整串全对')]], [95,104,105,104,118],dy=25,sz=10)
note(700,'如何理解基线',['对照中的原版为本轮用旧版式重测的结果，和上轮使用了不同的问题。六名读者轮换，同一人不看','同一内容的另一版。同一读者和同页题目的回答有关联，重抽范围仅反映本批页面的波动。'])
c.showPage()
head(2,'为什么改行距，却保留了横坐标？','02   /   位置扫描')
para(122,['为给两个方向都留出平移空间，扫描页设为 47 行 × 5 列。16 份内容各生成 3 版，横纵起点都覆盖','0 至 31 px，步长 1 px。三名读者轮换盲读，每张抽查 20 行。结果只用于调参，不计入正式对照。'],10.6)
pic('Minar-position.png',43,166,526,290)
h2(496,'用扫描数据挑选行的起点')
para(522,['以画布左上角为原点，坐标指字格顶边或左边。固定 11 px 的行距会经过一系列容易读错的纵坐标。','扫描数据按同页同一串配对，检查 5 至 64 像素的候选周期。纵向信号最强的两个周期为 16 和 32，','横向没有同样的证据。这不能直接推断视觉编码器的分块尺寸。'],10.6)
para(601,['把纵坐标除以 32 的余数作为评分依据。扫描数据占 70%，上一轮四态及位置复测数据占 30%。','动态规划为 50 行选定一套起点，允许相邻行相距 10 至 13 px，限制相对原位的偏移不超过 6 px。','此后固定使用这张位置表，不再根据内容逐页调整。列坐标不变，本批图的笔画像素没有重叠。'],10.6)
note(694,'使用边界',['这份位置表针对本次字模和 364 × 603 原图。缩放、转码、换字体、换上传方式或模型后都要复测。','移动的单位是整行，没有额外的文字层。行距可变化，字符横向步长保持 6 px。'])
c.showPage()
head(3,'原来倾斜的字段，改善了多少？','03   /   拆开看各类字段')
para(121,['每种状态都抽取 48 个八位串。同一批内容分成四个版本，问题相同。B、D 在原版和只调行距版为','右倾文字，换成全直立版后分别用绿、橙表示。A、C 在各版中始终是黑、紫直立。'],10.8)
conf=getcsv('confusions')
def gtab(tag):
 return [f(v['copied'],48)for v in conf if v['truth']==tag]
table(170,['状态','原版','调行距','四色直立','组合版'],[[j,*gtab(j[0])]for j in ['A  黑色直立','B  黑斜体变绿色','C  紫色直立','D  紫斜体变橙色']],[142,96,96,96,96],mark=(2,4),dy=28)
para(337,['原本倾斜的 96 个串中，完整抄对从 1 个升至 49 个。始终保持直立的另 96 个串由 34 个升至 42 个。','B、D 同时更换了颜色和倾角，现有实验不能分开估算二者的贡献。'],10.6)
h2(404,'读者差异与图例切换')
readers=[s for s in getcsv('by_reader')if s['unit']=='word']
table(422,['整串正确率',*['读者 '+str(i)for i in range(1,7)]],[[t,*[pct(s[z['method']])for s in readers]]for t,z in zip(['原版','只调行距','四色直立','组合版'],r)],[106]+[70]*6,mark=(4,),dy=24,sz=10.2)
para(570,['每人每种版本抄写 32 个串。六人使用组合版的整串正确率都比个人原版高，幅度有差异。','在 24 个来源页中，组合版比原版抄对更多整串的有 20 页，持平 3 页，少抄对 1 页。'],10.6)
para(624,['只换成四色直立的样式分类有两页明显偏低。读者 1 在切换图例后的前两页经常读反 A 与 B。','两页按原答卷合计答对 65 / 144。若事后将 A、B 整页互换会变为 126 / 144。正式统计保留原答。'],10.5)
note(692,'使用建议',['只需判断字段类别时，先试调整行距并保留原图例。需要抄录内容时，优先考虑组合版。','即便组合版也只完整抄对 91 / 192 个随机串。需要精确 ID 时，返回行号，再从原始索引核验。'])
c.showPage()
head(4,'换成合成日志，收益还在吗？','04   /   日志对照')
para(121,['12 页新日志，每页 50 条。事件由第 4 列 ID 的样式表达，紧凑文本将事件写作单个字母。','三名新读者轮换读原版、组合版与文本。每人每种格式读 4 页，每份内容只看一次。'],10.7)
def showlog(stem,label1,label2,m1,m2):
 for j,(method,title)in enumerate([(m1,label1),(m2,label2)]):
  x=43+j*267
  box(x,158,259,23,paper)
  text(x+129.5,174,title,10.2,ink,True,al='m')
  pic(stem+'-'+method+'.png',x,188,259,93)
showlog('logimg','原版  /  黑紫直斜','组合版  /  四色直立','base','combined')
lg=getcsv('log_results')
def loghits(k,t):
 vals=[f(sum(int(v[c1])for c1 in k),sum(int(v[c1+'_total'])for c1 in k))for v in lg]
 return [t,*vals]
h2(310,'同一页，三种输入方式')
table(324,['任务','原版','组合版','紧凑文本'],[loghits(k,t)for k,t in [('A','按行读取事件和状态码'),('B','按时间与主机找行号'),('C','找出两行中耗时更长的一行'),('D','按行抄出完整 ID'),('ABC','合计，不含抄 ID'),('ABCD','合计，含全部题目')]],[208,106,106,106],mark=(5,),dy=24.5)
para(519,['去掉抄 ID 的题，答对率从 86.1% 升到 92.1%，按页重抽的差值区间为 -0.5 至 +13.9 个百分点。','只看两类需要返回行号的题目，组合版答对 135 / 144。用页号与行号回查原文，就能取回对应 ID。','这组任务包括较容易的二选一，不能用这个合计值代替在全页里搜索的准确率。'],10.4)
h2(607,'同尺寸改版对输入预算有什么影响？')
para(633,['按 Minar 估算规则，原图和改版图都是 274 个图像 token。加上 24 个 token 的示例读图说明，','约为 298。以 o200k_base 计算，紧凑文本平均约 1,619 个 token。该口径下输入预算低约 81.6%。'],10.5)
note(692,'如何解读这笔预算',['仅比较本批合成日志的主体输入，未计提问、输出、验证、重试或回查。图像数字来自面积公式，','没有测到账单或模型内部 token。不同模型及图像预处理可能改变结果。紧凑文本在本批题上全对。'])
c.showPage()
head(5,'只要找到行，就能取回正确的 ID 吗？','05   /   索引复测')
para(121,['另取 12 页新日志。每五行中有一条符合指定事件，例如 ALERT。三名新读者分别返回两位行号和','三位 HTTP 码。三个排法的每页内容相同。行首标记版将行号百位的 0 换成 ID 的事件字母。'],10.6)
showlog('lookup','组合版  /  原行号','行首标记  /  在行号开头重复事件','combined','prefix')
h2(310,'通过页号和行号，从原文索引取回 ID')
g={z['method']:z for z in getcsv('lookup_method')}
def locrow(m,title):
 z=g[m];return [title,f(z['found'],120),pct_n(z['found'],120),f(z['exact'],120),pct_n(z['exact'],120)]
table(324,['输入','ID 正确','正确率','行号和码全对','正确率'],[locrow(m,t) for m,t in [('base','原版'),('combined','组合版'),('prefix','组合版加行首标记')]],[147,97,83,116,83],dy=26)
para(452,['三组成绩相近。行首标记版比组合版多找对 2 行，差值为 +1.7 个百分点，按页重抽区间为','-2.5 至 +5.8 个百分点。没有可靠证据说明重复标记能提高准确率。每题只需在给定的五行中找','一个目标，不能把结果当作在 50 行中自由检索的成功率。'],10.6)
h2(529,'为什么只校验状态码会漏错？')
para(555,['三组共 360 次作答，选错行 9 次。这 9 次的状态码全都符合误选的那一行。仅用状态码校验，','会放过全部 9 个错误 ID。核对题目要求的事件和范围，可以拦下这 9 次。每组只有一个匹配项，','所以这一步等价于核对检索条件。若实际业务有多条匹配记录，需要其他字段进一步区分。'],10.5)
para(630,['例如图中的第 1 至 5 行要找 ALERT。有一份答卷报第 3 行和 429，二者相符，但事件是 CACHE。','正确答案为第 4 行和 502。离线工具选择“索引示例”，可分别输入 D03429 和 D04502 验证。'],10.5)
note(689,'实验边界',['四轮共 15 个独立子智能体会话，读者仅获分配的题单和输入，未核实其底层 Astra 版本。','只测试了合成的 ASCII 随机串和日志。模型或输入路径变化后，建议用新页重新校准和验收。'])
c.showPage()
c.save()
