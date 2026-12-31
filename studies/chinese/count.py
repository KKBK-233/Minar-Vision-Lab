"""用 o200k_base 核对每页文字和匿名页号的输入长度，图像使用历史公式。"""
import json
from pathlib import Path
import tiktoken
base=Path(__file__).resolve().parent
enc=tiktoken.get_encoding('o200k_base')
docs=json.loads((base/'samples.json').read_text())
out=[]
for i,doc in enumerate(docs,1):
    row={'page':i}
    for typ in ('all','zh','mixed'):
        part=[r for r in doc if typ=='all' or r['type']==typ]
        row[typ]=len(enc.encode('\n'.join(r['body'] for r in part)))
        row[typ+'_numbered']=len(enc.encode('\n'.join(f"{r['id']:02d}|{r['body']}" for r in part)))
    out.append(row)
print(out)
(base/'text-tokens.json').write_text(json.dumps(out,indent=2)+'\n')
