const fs=require('fs'),rand=require('crypto').randomInt,{Canvas,abc}=require('./render.cjs')
function shuffle(a){a=[...a];for(let i=a.length-1;i>0;i--){let j=rand(i+1);[a[i],a[j]]=[a[j],a[i]]}return a}
function rows(){const [a,b]=[0,1].map(()=>shuffle(abc).join('').slice(0,32).match(/.{8}/g));return a.map((x,i)=>[x,b[i]])}
function save(id,blocks,cv){
 fs.mkdirSync('generated',{recursive:true})
 fs.writeFileSync('generated/'+id+'.json',JSON.stringify(blocks))
 return cv.write('generated/'+id+'.png')
}
async function legends(){
 for(let j=0;j<3;j++){
 let t=Array.from({length:12},rows)
 for(let i=0;i<3;i++){
 let level=(i+j)%3,cv=Canvas(687,538);cv.header();cv.guide(19,408,level)
 let blocks=t.map((u,k)=>{
 let x=18+(k%6)*111,y=60+Math.floor(k/6)*166;cv.label(k,x,y);cv.pile(x,y+24,u)
 return {id:'L'+j+'_'+k,cond:['base','legend','examples'][level],rows:u,dx:2,dy:3,pitch:34}
 })
 await save('L'+(i+1)+(j+1),blocks,cv)
 }
 }
}
if(require.main===module)legends()
module.exports={shuffle,rows,save}
