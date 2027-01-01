// Node.js 22+；仅支持此批上游的 8 位索引图（无交错，每行滤镜为 0）。
const fs=require('node:fs'),path=require('node:path'),z=require('node:zlib')
const assert=require('node:assert/strict'), crypto=require('node:crypto')
const hash=b=>crypto.createHash('sha256').update(b).digest('hex')
function chunk(tag, b) {
  const buf=Buffer.alloc(b.length+12)
  buf.writeUInt32BE(b.length);buf.write(tag,4);b.copy(buf,8)
  buf.writeUInt32BE(z.crc32(buf.subarray(4,-4)),buf.length-4)
  return buf
}
function decode(src) {
  const blocks=[]
  let palette,head
  for(let i=8;i<src.length;){
    const n=src.readUInt32BE(i),typ=src.toString('ascii',i+4,i+8)
    const bytes=src.subarray(i+8,i+8+n)
    if(typ==='IHDR')head=Buffer.from(bytes)
    if(typ==='PLTE')palette=bytes
    if(typ==='IDAT')blocks.push(bytes)
    i+=n+12
  }
  assert.deepEqual([...head.subarray(8)],[8,3,0,0,0])
  const w=head.readUInt32BE(0),h=head.readUInt32BE(4),data=z.inflateSync(Buffer.concat(blocks))
  assert.equal(data.length,(w+1)*h);assert.equal(palette.length,90)
  const rows=Array.from({length:h},(_,j)=>{
    const k=j*(w+1);assert.equal(data[k],0)
    return data.subarray(k+1,k+1+w)
  })
  return {w,h,rows,palette,head}
}
// 28、29 为全角下划线；其余每组四阶，第一阶是底色。
const ink=b=>b<28 && b%4!==0
const rank=b=>!b?0:ink(b)?4:b===20?3:b>=28?1:2
function pack(src,kind) {
  const {w,h,rows,palette,head}=decode(src)
  assert.equal(h%16,0)
  const edges=[]
  for(let j=0;j<h;j+=16){
    const top=new Int8Array(w).fill(32),bot=new Int8Array(w).fill(-32)
    for(let y=0;y<16;y++) for(let x=0;x<w;x++) if(ink(rows[j+y][x])){
      top[x]=Math.min(y,top[x]);bot[x]=y
    }
    edges.push({top,bot})
  }
  const gaps=[],starts=[0]
  for(let j=1;j<edges.length;j++){
    let gap=13
    if(kind==='roomy'||kind==='fixed14')gap=kind==='roomy'?16:14
    else {
      const d=kind==='guard1'?1:0
      assert(['guard0','guard1'].includes(kind))
      for(let x=0;x<w;x++)for(let u=Math.max(0,x-d);u<=Math.min(x+d,w-1);u++)
        gap=Math.max(gap,edges[j-1].bot[x]-edges[j].top[u]+1+d)
    }
    assert(gap<=16)
    gaps.push(gap);starts.push(starts.at(-1)+gap)
  }
  const height=starts.at(-1)+16,pix=Buffer.alloc((w+1)*height)
  let marks=0,foreground=0
  for(const [j,t] of starts.entries())for(let y=0;y<16;y++)for(let x=0;x<w;x++){
    const b=rows[j*16+y][x],k=(t+y)*(w+1)+1+x
    if(!b)continue
    if(pix[k])marks++
    assert(!(ink(b)&&ink(pix[k])))
    if(rank(b)>rank(pix[k]))pix[k]=b
    if(ink(b))foreground++
  }
  head.writeUInt32BE(height,4)
  const png=kind==='roomy'?src:Buffer.concat([src.subarray(0,8),chunk('IHDR',head),chunk('PLTE',palette),chunk('IDAT',z.deflateSync(pix,{level:9})),chunk('IEND',Buffer.alloc(0))])
  const decoded=decode(png).rows
  for(const [j,t] of starts.entries())for(let y=0;y<16;y++)for(let x=0;x<w;x++){
    const b=rows[16*j+y][x]
    if(ink(b))assert.equal(decoded[t+y][x],b)
  }
  return {png,meta:{w,height,tiles:Math.ceil(w/32)*Math.ceil(height/32),gaps,foreground,marks,pixels:hash(Buffer.concat(decoded))}}
}
const codes={q:'roomy',t:'fixed14',m:'guard1',v:'guard0'}
const dir=path.resolve(process.argv[2]||path.join(__dirname,'inputs')),out=path.resolve(process.argv[3]||path.join(__dirname,'build'))
let manifest={}
for(const doc of ['code-1','code-2','commits-1','commits-2','chinese'])for(let i=0;i<2;i++){
  const f=doc+'.page'+i+'.png',src=fs.readFileSync(path.join(dir,f))
  manifest[f]={source:hash(src)}
  for(const [key,kind] of Object.entries(codes)){
    const {png,meta}=pack(src,kind)
    fs.mkdirSync(path.join(out,key),{recursive:true})
    fs.writeFileSync(path.join(out,key,f),png)
    manifest[f][key]=meta
  }
}
const golden=path.join(__dirname,'manifest.json')
if(fs.existsSync(golden))assert.deepEqual(JSON.parse(fs.readFileSync(golden)),manifest)
fs.writeFileSync(path.join(out,'manifest.json'),JSON.stringify(manifest,null,2)+'\n')
for(const [key,kind] of Object.entries(codes))
  console.log(kind,Object.values(manifest).reduce((a,b)=>a+b[key].tiles,0),'blocks')
