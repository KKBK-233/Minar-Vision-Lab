// Recreate the 16 historical stimuli without changing the recorded answers.
const fs = require('fs'), path = require('path'), crypto = require('crypto');
const assert = require('assert/strict'), {PNG} = require('pngjs');
const {truth, order} = require('./experiment.json');
const F = require('../english/fonts/Cascadia-6.json');
const out = path.resolve(process.argv[2] || 'rendered');
F['¶']=[]; ['011111','111010','111010','011010','001010','001010','001010','001010'].forEach((s,y)=>[...s].forEach((b,x)=>{if(b==='1')F['¶'].push([x,y+1,3])}));
const black=[0,0,0],red=[203,0,27],blue=[0,52,160],purple=[105,0,157],gray=[133,133,133];
// 与英文版同样的覆盖度量化，采用偶数舍入。
function round(v){let a=Math.floor(v);return v-a===0.5?a+(a%2):Math.round(v)}
function glyph(c,w,h,ink){
 let v={};for(const [x,y,l] of F[c]){
 for(let i=Math.floor(x*w/6);i<Math.ceil((x+1)*w/6);i++)for(let j=Math.floor(y*h/11);j<Math.ceil((y+1)*h/11);j++){
 let dx=Math.min((x+1)*w,6*(i+1))-Math.max(x*w,i*6),dy=Math.min((y+1)*h,11*(j+1))-Math.max(y*h,j*11);
 const k=[i,j].join(',');v[k]=(v[k]||0)+dx*dy*l;}}
 return Object.entries(v).map(([k,t])=>[...k.split(',').map(Number),ink.map(a=>255-round((255-a)*t/198))]);
}
function page(rows,h,rb){
 const cells=[], marks=new Set(),ys=[]; const width=Math.max(...rows.map(s=>s.length+3))*5+8;
 rows.forEach((s,j)=>{
 const seq=[...[String(j+1),'|'].map(c=>[c,purple]),...[...s].map(c=>[c,rb&&c==='0'?red:rb&&c==='1'?blue:black]),['¶',gray]];
 let pts=seq.flatMap(([c,col],k)=>glyph(c,5,h,col).map(([u,v,color])=>[4+5*k+u,v,color]));
 let y=j?ys[j-1]+h:4;
 while(pts.some(([x,v])=>marks.has((v+y)*width+x))) y++;
 ys.push(y);
 for(const [x,v,col] of pts){const pos=(v+y)*width+x;assert(!marks.has(pos)&&x>=0&&x<width);marks.add(pos);cells.push([x,v+y,col]);}
 });
 let height=Math.max(...cells.map(t=>t[1]))+5;
 const canvas=new PNG({width,height});canvas.data.fill(255);
 for (const [x,y,col] of cells)canvas.data.set(col,4*(x+y*width));
 return {png:PNG.sync.write(canvas,{colorType:2}),width,height,ys};
}
let matches = 0;
for (const a of order) {
  const lines = truth[a.p - 1].map(q => a.arm === 'D' && q.kind === 'commit' ? q.text.slice(41) : q.text);
  const {png, width, height, ys} = page(lines, a.arm === 'C' ? 11 : 9, a.arm !== 'A');
  assert.deepEqual([width, height, ys], [a.width, a.height, a.ys]);
  const folder = path.join(out, a.reader);
  fs.mkdirSync(folder, {recursive: true});
  fs.writeFileSync(path.join(folder, a.t + '.png'), png);
  if (crypto.createHash('sha256').update(png).digest('hex') === a.sha) matches++;
  else console.warn('PNG SHA-256 differs:', a.file);
}
console.log('Matching PNG SHA-256:', matches, '/', order.length);
if (matches !== order.length) process.exitCode = 1;
