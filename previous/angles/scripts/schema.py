import re
fields='n time host path id code ms size'.split()
template='{n} {time} host={host} GET {path} id={id} code={code} t={ms}ms size={size}'
def extract(s):
 m=re.fullmatch(r'(\d{3}) (\d\d:\d\d:\d\d) host=([a-z]{3}-\d\d) GET (/v\d/[a-z]{4}/\d\d) id=([0-9a-zA-Z]{8}) code=(\d{3}) t=(\d{3})ms size=(\d{4})',s)
 assert m,s
 return ' '.join(m.groups())
def restore(s):
 data=s.split();assert len(data)==len(fields)
 return template.format(**dict(zip(fields,data)))
