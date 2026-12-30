const fs=require('fs'),sharp=require('sharp'),glyph=require('./glyph.json'),key=require('./key.json')
async function run(){
const scores=[new Set(),new Set(),new Set()]
const examples={},samples=[]
let pixels=0,bad=0,matched=0
for(let who=0;who<3;who++){
 const {data,info}=await sharp('b'+(who+1)+'.png').raw().toBuffer({resolveWithObject:true})
 for(let [i,sm] of key.entries()){
  const x=18+(i%6)*111,y=60+Math.floor(i/6)*166,m=(sm.start+who)%3
  for(let r=0;r<4;r++){
   let mask=[Buffer.alloc(74*18),Buffer.alloc(74*18)]
   for(let j=0;j<18;j++)for(let k=0;k<74;k++){
    const start=((y+24+34*r+j)*info.width+x+k)*3,[R,G,B]=data.subarray(start,start+3)
    scores[m].add([R,G,B].join(','))
    if(m!==2)continue
    pixels++
    for(let [v,col] of [R,B].entries()){
     const coverage=Math.round(3*(col-G)/128)
     const pos=(v+r)%2,xx=k-pos*2,yy=j-pos*3
     mask[pos][j*74+k]=coverage
     const val=(xx>=0 && xx<72 && yy>=0 && yy<15) ? glyph[9][sm.rows[r][pos][Math.floor(xx/9)]][9*yy+xx%9] : 0
     if(coverage!==val)bad++
    }
   }
   if(m===2)for(let pos=0;pos<2;pos++){
    let found=''
    for(let c=0;c<8;c++){
     const options=Object.keys(glyph[9]).filter(char=>glyph[9][char].every((v,l)=>mask[pos][(Math.floor(l/9)+3*pos)*74+9*c+(l%9)+2*pos]===v))
     found+=options.length===1?options[0]:'?'
    }
    samples.push([i+1,r+1,pos,found,sm.rows[r][pos]])
    if(found===sm.rows[r][pos])matched++
   }
  }
 }
}
console.log('Distinct RGB in A B C:',scores.map(s=>s.size),'C pixels',pixels,'layer mismatches',bad,'C exact strings',matched,'/',samples.length)
fs.writeFileSync('decode.csv','block,pair,position,decoded,truth\n'+samples.map(row=>row.join(',')).join('\n')+'\n')
}
run()
