// 对单层直读版比较上游原始 grade 和本地的逐行结果。仅提取固定的判分函数，不运行 CLI。
const fs=require('node:fs'),assert=require('node:assert/strict'),path=require('node:path'),vm=require('node:vm')
const dir=path.join(__dirname,'source')
const file=fs.readFileSync(path.join(dir,'run.mjs'),'utf8')
const block=file.slice(file.indexOf('export const QUESTIONS'),file.indexOf('export function question')).replaceAll('export ','')
const {grade,QUESTIONS}=vm.runInNewContext(block+'\n;({grade,QUESTIONS})',{readFileSync:fs.readFileSync,dir,join:path.join})
const names=Object.keys(QUESTIONS).filter(n=>!['code-2','chinese'].includes(n))
const params=JSON.parse(fs.readFileSync(path.join(__dirname,'pin.json')))
for(const n of names) assert.equal(JSON.stringify(QUESTIONS[n]),JSON.stringify(params.questions[n]))
for(const tag of ['A','B','C','D']){
 let right=0
 for(let i=0;i<3;i++){
  const answers=fs.readFileSync(path.join(__dirname,'answers',tag+(i+1)+'.jsonl'),'utf8').trimEnd().split(/\r?\n/)
  assert.equal(answers.length,3)
  for(let k=0;k<3;k++)right+=grade(names[(i+k)%3],answers[k]).right
 }
 const score=fs.readFileSync(path.join(__dirname,'scores.csv'),'utf8').split(/\r?\n/).find(s=>s.startsWith(tag+',all,'))
 assert.equal(+score.split(',')[3],right)
 console.log(tag,right,'/54')
}
