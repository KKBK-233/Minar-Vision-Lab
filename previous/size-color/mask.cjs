const fs=require('fs'),glyph=require('./glyph.json'),keys=require('./g1.json')
for(let w of [8,9]){
 let count=[0,0],hide=[0,0],deep=[0,0],cover=[0,0]
 for(let b of keys)for(let [n,pair]of b.rows.entries()){
 const layers=[{},{}]
 for(let j=0;j<2;j++)for(let k=0;k<8;k++)glyph[w][pair[j][k]].forEach((z,i)=>{
  if(z)layers[(j+n)%2][k*w+i%w+2*j+100*(Math.floor(i/w)+3*j)]=z
 })
 for(let j of [0,1])for(let [xy,z] of Object.entries(layers[j])){
  count[j]++
  if(layers[1-j][xy]===3)hide[j]++
  if(z>=2){
    deep[j]++
    if(layers[1-j][xy]>=2)cover[j]++
  }
 }
 }
 console.log(w,'blue ink hidden by fully black',hide[1],count[1],hide[1]/count[1],'blue dark overlap',cover[1],deep[1],cover[1]/deep[1])
}
