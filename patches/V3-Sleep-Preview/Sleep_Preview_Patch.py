#!/usr/bin/env python3
"""Sleep simulation panel patch V3, requires exact V2. Local editor only."""
import argparse, hashlib, json, os, struct, sys, tempfile
from pathlib import Path

RULES=json.loads(Path(__file__).with_name('rules.json').read_text(encoding='utf-8'))
SUFFIX='.sleep-preview-v3.bak'
def sha(data): return hashlib.sha256(data).hexdigest()
def parse(b):
    if len(b)<16 or struct.unpack_from('<I',b)[0]!=4: raise ValueError('Invalid ASAR')
    size=struct.unpack_from('<I',b,4)[0]; n=struct.unpack_from('<I',b,12)[0]; base=8+size
    if 16+n>base or base>len(b): raise ValueError('Invalid ASAR lengths')
    return json.loads(b[16:16+n]),base
def member(b,h,base,name):
    x=h['files'][name]; start=base+int(x['offset']); end=start+x['size']
    if end>len(b): raise ValueError('Invalid member: '+name)
    return b[start:end]
def edit_bundle(s):
    marker=RULES['module']
    if s.count(marker)!=1: raise ValueError('Smart simulation module not found uniquely')
    start=s.index(marker)+len(marker); end=s.index("')}",start)
    d=json.loads(s[start:end])
    assert not any(x['id']=='SLEEP' for x in d['HEALTH']), 'Sleep already exists'
    d['HEALTH'].append(RULES['group'])
    payload=json.dumps(d,ensure_ascii=False,separators=(',',':'))
    if "'" in payload or "\\" in payload: raise ValueError('Unexpected escaping in module')
    return s[:start]+payload+s[end:]
def build(b):
    if sha(b)!=RULES['v2_sha256']: raise ValueError('Expected exact V2 app.asar, no files changed')
    h,base=parse(b); name='6.bundle.js'; x=h['files'][name]
    if x.get('integrity') or x.get('unpacked'): raise ValueError('Unsupported member metadata')
    edited=edit_bundle(member(b,h,base,name).decode('utf-8')).encode('utf-8')
    x['offset']=str(len(b)-base); x['size']=len(edited)
    raw=json.dumps(h,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    inner=struct.pack('<I',len(raw))+raw+b'\0'*((-len(raw))%4)
    header=struct.pack('<I',len(inner))+inner
    result=struct.pack('<II',4,len(header))+header+b[base:]+edited
    h2,b2=parse(result)
    if member(result,h2,b2,name)!=edited: raise ValueError('ASAR roundtrip failed')
    for n in ('main.js','renderer.js'):
        if member(b,h,base,n)!=member(result,h2,b2,n): raise ValueError('V2 changes lost')
    return result
def locate(arg):
    p=Path(arg).expanduser().resolve()
    if p.is_file(): p=p.parent
    for r in (p,p/'resources',p.parent,p.parent.parent):
        a=r/'app.asar'
        for t in (r/'resources'/'watchface-template',r/'watchface-template'):
            s=t/'smart-watch-spec-1.0.json'; m=t/'watch-layer-mapping.json'
            if a.is_file() and s.is_file() and m.is_file(): return a,s,m
    raise ValueError('Select installed Theme Studio folder')
def replace(p,data):
    # unique temp file; failure leaves original untouched
    fd,tmp=tempfile.mkstemp(prefix=p.name+'.sleep-preview-v3-',suffix='.tmp',dir=p.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(data);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def run(arg,mode):
    a,s,m=locate(arg)
    cur=a.read_bytes(); backup=a.with_name(a.name+SUFFIX)
    if not backup.exists() and mode=='restore': raise ValueError('V3 backup missing; nothing restored')
    old=backup.read_bytes() if backup.exists() else cur
    new=build(old)
    if cur not in (old,new): raise ValueError('Unexpected current app.asar; nothing changed')
    if mode!='restore':
        if sha(s.read_bytes())!=RULES['v2_profile_sha256'] or sha(m.read_bytes())!=RULES['v2_mapping_sha256']:
            raise ValueError('V2 profile/mapping mismatch; complete V2 installation first')
    print('Current state:', 'V3' if cur==new else 'V2')
    if mode=='check': print('Compatible. No files changed.'); return
    if mode=='apply' and not backup.exists():
        with backup.open('xb') as f: f.write(old); f.flush();os.fsync(f.fileno())
    dest=new if mode=='apply' else old
    if cur!=dest:
        try: replace(a,dest)
        except PermissionError: raise PermissionError('Close Theme Studio completely; app.asar is locked or access denied.')
    if sha(a.read_bytes())!=sha(dest): raise ValueError('Verification failed; backup retained')
    print('V3 applied; restart Theme Studio' if mode=='apply' else 'V2 restored')
    print('Backup:',backup)
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('path',nargs='?')
    parser.add_argument('--mode',choices=['apply','check','restore'],default='apply')
    args=parser.parse_args()
    try:
        path=args.path
        if not path:
            from tkinter import Tk,filedialog
            w=Tk();w.withdraw();path=filedialog.askdirectory(title='Select Theme Studio installation');w.destroy()
        if not path:return 0
        run(path,args.mode)
    except Exception as e:
        print('ERROR:',e,file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())
