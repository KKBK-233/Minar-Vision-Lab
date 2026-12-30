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
c=canvas.Canvas('Minar-canvas-study.pdf',pagesize=(W,H),pageCompression=1)
c.setTitle('Minar · 画布尺寸、白边与读图位置')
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
 text(43,817,'单层文字    /    6 × 11 px    /    2026.12.29',9,sub)
 text(569,817,f'0{p}   /   03',9,green,font='b',al='r')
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
from utils import getcsv
def idx(name):return {x['method']:x for x in getcsv(name)}
def labels(y,strings,colors):
 for j,(t,col) in enumerate(zip(strings,colors)):
  x=43+176*j;box(x,y-5,14,2,col);text(x+20,y,t,9.6,col,True)
def plot(x,y,w,h,series,colors,low=40):
 def px(i):return x+w*i/31
 def py(n):return y+h*(100-n)/(100-low)
 for a in range(low,101,20):
  box(x,py(a),w,.5,rule);text(x-7,py(a)+3,str(a)+'%',8.4,sub,font='r',al='r')
 for i in [0,4,8,12,16,20,24,28,31]:
  text(px(i),y+h+14,str(i),8.5,sub,font='r',al='m')
 for j,(col,s)in enumerate(zip(colors,series)):
  c.setStrokeColor(HexColor(col));c.setLineWidth(1.6 if j==0 else 1.15)
  path=c.beginPath();path.moveTo(x,H-py(s[0]))
  for i,jj in enumerate(s[1:],1):path.lineTo(px(i),H-py(jj))
  c.setDash([] if j==0 else [3,2]);c.drawPath(path);c.setDash([])
  if j==0:
   for i,n in enumerate(s):
    c.setFillColor(HexColor(col));c.circle(px(i),H-py(n),1.9,fill=1,stroke=0)
def pct(v,n):return f'{100*int(v)/int(n):.1f}%'
def ff(v,n=2):return f'{float(v):.{n}f}'
head(1,'改变画布大小，纵向周期会跟着变吗？','01   /   画布对照')
para(122,['三种尺寸下，最明显的周期都在 16 px 附近。32 px 的信号较弱，但仍能解释相隔 16 px 的差异。','实验只改变画布，正文块贴左上，四角各加 4 × 4 黑点标记图像边界。字模、字号、问题保持一致。'],10.4)
pic('Minar-canvas.png',43,152,526,359)
data=idx('A_method');sig=idx('A_signals');split=idx('A_split')
tab=[]
for m in ['small','ref','large']:
 z=sig[m];r=data[m];g=split[m]
 tab.append([z['w']+' × '+z['h'],pct(r['ok'],r['n']),ff(z['scaled16'])+' / '+ff(z['scaled32']),ff(z['peak_short']),ff(g['advantage'])])
table(515,['画布','正确率','等比预测（px）','短峰（px）','两侧差（百分点）'],tab,[100,79,119,93,135],dy=24,sz=10.1)
para(635,['将纵坐标除以 32 的余数配成 0 与 16、1 与 17 等 16 对。用上轮扫描判断每对哪一侧较易读。','新图中两侧各有 864 次判断。最后一列为预测较易侧减较难侧的实测正确率差。'],10.5)
note(692,'如何理解 32 px',['在 28 至 37 px 区间内，三组局部峰依次为 32.3、31.6、33.0 px。大图还有相近或更强的其他峰。','实际排版可保留 32 个余数的差别。仅凭这些现象不能证明编码器内部有两种独立的网格。'])
c.showPage()
head(2,'纯白边会被自动裁掉吗？','02   /   空白与坐标')
para(122,['另取 12 页。在 456 × 754 px 的画布内把完整内容块向右移 46 px、向下移 40 px，分别用纯白边、','白边加四角黑点、浅灰边。每种条件各有 1,728 次判断。保留与移除顶边会产生不同的位置预测。'],10.5)
h2(186,'按整张图的坐标看，纯白边组与历史曲线吻合')
colors=[green,'#4a72ac',brick]
labels(214,['纯白边组实测','保留白边的历史预测','裁掉 40 px 的历史预测'],colors)
prior=[float(v['acc'])*100 for v in getcsv('prior')]
white=[float(v['ok_pct'])for v in getcsv('B_method_mod') if v['method']=='white']
plot(78,236,477,145,[white,prior,[prior[(i-40)%32]for i in range(32)]],colors)
text(315,417,'行起点 y 除以 32 的余数（px）',10,sub,al='m')
b=idx('B_method');bs=idx('B_signals');tab=[]
for name,m in [('纯白','white'),('四角黑点','marked'),('浅灰','gray')]:
 z=bs[m];r=b[m];tab.append([name,pct(r['ok'],r['n']),ff(z['peak_short']),ff(z['profile_abs'],3),ff(z['profile_local'],3)])
