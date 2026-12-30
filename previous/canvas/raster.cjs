const sharp=require('sharp'),assert=require('node:assert/strict'),{paint}=require('./paint.cjs')
function render(p,j){
 const buf=paint(p,j),{w,h,top,left,bh,edge}=j
 const out=Buffer.alloc(3*w*h,edge==='gray'?228:255)
 for(let y=0;y<bh;y++)buf.copy(out,((y+top)*w+left)*3,y*364*3,(y+1)*364*3)
 assert(buf.subarray(bh*364*3).every(a=>a===255))
 if(edge==='corners'){
  for(let x of [0,w-4]) for(let y of [0,h-4])for(let i=0;i<4;i++){
   const k=((y+i)*w+x)*3
   assert(out.subarray(k,k+12).every(v=>v===255))
   out.fill(0,k,k+12)
  }
 }
 return out
}
module.exports={render}
if(require.main===module)(async()=>{
 let list=require('./'+process.argv[2]+'.json')
 for(let j of list){
 const data=render(require('./'+j.source+'.json'),j),file=j.name+'.png'
 if(!process.argv.includes('--verify'))await sharp(data,{raw:{width:j.w,height:j.h,channels:3}}).png().toFile(file)
 assert((await sharp(file).raw().toBuffer()).equals(data))
 }
 console.log(list.length,'PNG')
})()
