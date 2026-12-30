<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Minar Vision Lab · Astra 逐行复核</title>
<style>
:root{--ink:#153144;--sub:#506777;--teal:#006d61;--line:#d8e4e6;--mint:#e0f3ef;--red:#a63717}
*{box-sizing:border-box}
body{margin:0;background:#f0f5f5;color:var(--ink);font:15px/1.65 system-ui,"Noto Sans CJK SC",sans-serif}
main{max-width:1090px;margin:auto;padding:24px}
header{border-top:5px solid var(--teal);padding:14px 0}
h1,h2,p{margin:4px 0}h1{font-size:clamp(24px,3vw,34px);line-height:1.4}h2{font-size:18px}p{color:var(--sub)}
small{font-size:12px;letter-spacing:.12em;color:var(--teal);font-weight:700}
nav,footer,.bar,label{display:flex;gap:10px;align-items:center;flex-wrap:wrap}
nav{margin:8px 0 18px;gap:14px}footer,.bar{justify-content:space-between}
button,select{background:white;border:1px solid #bdcfd2;border-radius:6px;font:inherit;color:var(--ink);padding:6px 10px;min-height:38px;cursor:pointer}
select{max-width:100%;padding:2px 9px}button:hover{border-color:var(--teal)}.active{background:var(--teal);color:white;border-color:var(--teal)}
article{background:white;border:1px solid var(--line);border-radius:11px;padding:18px;min-width:0}
section{display:grid;grid-template-columns:412px minmax(0,1fr);gap:16px;align-items:start}
#pic{position:relative;width:100%;max-width:364px;margin:14px auto;outline:1px solid var(--line)}
#mark{position:absolute;top:10px;height:11px;outline:2px solid #009783;background:rgba(0,169,143,.08);display:none;pointer-events:none}
canvas{display:block;width:100%;height:auto;image-rendering:pixelated}
footer,p.hint{font-size:13px;color:var(--sub)}#summary{padding:9px 12px;margin:11px 0;background:var(--mint);color:#07574e;border-radius:6px;font-size:14px}
table{width:100%;border-collapse:collapse;text-align:left;font-size:14px}
th{color:var(--sub);font-weight:500}td,th{padding:4px 7px;border-bottom:1px solid var(--line)}
td{font-family:ui-monospace,Consolas,monospace;letter-spacing:.035em}td:first-child{color:var(--sub)}tr[data-i]{cursor:pointer}
tr[data-i]:hover,tr.sel{background:#edf7f5}.err{color:var(--red);font-weight:bold;text-decoration:underline}.ok{color:var(--teal)}#detail{font-size:14px;margin:10px 0;min-height:22px}
aside{margin:16px 0;color:var(--sub);font-size:13px}
@media(max-width:850px){section{grid-template-columns:1fr}main{padding:14px}article{padding:13px}td,th{padding:6px 3px;font-size:13px}nav{gap:9px}nav label{max-width:100%}}
</style></head>
<body><main>
<header><small>MINAR　/　VISION LAB</small><h1>Astra 盲测原图与答卷</h1>
<p>选择同一页的不同排版，对照读者的原始回答。点击一条记录，在图中定位对应的行或字段。</p></header>
<nav><label>实验<select id="stage"></select></label><label>来源页<select id="page"></select></label><label>排版<select id="plan"></select></label></nav>
<section><article>
<div class="bar"><h2 id="source">原图</h2><button id="save">保存 PNG</button></div>
<div id="pic"><canvas id="image" width="364" height="603"></canvas><div id="mark"></div></div>
<footer><span id="info"></span><button id="clear">取消定位</button></footer>
<p class="hint" id="detail"></p>
</article>
<article><div class="bar"><h2>本页答卷</h2><div><button id="full">样式分类</button> <button id="copy">抄写内容</button></div></div>
<div id="summary"></div>
<table><thead><tr><th>行 / 列</th><th>原文</th><th>盲答</th><th>对位</th></tr></thead><tbody id="body"></tbody></table>
<p class="hint">下划线标出读错的位置。星号表示补充题，未计入共同题。原图从字模生成，定位框不会写入下载文件。</p></article></section>
<aside>Astra 为会话标签，后端版本未独立核验。主试验有 12 份内容、6 种排版，追加试验有 9 份新内容、3 种排版。读者在同一轮只看到每份内容的一种版本。两轮不可跨页配对。此页面含真值，仅用于复核。所有数据与代码都在本地运行。</aside>
</main>
<script>
'use strict'
const data=/*DATA*/
/*PIXELS*/
const $=id=>document.getElementById(id)
const titles={fixed:'固定 11 px',dynamic:'动态 50 行',offset:'三行循环 · y = 47',three:'三行循环 · y = 48',seven:'64 px 七行',four:'32 px 四行',fit52:'优化 52 行'}
function choose(id,names,keep=''){
 $(id).replaceChildren(...names.map(k=>new Option(titles[k]||k,k)))
 if(names.includes(keep))$(id).value=keep
}
function sheet(){return data.sections[$('stage').value][$('page').value]}
function clear(){
 $('mark').style.display='none'
 $('detail').textContent='已选图像尺寸为 364 × 603 px。'
 for(const tr of $('body').children)tr.classList.remove('sel')
}
let copy=false
function repaint(){
 clear()
 const cur=sheet(),plan=$('plan').value,[file,ask,coords,answers,extra]=cur.v[plan],ystarts=data.plans[plan]
 const {raw,clashes}=pixels(cur.rows,ystarts,data.font)
 const ctx=$('image').getContext('2d'),out=ctx.createImageData(364,603)
 for(let i=0,j=0;i<raw.length;i+=3,j+=4){
  out.data[j]=raw[i];out.data[j+1]=raw[i+1];out.data[j+2]=raw[i+2];out.data[j+3]=255
 }
 ctx.putImageData(out,0,0)
 $('source').textContent=file+' · '+ystarts.length+' 行'
 $('info').textContent=(ystarts.length*6)+' 个字段　'+clashes+' 次像素冲突'
 $('save').onclick=()=>{
  const a=document.createElement('a')
  a.download=file+'.png';a.href=$('image').toDataURL('image/png');a.click()
 }
 $('full').classList.toggle('active',!copy)
 $('copy').classList.toggle('active',copy)
 const queries=copy?coords:ask.map(n=>[n,0])
 $('body').replaceChildren()
 let matched=0,exact=0
 queries.forEach(([n,c],i)=>{
  const more=!copy&&extra.includes(n),truth=cur.rows[n-1].split(' ')[c],guess=answers[i+(copy?18:0)]
  const hits=Array.from(truth).filter((t,k)=>t===guess[k]).length
  if(!more){matched+=hits;exact+=Number(guess===truth)}
  const row=document.createElement('tr')
  row.dataset.i=i;row.tabIndex=0
  function td(s){const el=document.createElement('td');el.textContent=s;row.append(el);return el}
  td(String(n).padStart(3,'0')+(copy?'/'+c:more?' *':''))
  td(truth)
  const r=td('')
  for(let j=0;j<Math.max(truth.length,guess.length);j++){
   const span=document.createElement('span')
   span.textContent=guess[j]||'·';span.className=truth[j]===guess[j]?'':'err';r.append(span)
  }
  td(hits+'/'+truth.length).className=guess===truth?'ok':''
  row.onclick=()=>{
   clear();row.classList.add('sel')
   const y=ystarts[n-1],m=$('mark')
   m.style.display='block';m.style.top=(y/603*100)+'%';m.style.height=(11/603*100)+'%'
   m.style.left=((copy?27+(c-1)*56:0)/364*100)+'%';m.style.width=((copy?48:364)/364*100)+'%'
   $('detail').textContent='第 '+n+' 行'+(copy?'第 '+c+' 列':'')+'　y = '+y+'　y mod 32 = '+(y%32)
   if(window.innerWidth<851)m.scrollIntoView({block:'center'})
  }
  row.onkeydown=e=>{if(e.key==='Enter'||e.key===' '){e.preventDefault();row.click()}}
  $('body').append(row)
 })
 $('summary').textContent=copy?'字符正确 '+matched+' / 64　整串全对 '+exact+' / 8':'共同题　样式正确 '+matched+' / 96　整行全对 '+exact+' / 16'
}
function stage(){
 const group=data.sections[$('stage').value]
 choose('page',Object.keys(group))
 choose('plan',Object.keys(titles).filter(t=>Object.hasOwn(sheet().v,t)),$('plan').value)
 repaint()
}
$('full').onclick=()=>{copy=false;repaint()}
$('copy').onclick=()=>{copy=true;repaint()}
$('clear').onclick=clear
$('page').onchange=$('plan').onchange=repaint
$('stage').onchange=stage
choose('stage',Object.keys(data.sections))
stage()
</script>
</body>
</html>
