// 以固定的全角和半角宽度计算画布。读者只看从这些行生成的原始 PNG。
const fs = require('node:fs'), crypto=require('node:crypto'), sharp = require('sharp');
const pages = JSON.parse(fs.readFileSync('samples.json'));
const esc = s=>s.replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');
const width = s=>[...s].reduce((n,c)=>n+(c.charCodeAt(0)<128?0.5:1),0);
async function render(){
 const info=[];
 for(const round of [0,1]) for (const r of [0,1,2]) for (const t of [0,1,2]){
   const p=(r+t)%3, size=(round?[7,8,9]:[9,11,13])[(r+2*t)%3], step=size+1;
   const lines=pages[p],w=Math.ceil((2+Math.max(...lines.map(row=>width(row.body))))*size)+8, h=step*lines.length+8;
   const xml=['<svg xmlns="http://www.w3.org/2000/svg" width="'+w+'" height="'+h+'"><rect width="100%" height="100%" fill="white"/>',
     '<g font-size="'+size+'" font-family="Noto Sans Mono CJK SC" xml:lang="zh-CN" xml:space="preserve">'];
   for(const [j,line] of lines.entries()){
      const y=4+j*step+size-1;
      xml.push('<text x="4" y="'+y+'" fill="#69009d">'+String(j+1).padStart(2,'0')+'|</text>');
      xml.push('<text x="'+(4+size*2)+'" y="'+y+'">'+esc(line.body)+'</text>');
   }
   xml.push('</g></svg>');
   const output=await sharp(Buffer.from(xml.join(''))).removeAlpha().png({compressionLevel:9}).toBuffer();
   const dir='pages/r'+(r+1+3*round),file=dir+'/'+(t+1)+'.png';
   fs.mkdirSync(dir,{recursive:true});fs.writeFileSync(file,output);
   const raw=await sharp(output).raw().toBuffer();
   const pixelHash=crypto.createHash('sha256').update(raw).digest('hex');
   info.push({page:p+1,reader:r+1+3*round,order:t+1,size,step,w,h,file,pixelHash,sha256:crypto.createHash('sha256').update(output).digest('hex')});
 }
 fs.writeFileSync('layout.json',JSON.stringify(info,null,2)+'\n');
}
render().catch(e=>{console.error(e);process.exitCode=1});