table(438,['外边缘','正确率','短峰（px）','保留白边的相关性','裁掉后的相关性'],tab,[96,72,87,139,132],mark=(1,),dy=26,sz=10.2)
para(570,['相关性按 32 个余数组的正确率计算，每组 54 格。历史曲线来自此前 4,800 次独立于本轮的判断。','纯白边组与其余两组的正确率差均小于 1 个百分点，按页重抽的差值区间都包含零。'],10.5)
para(630,['观察支持在这条读图路径上保留顶部留白的坐标效应。也可能有保持等效位置的预处理。实验没有','测到实际账单，不能判断模型是否在内部跳过了没有内容的图块。'],10.5)
note(694,'适用范围',['当前会话的子智能体只读指定的完整 PNG，并未独立核实其模型版本。没有调用 Claude 做盲读。','若输入经过平台缩放或裁边，请先校准模型实际接收的尺寸和原点，再使用这里的结果。'])
c.showPage()
head(3,'顶部主动补 4 px，哪些行会受益？','03   /   主动填充')
para(121,['另取 12 页，每页 50 行。用旧扫描预先标出预计改善或下降至少 10 个百分点的行，再对三种输入','询问同样的问题。每版共 1,800 格，每个行号均抽查 36 格。比较的是四态分类正确率。'],10.5)
h2(183,'同一块正文，改变画布上方的纯白留边')
cases={(x['method'],x['group']):x for x in getcsv('C_method_group')}
cases.update({(x['method'],'all'):x for x in getcsv('C_method')})
effects={(v['after'],v['group']):v for v in getcsv('C_effects')if v['before']=='origin'and v['unit']=='cell'}
def ct(g,t):
 s=[cases[m,g]for m in ['origin','inside','extend']]
 z=effects['extend',g];d=float(z['diff_pp'])
 return [t,s[0]['n'],*[pct(v['ok'],v['n'])for v in s],f'{d:+.1f}']
table(201,['预测分组','每版格数','原图','内移 4 px','扩图 4 px','扩图差值'],[ct(g,t)for g,t in [('benefit','预期上升 7 行'),('cost','预期下降 10 行'),('other','其余 33 行'),('all','全页合计')]],[125,76,72,84,84,85],mark=(4,),dy=26)
para(354,['内移版从底部借用 4 px，仍为 364 × 603。扩图版保留整张图，在顶部加白边至 364 × 607。','最后一列是扩图版相对原图的百分点变化。每种方案下，同一页的判定来自不同读者。'],10.6)
h2(422,'为什么难以靠整体平移让所有行都更清楚？')
para(447,['11 与 32 互质。行距固定为 11 px 时，连续 32 行的起点会走遍 32 种余数。假设各行权重相同，','且识别率仅由余数决定，那么整体平移只能改变哪些行容易读，这 32 行的平均预测不变。','可优先对齐标题、重点记录或索引行。对整页等权的场景，逐行微调起点可以绕开这个限制。'],10.6)
h2(535,'原图 364 × 603，还能加多少边？')
table(553,['公开分块口径','原图块数','扩图后块数','总宽可加','总高可加'],[['OpenAI  32 px','228','228','20 px','5 px'],['Claude  28 px','286','286','0 px','13 px']],[154,84,98,95,95],dy=25)
para(651,['表中余量按输入未经缩放计算。填到上边或左边会移动文字，填到下边或右边会保留原来的起点。'],10.4)
note(675,'建议使用方式',['为兼容这两个分块口径，上方可在 0 至 5 px 内试选。若原图长宽或平台预处理改变，应重新计算。','实际费用取决于模型、细节档和输入方式。全部盲答与统计脚本见复核包。'])
for x,t,url in [(43,'OpenAI 图像输入规则','https://developers.openai.com/api/docs/guides/images-vision'),(234,'Claude 图像与坐标规则','https://platform.claude.com/docs/en/build-with-claude/vision-coordinates')]:
 text(x,775,t,9,green,True)
 c.linkURL(url,(x,H-779,x+142,H-762),relative=0,thickness=0)
c.showPage()
c.save()
