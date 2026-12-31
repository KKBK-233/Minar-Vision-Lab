"""Check the pinned Minar inputs and the local render files on disk."""
from prepare import *
from hashlib import sha1,sha256
from PIL import Image
def check():
    for file,sha in meta['files'].items():
        raw=(src/file).read_bytes()
        assert sha1(b'blob '+str(len(raw)).encode()+b'\x00'+raw).hexdigest()==sha
    for n in names:
        data=(src/(n+'.txt')).read_text()
        assert data.isascii()
        for i,s in enumerate(data.splitlines(),1):assert s.startswith(str(i)+'|')
    print(len(meta['files']),'pinned input files verified')
def fingerprints():
    d={}
    for label in 'ABCDE':
        folder=src if label=='A'else p/'out'/label
        for image in sorted(folder.glob('*.png')):
            with Image.open(image) as im:
                d[str(image.relative_to(p))]=[im.width,im.height,sha256(im.convert('RGB').tobytes()).hexdigest()]
    return d
if __name__=='__main__':
    check()
    stored=json.loads((p/'rgb.json').read_text())
    assert fingerprints()==stored
    print(len(stored),'RGB files verified')
