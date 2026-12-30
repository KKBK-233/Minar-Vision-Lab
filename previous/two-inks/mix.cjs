const groups=['000000','800000','800000'],navy=[0,0,128],red=[128,0,0],black=[0,0,0]
function mix(m,first,second){
 const a=first/3,b=second/3,paper=255*(1-a)*(1-b)
 if(m===2)return [Math.round(paper+128*a),Math.round(paper),Math.round(paper+128*b)]
 return (m?red:black).map((v,k)=>Math.min(255-Math.round((255-v)*a),255-Math.round((255-navy[k])*b)))
}
