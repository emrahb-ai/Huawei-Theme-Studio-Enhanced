#!/usr/bin/env python3
"""Read-only HWT v2 layout wire inspection; standard library only. No firmware changes."""
import argparse, io, json, struct, zipfile, hashlib, re, xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter

def wire(b):
    i=0; fields=[]
    def varint():
        nonlocal i
        v=0
        for shift in range(0,70,7):
            if i>=len(b): raise ValueError('Truncated varint')
            t=b[i]; i+=1; v|=(t&127)<<shift
            if t<128: return v
        raise ValueError('Invalid varint')
    while i<len(b):
        key=varint(); n,w=key>>3,key&7
        if not n: raise ValueError('Invalid field')
        if w==0: v=varint()
        elif w in (1,2,5):
            size=varint() if w==2 else (8 if w==1 else 4)
            if i+size>len(b): raise ValueError('Truncated field')
            v=b[i:i+size]; i+=size
        else: raise ValueError('Unsupported wire type')
        fields.append((n,w,v))
    return fields

def values(fields,n,w=None): return [v for k,t,v in fields if k==n and (w is None or w==t)]
def one(fields,n,w=None):
    a=values(fields,n,w); return a[0] if a else None

def signed(v): return v-(1<<64) if v is not None and v>=1<<63 else v

def ids(f,n): return [v.decode('ascii') for v in values(f,n,2)]
def coords(f,n):
    v=one(f,n,2)
    return [signed(x) for _,w,x in wire(v) if w==0] if v is not None else None

def walk(fields,path='root',depth=0):
    if depth>32:return
    yield path,fields
    for i,(n,w,v) in enumerate(fields):
        if w==2 and v:
            try: child=wire(v)
            except ValueError:continue
            yield from walk(child,f'{path}/{n}[{i}]',depth+1)

def inspect(path):
    with zipfile.ZipFile(path) as z:
        if z.testzip():raise ValueError('Outer CRC failure')
        raw=z.read('com.huawei.watchface')
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        if z.testzip():raise ValueError('Inner CRC failure')
        b=z.read('watchface.bin'); xml=z.read('watchface/watch_face_config.xml'); info=z.read('watchface/watch_face_info.xml')
        png={Path(n).name:z.read(n) for n in z.namelist() if n.startswith('watchface/res/') and n.lower().endswith('.png')}
    version,layout_len,table_len,body_len=struct.unpack_from('<HHII',b)
    if version!=2 or table_len%8 or 16+layout_len+table_len>len(b):raise ValueError('Unsupported binary header')
    layout=b[16:16+layout_len]; table=b[16+layout_len:16+layout_len+table_len]
    root=ET.fromstring(xml); decoded=wire(layout); arcs=[]; combined=[]; selected=[]
    for p,f in walk(decoded):
        idx=one(f,1,0); kind=one(f,2,0)
        if idx is None:continue
        if kind==7 and one(f,10,2) is not None:
            a=wire(one(f,10,2)); arcs.append(dict(path=p,index=idx,resources=ids(a,1),rect=coords(a,2),center=coords(a,3),radius=one(a,4,0),line_width=one(a,5,0),start_angle=signed(one(a,6,0)),end_angle=signed(one(a,7,0)),value_type=one(a,8,0),center_relative=coords(a,10),rect_relative=coords(a,11),field13=one(a,13,0)))
        if kind==3 and one(f,6,2) is not None:
            a=wire(one(f,6,2)); combined.append(dict(path=p,index=idx,digits=ids(a,1),defaults=ids(a,2),position=coords(a,3),value_type=one(a,5,0),sign=ids(a,6),position_relative=coords(a,10),float_data=one(a,11,0),decimal_point=ids(a,12),unit_enabled=one(a,16,0),units=ids(a,17)))
        if kind==2 and one(f,5,2) is not None:
            a=wire(one(f,5,2)); selected.append(dict(path=p,index=idx,resources=ids(a,1),position=coords(a,2),value_type=one(a,3,0),position_relative=coords(a,5)))
    def check(entries,typ):
        layers=[l for l in root.iter('layer') if l.get('draw_type')==typ]
        def key(l):
            res=l.get('res_active',l.get('res_name','')); ids0=tuple(re.findall(r'A100_(\d+)\.png',res)); return (int(l.get('value_type','-1')),ids0)
        bkeys=Counter((a['value_type'],tuple(a.get('digits',a.get('resources',[])))) for a in entries)
        xkeys=Counter(key(l) for l in layers)
        return dict(xml_count=len(layers),binary_count=len(entries),resource_and_value_multisets_match=xkeys==bkeys,only_xml=[str(k) for k in (xkeys-bkeys).elements()],only_binary=[str(k) for k in (bkeys-xkeys).elements()])
    report=dict(source=Path(path).name,sha256=hashlib.sha256(b).hexdigest(),header=dict(version=version,bin_bytes=len(b),layout_bytes=layout_len,resource_table_bytes=table_len,resource_table_count=table_len//8,declared_body_bytes=body_len),xml_layer_counts=dict(Counter(l.get('draw_type') for l in root.iter('layer'))),png_count=len(png),png_dimensions={n:list(struct.unpack_from('>II',d,16)) for n,d in png.items()},checks={k:check(v,k) for k,v in [('arc_res',arcs),('combined_res',combined),('selected_res',selected)]},arc=arcs,combined=combined,selected=selected,table_pairs=[list(struct.unpack_from('<II',table,i)) for i in range(0,len(table),8)],notes=['Wire field meanings inferred by comparison with source XML, not an official schema.','No editor import schema or image payload decoder is asserted.'])
    return report,xml,info,layout

def main():
    p=argparse.ArgumentParser();p.add_argument('hwt');p.add_argument('--out');a=p.parse_args();r,x,i,l=inspect(a.hwt); out=Path(a.out) if a.out else Path(a.hwt).with_suffix('').with_name(Path(a.hwt).stem+'_BinaryAnalysis');out.mkdir(parents=True,exist_ok=True)
    (out/'report.json').write_text(json.dumps(r,indent=2,ensure_ascii=False),encoding='utf-8');(out/'original_config.xml').write_bytes(x);(out/'original_info.xml').write_bytes(i);(out/'layout.protobuf').write_bytes(l);print(out);print(json.dumps(r['checks'],indent=2))
if __name__=='__main__':main()
