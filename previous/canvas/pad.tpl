<!doctype html><html lang="zh-CN"><meta charset="utf-8"><title>Minar  /  白边实验台</title>
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{--g:#006b5f;--s:#52687a;--d:#112e41;--e:#d2e0e2;--bg:#f1f6f5}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--d);font:15px/1.6 system-ui,"Noto Sans CJK SC","Microsoft Yahei",sans-serif}
main{max-width:1010px;padding:26px 25px 42px;margin:auto}header{border-top:5px solid var(--g);padding:15px 0}small{font-size:12px;font-weight:700;letter-spacing:.14em;color:var(--g)}
h1{font-size:clamp(25px,4vw,35px);margin:3px 0}p{color:var(--s);margin:3px 0 9px}h2{margin:0 0 9px;font-size:18px}
section{display:grid;grid-template-columns:1fr 1.08fr;align-items:start;gap:18px}
article{min-width:0;border-radius:12px;padding:20px;background:white;border:1px solid var(--e)}
.controls,nav,.row{display:flex;gap:9px;flex-wrap:wrap;align-items:center;margin:8px 0}.row{justify-content:space-between}
button,select,.pick,input[type=number]{display:inline-block;border:1px solid #c1d2d5;border-radius:6px;background:#fff;cursor:pointer;color:var(--d);font:inherit;padding:7px 11px}
button:hover,.pick:hover,select:hover{background:#eaf5f1}.solid{color:white;background:var(--g);border-color:var(--g)}.solid:hover{background:#00534c}
input[type=number]{cursor:text;width:78px}input[type=range]{width:100%;display:block;margin:10px 0 18px;accent-color:var(--g)}
h3{font-size:16px;margin:0 0 9px} hr{border:0;border-top:1px solid var(--e);margin:19px 0}
.val{font-family:ui-monospace,monospace;color:var(--g);font-weight:bold;font-size:16px}
table{width:100%;font-variant-numeric:tabular-nums;font-size:14px;border-collapse:collapse}
th,td{text-align:right;padding:8px 6px;border-bottom:1px solid var(--e)}td:first-child,th:first-child{text-align:left;padding-left:2px}
th{color:var(--s);font-size:13px}
.info{font-size:13px;margin:10px 0;color:var(--s)}.ok{background:#e0f3ee;color:#075954;border-radius:6px;padding:10px 12px;margin:13px 0 0}
.warn{color:#993911;background:#fff0e7}#screen{max-width:100%;overflow:auto;text-align:center;max-height:740px;background:#eff4f4;padding:10px}
canvas{max-width:100%;height:auto;display:block;image-rendering:pixelated;margin:auto;outline:1px solid var(--e)}
#screen.native canvas{max-width:none}.fig{margin-top:16px}button:disabled{opacity:.5} footer{margin:16px 0;font-size:13px;color:var(--s)}
@media (max-width:780px){section{grid-template-columns:1fr}main{padding:14px 12px}article{padding:14px}button,.pick,select{font-size:14px;padding:6px 10px}}
.controls:has(#which){display:grid;grid-template-columns:1fr 1fr 1fr;gap:6px}.controls:has(#which) label{display:flex;align-items:center;justify-content:start;flex-wrap:wrap;gap:5px}.controls:has(#which) input{width:100%;min-width:0}.picker{display:flex;position:relative;align-items:center;gap:16px;border:1px solid #bed2d5;min-width:94px;justify-content:space-between;border-radius:6px;background:white;padding:7px 12px}.picker:after{content:'⌄';font-size:17px;color:var(--g);line-height:1}.picker:focus-within{outline:2px solid #195c69}.picker select{opacity:0;position:absolute;inset:0;height:100%;width:100%}
</style>
<main>
<header><small>MINAR　/　PIXEL ALIGNMENT</small><h1>白边怎样改变文字的落点？</h1>
<p>给整张图加边，保持字模和字号。先看分块预算，再验证关心的行。</p>
<nav><button id="load">导入本机 PNG</button><input type="file" accept="image/png" id="file" hidden><button id="reset">恢复实验样图</button><span id="source" class="info"></span></nav></header>
<section>
<article><h2>移动图片</h2>
<div class="row"><label for="up">上方填充</label><span class="val" id="upv"></span></div>
<input type="range" min="0" max="40" step="1" value="4" id="up">
<div class="row"><label for="dx">左侧填充</label><span class="val" id="dxv"></span></div>
<input type="range" min="0" max="40" step="1" value="0" id="dx">
<div class="row"><label for="fill">新增边缘</label><span class="picker"><span id="fillv" aria-hidden="true"></span><select id="fill"><option value="#ffffff">白色</option><option value="#e4e4e4">浅灰</option></select></span></div>
<div class="controls"><button id="zero">不加边</button><button id="four">顶部 +4 px</button><button id="both">填满共同余量</button></div>
<hr><h3>分块预算</h3>
<table><thead><tr><th>计算口径</th><th>原图</th><th>输出</th><th>变化</th></tr></thead><tbody id="stat"></tbody></table>
<div id="info" class="ok" aria-live="polite"></div><p id="spare" class="info"></p>
<p class="info">按原尺寸向上取整。仅适用于无需缩放的分块模式，未计倍率、附加文字和实际账单。</p>
<hr><h3>查看重点行的纵坐标</h3>
<div class="controls"><label for="which">行号<input type="number" min="1" max="50" value="5" id="which"></label><label for="start">首行 y<input type="number" min="0" max="4096" id="start" value="49"></label><label for="step">行距<input type="number" min="1" max="512" id="step" value="11"></label></div>
<p id="coords" class="info"></p><button id="best">在共同余量内试选位置</button>
<p class="info">按上轮 6 × 11 黑紫四态的历史曲线选一个候选位置。只考虑本行，其他行可能变差。使用其他字体或模型时请先校准。自定义图片需手动填写首行坐标和行距。</p>
</article>
<article><div class="row"><h2>输出预览</h2><label><input id="native" type="checkbox"> 原尺寸</label></div>
<div id="screen"><canvas id="canvas" width="364" height="607"></canvas></div>
<div class="row fig"><span class="val" id="size"></span><button id="save" class="solid">保存 PNG</button></div>
<p class="info">只在顶部和左边加像素，原图所有行列保留。预览可缩放，导出时按原尺寸绘制。透明区域会铺为白色。</p></article>
</section>
<footer>全部操作在本地进行。示例取自本轮盲测的第一张原始密排图。分块参考 OpenAI 32 px 和 Claude 28 px 的公开 API 规则。</footer>
</main>
<script>
'use strict';
const $=id=>document.getElementById(id),prior=@PRIOR@;
let src,rev=0,example='data:image/png;base64,@BASE@';
const len=(n,k)=>Math.ceil(n/k)*k-n,common=n=>Math.min(len(n,28),len(n,32));
const count=(w,h,k)=>Math.ceil(w/k)*Math.ceil(h/k);
function num(id){return Math.round(Number($(id).value))}
function row(){return num('start')+(num('which')-1)*num('step')}
function valid(){return ['start','which','step'].every(k=>$(k).value!==''&&$(k).checkValidity())&&row()<src.height}
function refresh(){
 if(!src)return
 const a=num('up'),b=num('dx'),w=src.width,h=src.height,tw=w+b,th=h+a,c=$('canvas')
 $('fillv').textContent=$('fill').selectedOptions[0].textContent; $('upv').textContent=a+' px';$('dxv').textContent=b+' px'
 c.width=tw;c.height=th
 const ctx=c.getContext('2d')
 ctx.fillStyle=$('fill').value;ctx.fillRect(0,0,tw,th)
 ctx.fillStyle='#fff';ctx.fillRect(b,a,w,h);ctx.drawImage(src,b,a)
 $('size').textContent=tw+' × '+th+' px'
 const scores=[32,28].map(k=>[k,count(w,h,k),count(tw,th,k)])
 $('stat').innerHTML=scores.map(([k,old,next])=>'<tr><td>'+(k===32?'OpenAI 32':'Claude 28')+' px</td><td>'+old+'</td><td>'+next+'</td><td>'+(next>old?'+'+(next-old):'0')+'</td></tr>').join('')
 const ok=scores.every(([k,v,n])=>v===n),large=tw>1568||th>1568||count(tw,th,28)>1568||count(tw,th,32)>2500
 $('info').className='ok'+(ok&&!large?'':' warn')
 $('info').textContent=large?'可能超出模型的原图预算。请按所用模型的缩放规则复算。':ok?'两种分块数都保持不变。':'至少一种分块数上升。可减少留白或使用共同余量。'
 $('spare').textContent='原图可增加的总宽 × 高　32 px 规则下 '+len(w,32)+' × '+len(h,32)+' px，28 px 规则下 '+len(w,28)+' × '+len(h,28)+' px。'
 const y=row()
 $('coords').textContent=valid()?'字格顶边 y 从 '+y+' 移至 '+(y+a)+'，除以 32 的余数从 '+y%32+' 变为 '+(y+a)%32+'。':'请检查坐标和行号是否在原图内。'
 $('best').disabled=!valid()
}
async function load(url,title){
 const id=++rev,img=new Image()
 img.src=url
 try{
  await img.decode()
  if(id!==rev)return
  if(img.width>5000||img.height>5000||img.width*img.height>12000000)throw Error('too big')
  src=img;$('source').textContent=title+'　'+src.width+' × '+src.height+' px'
  $('dx').value=0;$('up').value=url===example?4:0;$('fill').value='#ffffff'
  $('start').value=url===example?49:0;$('step').value=11;$('which').value=url===example?5:1
  refresh()
 }catch(e){alert('无法加载图片，请使用宽高均不超过 5000 像素、总面积不超过 1200 万像素的 PNG。')}
 finally{if(url.startsWith('blob:'))URL.revokeObjectURL(url)}
}
$('file').onchange=e=>{
 const f=e.target.files[0];e.target.value=''
 if(!f)return
 if(f.type!=='image/png')return alert('请选择 PNG 图片。')
 load(URL.createObjectURL(f),'本机 PNG')
}
$('load').onclick=()=>$('file').click()
$('reset').onclick=()=>load(example,'实验样图')
for(const k of ['up','dx','which','step','start','fill'])$(k).oninput=refresh
$('native').onchange=()=>$('screen').classList.toggle('native',$('native').checked)
function move(x,y){$('dx').value=x;$('up').value=y;refresh()}
$('zero').onclick=()=>move(0,0);$('four').onclick=()=>move(0,4)
$('both').onclick=()=>{if(src)move(common(src.width),common(src.height))}
$('best').onclick=()=>{
 if(!src||!valid())return
 const y=row();let best=0
 for(let i=1;i<=common(src.height);i++)if(prior[(y+i)%32]>prior[(y+best)%32])best=i
 move(Math.min(num('dx'),common(src.width)),best)
}
$('save').onclick=()=>{
 if(!src)return
 $('canvas').toBlob(b=>{const a=document.createElement('a');a.href=URL.createObjectURL(b);a.download='minar-x'+num('dx')+'-y'+num('up')+'.png';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)},'image/png')
}
load(example,'实验样图')
</script></html>
