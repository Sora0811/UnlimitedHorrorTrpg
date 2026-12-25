import io,glob,os
for p in glob.glob('work/rules-research/_skillfix_s3/orig/*.json'):
    b=open(p,'rb').read()
    print(os.path.basename(p), 'CRLF',b.count(b'\r\n'),'LF',b.count(b'\n'),'ends',repr(b[-3:]))
for p in gl.b if False else glob.glob('data/title/title_*.json'):
    if os.path.basename(p) in ['title_哈迪倫暗殺術.json','title_二天一流.json','title_老惡棍.json','title_華山劍派.json','title_預言之子.json']:
        b=open(p,'rb').read(); print('NEW',os.path.basename(p),'CRLF',b.count(b'\r\n'),'LF',b.count(b'\n'),'ends',repr(b[-3:]))
