<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Minar · 单层文字排版实验</title>
<style>
*{box-sizing:border-box}
body{font:15px/1.6 system-ui,"Noto Sans CJK SC","Microsoft Yahei",sans-serif;background:#f1f5f5;color:#163448;margin:0}
main{max-width:986px;margin:0 auto;padding:30px 24px 48px}
header{border-top:5px solid #007466;padding:15px 0}
header b{letter-spacing:.12em;color:#007065;font-size:12px}
h1{font-size:clamp(25px,4vw,36px);margin:5px 0 8px;line-height:1.34;letter-spacing:-.02em}p{margin:2px 0 8px;color:#415e70}
h2{font-size:19px;margin:0}
nav,footer,.control{display:flex;align-items:center;gap:10px;flex-wrap:wrap}
nav{margin:6px 0 15px}button,select{font:inherit;border:1px solid #bfd1d5;border-radius:6px;padding:7px 12px;background:white;color:#122f42;cursor:pointer}
select{height:38px;padding:0 10px;line-height:normal}button:hover,select:hover{background:#ecf6f4}button.save{color:white;background:#006e64;border:1px solid #006359}
button:disabled{background:#83999c;cursor:not-allowed}
#grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}
article,details{background:white;border:1px solid #d8e4e6;border-radius:12px;padding:18px}
article>p{font-size:14px;margin-top:4px}figure{margin:14px 0;padding:7px 0;background:#fff;border-block:1px solid #d9e4e5}
canvas{display:block;margin:auto;width:min(364px,100%);height:auto;image-rendering:pixelated}
footer{justify-content:space-between;color:#51707d;font-size:13px}
#grid.zoom{grid-template-columns:1fr}#grid.zoom canvas{width:min(728px,100%)}
details{margin:17px 0}summary{font-weight:650;cursor:pointer}textarea{width:100%;resize:vertical;min-height:210px;white-space:pre;display:block;font:14px/1.7 ui-monospace,monospace;border-radius:6px;border:1px solid #bdcfd4;padding:12px;margin:12px 0;color:#153248}
.note{font-size:13px}.error{color:#a34126;font-weight:600}label{display:flex;align-items:center;gap:6px}
@media (max-width:810px){#grid{grid-template-columns:1fr}main{padding:15px 12px}article,details{padding:13px}button,select{padding:6px 9px}nav{font-size:14px}}
 .menu{position:relative;display:inline-flex;align-items:center;gap:12px;border:1px solid #bfd1d5;border-radius:6px;background:#fff;padding:7px 12px;color:#163448}.menu:after{content:'⌄';font-size:17px;line-height:1;color:#007065}.menu:focus-within{outline:2px solid #3988a4}.menu select{position:absolute;opacity:0;inset:0;width:100%;height:100%}.menu:hover{background:#ecf6f4}
#index{margin-top:17px}#num{font:16px monospace;border:1px solid #bfced5;border-radius:6px;padding:8px 10px;width:104px;color:#163448} output{display:block;white-space:pre-wrap;overflow-wrap:anywhere;font:15px/1.8 monospace;color:#065b53}#index p{font-size:14px}#index .control{margin:12px 0}#index button{font-size:14px}
</style>
</head>
<body>
<main>
<header><b>MINAR　 /　 SINGLE LAYER</b><h1>同一页内容，五种排法</h1>
<p>每张图固定为 364 × 603 像素，最多 50 行、6 列。每个位置只写一次。数字 0 用红色，1 用蓝色，其他字符按图例显示。</p></header>
<nav>
<label>样本<span class="menu"><span id="sampleview" aria-hidden="true"></span><select id="sample"><option value="T01">随机串 01</option><option value="T02">随机串 02</option><option value="L01">日志 01</option><option value="L02">日志 02</option><option value="Q01">索引示例</option></select></span></label>
<label>对照方案<span class="menu"><span id="variantview" aria-hidden="true"></span><select id="variant"><option value="combined">行距和字色一起改</option><option value="prefix">组合版加行首标记</option><option value="position">只调行距</option><option value="inks">只换字色并取消斜体</option></select></span></label>
<label><input type="checkbox" id="zoom">放大检查</label>
</nav>
<div id="grid">
<article><h2>原版</h2><p>固定 11 px 行距，黑紫两色配合 18° 右倾。</p><figure><canvas id="left" width="364" height="603" aria-label="原版单层文字图"></canvas></figure><footer><span class="count"></span><button class="save" id="saveleft">保存原图</button></footer></article>
<article><h2 id="heading">组合版</h2><p id="how"></p><figure><canvas id="right" width="364" height="603" aria-label="对照方案单层文字图"></canvas></figure><footer><span class="count"></span><button class="save" id="saveright">保存对照图</button></footer></article>
</div>
<article id="index">
<h2>按行号回查原文</h2>
<p>输入当前页的行号，例如 07。两位行号前可加类别字母，日志模式下末尾可加三位状态码做校验。结果取自当前页原文。</p>
<form class="control" id="lookup"><label>行号 <input type="text" id="num" placeholder="07" autocomplete="off" maxlength="6" spellcheck="false"></label><button id="read" type="submit">查回字段</button></form>
<output id="found" aria-live="polite"></output></article>
<details><summary>编辑内容并生成自己的样图</summary>
<p>每行先写 6 个状态字母 A 至 D，再用空格分隔 6 个字段。每个字段 1 至 8 个可见 ASCII 字符，暂不支持 $ 和 |。空行会跳过。</p>
<p class="note">随机串示例　ABCDAB tok01 r02 /auth/21 ZnA63BKu 200/1420 55284KiB</p>
<textarea id="raw" spellcheck="false" wrap="off" aria-label="六列原始输入"></textarea>
<div class="control"><label><input type="checkbox" id="log">日志表头</label><button id="apply">更新两张图</button><button id="reset">恢复样本</button></div>
<p id="status" aria-live="polite"></p>
</details>
<p class="note">所有渲染均在本地进行，不发送输入内容。放大仅改变显示比例。用于视觉模型测试时请保存原图，不要截取放大后的页面。</p>
</main>
<script>
'use strict'
const {font,samples,base,adjusted}=/*DATA*/
const assert=v=>{if(!v)throw Error('字形发生重叠或越界')}
/*RENDER*/
const $=k=>document.getElementById(k)
const captions={prefix:['组合版加行首标记','行号首位重复第 4 列的类别，后两位表示行号。'],combined:['组合版','10 至 13 px 行距，四种颜色，全部直立。'],position:['只调行距','10 至 13 px 行距，黑紫两色配合 18° 右倾。'],inks:['只换字色并取消斜体','固定 11 px 行距，四种颜色，全部直立。']}
function draw(text,method,islog){
 const rows=text.split(/\r?\n/).filter(x=>x.trim()).map((line,i)=>{
  const [state,...words]=line.trim().split(/\s+/)
  if(!/^[ABCD]{6}$/.test(state)||words.length!==6||words.some(s=>!/^[!-~]{1,8}$/.test(s)||s.includes('$')||s.includes('|')))throw Error('请检查第 '+(i+1)+' 行的状态、字段数和长度。')
  return {state,words,n:String(i+1).padStart(3,'0')}
 })
 if(rows.length<1||rows.length>50)throw Error('请提供 1 到 50 行内容。')
 return {rgb:paint({rows},{x:[27,83,139,195,251,307],y:method==='base'||method==='inks'?base:adjusted,prefix:method==='prefix',flat:['combined','inks','prefix'].includes(method),logs:islog}),n:rows.length}
}
function putCanvas(id,res){
 const ctx=$(id).getContext('2d'),im=ctx.createImageData(W,H)
 for(let i=0;i<W*H;i++){const j=4*i,k=3*i;im.data[j]=res.rgb[k];im.data[j+1]=res.rgb[k+1];im.data[j+2]=res.rgb[k+2];im.data[j+3]=255}
 ctx.putImageData(im,0,0)
}
function lock(v){$('saveleft').disabled=v;$('saveright').disabled=v;$('read').disabled=v;$('found').textContent=''}
$('lookup').onsubmit=e=>{
 e.preventDefault()
 if($('read').disabled)return
 const value=$('num').value.trim().toUpperCase()
 const data=$('raw').value.split(/\r?\n/).filter(s=>s.trim())
 const match=/^([ABCD]?)(\d{2})(\d{3})?$/.exec(value)||/^()0?(\d{1,2})$/.exec(value)
 const say=(t,bad=false)=>{$('found').textContent=t;$('found').className=bad?'error':''}
 if(!match||!data[Number(match[2])-1])return say('请核对行号。当前页共 '+data.length+' 行。',true)
 const [state,...cols]=data[Number(match[2])-1].trim().split(/\s+/)
 if(match[1]&&match[1]!==state[3])return say('行号和第 4 列类别不匹配，请复核。',true)
 if(match[3]&&(!$('log').checked||!cols[4].startsWith(match[3]+'/')))return say('状态码校验失败，请检查日志模式与行号。',true)
 say('第 '+Number(match[2])+' 行　'+($('log').checked?'ID':'第 4 列')+'  '+cols[3]+'　类别 '+state[3]+'\n'+cols.join('  '))
}
function update(){
 for(const key of ['sample','variant'])$(key+'view').textContent=$(key).selectedOptions[0].textContent
 try{
  let text=$('raw').value,method=$('variant').value,islog=$('log').checked
  let a=draw(text,'base',islog),b=draw(text,method,islog)
  putCanvas('left',a);putCanvas('right',b)
  $('heading').textContent=captions[method][0];$('how').textContent=captions[method][1]
  document.querySelectorAll('.count').forEach(el=>el.textContent=a.n+' 行 · '+6*a.n+' 个字段')
  $('status').className='';$('status').textContent='已绘制 '+a.n+' 行。';lock(false)
 }catch(e){$('status').textContent=e.message;$('status').className='error';lock(true);document.querySelector('details').open=true}
}
function reset(){
 const k=$('sample').value;$('raw').value=samples[k].join('\n');$('log').checked=!k.startsWith('T');update()
}
$('raw').oninput=()=>{lock(true);$('status').textContent='有尚未应用的修改。'}
$('log').onchange=update;$('apply').onclick=update;$('reset').onclick=reset
$('sample').onchange=reset;$('variant').onchange=update
$('zoom').onchange=()=>{$('grid').classList.toggle('zoom',$('zoom').checked)}
for(const id of ['left','right'])$('save'+id).onclick=()=>{const a=document.createElement('a');a.href=$(id).toDataURL('image/png');a.download='minar-'+(id==='left'?'base':$('variant').value)+'.png';a.click()}
reset()
</script>
</body>
</html>
