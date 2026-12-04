#!/usr/bin/env python3
"""Experimental local Theme Studio 20.310.0 sleep decimal patch; no executable or firmware patch."""
import argparse, hashlib, json, os, struct, sys
from pathlib import Path
from sleep_profile_v1 import build, ORIGINAL_SHA
ROOT=Path(__file__).resolve().parent
RULES=json.loads((ROOT/'patch_rules.json').read_text(encoding='utf-8'))
SUFFIX='.sleep-decimal-v2.bak'
def sha(b): return hashlib.sha256(b).hexdigest()
def dump(d): return (json.dumps(d,ensure_ascii=False,indent=2)+'\n').encode('utf-8')
def parse_asar(b):
    if len(b)<16 or struct.unpack_from('<I',b,0)[0]!=4: raise ValueError('Invalid ASAR header')
    size=struct.unpack_from('<I',b,4)[0]
    n=struct.unpack_from('<I',b,12)[0]
    base=8+size
    if 16+n>base or base>len(b): raise ValueError('Invalid ASAR lengths')
    return json.loads(b[16:16+n]),base
def asar_member(b,h,base,name):
    x=h['files'][name]; a=base+int(x['offset']); end=a+x['size']
    if end>len(b): raise ValueError('Truncated '+name)
    return b[a:end]
def patch_asar(b):
    if sha(b)!=RULES['asar_sha256']: raise ValueError('Unexpected original app.asar SHA-256')
    h,base=parse_asar(b); data=b[base:]; extra=[]
    for name in ('main.js','renderer.js'):
        x=h['files'][name]
        if x.get('integrity') or x.get('unpacked'): raise ValueError('Unsupported archive metadata')
        s=asar_member(b,h,base,name).decode('utf-8')
        for old,new in RULES[name]:
            if s.count(old)!=1: raise ValueError('Patch anchor mismatch: '+name)
            s=s.replace(old,new,1)
        encoded=s.encode('utf-8')
        x['offset']=str(len(data)+sum(map(len,extra)));x['size']=len(encoded)
        extra.append(encoded)
    raw=json.dumps(h,ensure_ascii=False,separators=(',',':')).encode('utf-8')
    pad=(-len(raw))%4
    inner=struct.pack('<I',len(raw))+raw+b'\0'*pad
    header=struct.pack('<I',len(inner))+inner
    result=struct.pack('<II',4,len(header))+header+data+b''.join(extra)
    h2,b2=parse_asar(result)
    for name,encoded in zip(('main.js','renderer.js'),extra):
        if asar_member(result,h2,b2,name)!=encoded: raise ValueError('ASAR round-trip failure')
    return result
def patch_mapping(b):
    if sha(b)!=RULES['mapping_sha256']: raise ValueError('Unexpected layer mapping SHA-256')
    d=json.loads(b.decode('utf-8-sig')); c=d['Galileo']['combined_res']
    c.update({
      'float_data':{'name':'floatData'},
      'unit_icon':{'name':'unitIcon'},
      'res_decimal_point':{'name':'resNameDecimalPoint','operation':'parseResName','isOriginalName':True},
      'res_unit_icon':{'name':'resNameUnitIcon','operation':'parseOrderedResName','isOriginalName':True}
    })
    return dump(d)
def patch_profile(b):
    d=json.loads(b.decode('utf-8-sig'))
    v=next(x for x in d['constraint']['valueTypes'] if x['enum']==357)
    v['value'].update({'minNum':0,'maxNum':24,'step':0.1,'default':7.3})
    v['label_en']='Sleep Duration (experimental decimal)'
    return dump(d)
def locate(arg):
    p=Path(arg).expanduser().resolve()
    if p.is_file(): p=p.parent
    for r in (p,p/'resources',p.parent,p.parent.parent):
        a=r/'app.asar'
        for t in (r/'resources'/'watchface-template',r/'watchface-template'):
            s=t/'smart-watch-spec-1.0.json'; m=t/'watch-layer-mapping.json'
            if a.is_file() and s.is_file() and m.is_file(): return a,s,m
    raise ValueError('Select the installed Theme Studio folder containing resources/app.asar.')
def replace(p,b):
    tmp=p.with_name(p.name+'.sleep-decimal-v2.tmp')
    try:
        with tmp.open('xb') as f:
            f.write(b);f.flush();os.fsync(f.fileno())
        os.replace(tmp,p)
    finally:
        if tmp.exists(): tmp.unlink()
def run(arg, mode):
    paths=locate(arg); current=[x.read_bytes() for x in paths]
    backs=[x.with_name(x.name+SUFFIX) for x in paths]
    originals=[b.read_bytes() if b.exists() else c for b,c in zip(backs,current)]
    a,s,m=originals
    # V1 original backup must be exact; verify full V1 profile before advancing.
    v1back=paths[1].with_name(paths[1].name+'.sleep-original.bak')
    if not v1back.is_file(): raise ValueError('First install the V1 Sleep_Enable patch (original backup required).')
    original_spec=v1back.read_bytes()
    if sha(original_spec)!=ORIGINAL_SHA or s!=build(original_spec,False):
        raise ValueError('V1 full profile not recognized. No changes made.')
    desired=[patch_asar(a),patch_profile(s),patch_mapping(m)]
    for path,c,old,new in zip(paths,current,originals,desired):
        if c!=old and c!=new: raise ValueError('Unexpected modified file: '+str(path))
    if mode=='check':
        print('Compatible files: all 3 SHA-256 checks passed.')
        print('State:', 'V2' if current==desired else 'V1 or interrupted V2')
        return
    if mode=='restore' and not all(x.is_file() for x in backs):
        raise ValueError('V2 backups missing; nothing restored.')
    if mode=='apply':
        for path,b,old in zip(paths,backs,originals):
            if not b.exists():
                with b.open('xb') as f: f.write(old);f.flush();os.fsync(f.fileno())
    target=desired if mode=='apply' else originals
    changed=[]
    try:
        for path,c,new in zip(paths,current,target):
            if c!=new:
                replace(path,new);changed.append(path)
        for path,new in zip(paths,target):
            if sha(path.read_bytes())!=sha(new): raise ValueError('Verification failed: '+str(path))
    except Exception:
        for path,c in zip(paths,current):
            if path in changed: replace(path,c)
        raise
    print('V2 applied (experimental)' if mode=='apply' else 'Restored V1 state')
    for path,b in zip(paths,backs): print(path, '\n backup:',b)
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('path',nargs='?');ap.add_argument('--mode',choices=['apply','check','restore'],default='apply')
    a=ap.parse_args();path=a.path
    if not path:
        from tkinter import Tk,filedialog
        w=Tk();w.withdraw();path=filedialog.askdirectory(title='Select installed Theme Studio folder');w.destroy()
        if not path:return 0
    try: run(path,a.mode)
    except Exception as exc: print('ERROR:',exc,file=sys.stderr);return 1
    return 0
if __name__=='__main__':sys.exit(main())
