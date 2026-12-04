#!/usr/bin/env python3
"""Theme Studio 11.0.20.310 / HWHD09 profile expansion. Requires V2 profile (V3/V4 remain intact)."""
import argparse, copy, hashlib, json, os, sys, tempfile
from pathlib import Path

MANIFEST=json.loads(Path(__file__).with_name("manifest.json").read_text(encoding="utf-8"))
NAME="smart-watch-spec-1.0.json"
BACKUP=".advanced-v5.bak"
STATE=".advanced-v5.state.json"
def sha(b): return hashlib.sha256(b).hexdigest()
def load(b): return json.loads(b.decode("utf-8-sig"))
def dump(d): return (json.dumps(d,ensure_ascii=False,indent=2)+"\n").encode("utf-8")
def locate(arg):
    p=Path(arg).expanduser().resolve()
    if p.is_file() and p.name==NAME: return p
    hits=[x for x in (p/NAME,p/"watchface-template"/NAME,p/"resources"/"watchface-template"/NAME,p/"resources"/"resources"/"watchface-template"/NAME) if x.is_file()]
    if len(hits)!=1: raise ValueError("Select Theme Studio installation or exact Smart JSON.")
    return hits[0]
def donor_profiles(path):
    ds={}
    for name,expected in MANIFEST["donor_sha256"].items():
        b=(path.parent/(name+"-watch-spec-1.0.json")).read_bytes()
        if sha(b)!=expected: raise ValueError("Unexpected donor profile: "+name)
        ds[name]=load(b)["constraint"]
    return ds
def add_list(node,key,values):
    old=node.get(key)
    if old is None: old=[]
    if not isinstance(old,list): raise ValueError("Invalid field: "+key)
    node[key]=list(old)
    for value in values:
        if value not in node[key]: node[key].append(value)
def build(original,ds,experimental=True):
    if sha(original)!=MANIFEST["v2_profile_sha256"]:
        raise ValueError("Expected exact Sleep Decimal V2 profile (V3/V4 do not change profile). No changes made.")
    obj=load(original); c=obj["constraint"]
    if obj["watchVersion"]["type"]!="Smart" or "HWHD09" not in c["general"]: raise ValueError("Wrong profile.")
    values={x["enum"]:x for x in c["valueTypes"]}
    categories={x["id"]:x for x in c["dataTypes"]}
    draws={x["id"]:x for x in c["drawTypes"]}
    report=[]
    for code in MANIFEST["codes"]:
        donors=[(n,d,next(x for x in d["valueTypes"] if x["enum"]==code)) for n,d in ds.items() if any(x["enum"]==code for x in d["valueTypes"])]
        if not donors: raise ValueError("No donor for "+str(code))
        n,_,v=donors[0]
        if code in values:
            if values[code]["id"]!=v["id"]: raise ValueError("Conflicting existing ID: "+str(code))
        else:
            if any(x["id"]==v["id"] for x in c["valueTypes"]): raise ValueError("Conflicting name: "+v["id"])
            c["valueTypes"].append(copy.deepcopy(v)); values[code]=c["valueTypes"][-1]
        cat=set()
        links=set()
        for dn,dc,dv in donors:
            cat.update(x["id"] for x in dc["dataTypes"] if code in (x.get("valueTypes") or []))
            links.update(x["id"] for x in dc["drawTypes"] if code in (x.get("valueTypes") or []))
        # PM2.5 has no category link in donor; group explicitly identifies category.
        if not cat: cat.add(v["group"].split("/")[-1])
        guessed=[]
        if not links and experimental:
            guessed=MANIFEST["inferred_draw_links"].get(str(code),[])
            links.update(guessed)
        if not cat.issubset(categories) or not links.issubset(draws):
            raise ValueError("Unknown category/draw type: "+str(code))
        for cid in sorted(cat):
            add_list(categories[cid],"valueTypes",[code])
            add_list(categories[cid],"drawTypes",sorted(links))
        for lid in sorted(links):
            add_list(draws[lid],"valueTypes",[code])
        report.append({"code":code,"label":values[code]["label_en"],"donors":[x[0] for x in donors],"categories":sorted(cat),"draw_types":sorted(links),"experimental_draw_links":guessed,"already_present":code in {x["enum"] for x in load(original)["constraint"]["valueTypes"]}})
    assert len(c["valueTypes"])==len({x["enum"] for x in c["valueTypes"]})
    old=load(original)
    for key in c:
        if key not in ("valueTypes","dataTypes","drawTypes") and c[key]!=old["constraint"][key]: raise ValueError("Unexpected change: "+key)
    for code0,v0 in {x["enum"]:x for x in old["constraint"]["valueTypes"]}.items():
        assert values[code0]==v0
    return dump(obj),report
def replace(path,data):
    fd,tmp=tempfile.mkstemp(prefix=path.name+".",suffix=".tmp",dir=path.parent)
    try:
        with os.fdopen(fd,"wb") as f: f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
def run(arg,mode,experimental=True):
    path=locate(arg); backup=path.with_name(path.name+BACKUP); state=path.with_name(path.name+STATE)
    current=path.read_bytes()
    old=backup.read_bytes() if backup.exists() else current
    if sha(old)!=MANIFEST["v2_profile_sha256"]: raise ValueError("Unexpected original/V2 backup hash. Nothing changed.")
    ds=donor_profiles(path)
    full,full_report=build(old,ds,True); conservative,cons_report=build(old,ds,False)
    if current not in (old,full,conservative): raise ValueError("Unexpected modified Smart profile. Nothing changed.")
    desired,report=(full,full_report) if experimental else (conservative,cons_report)
    if mode=="check":
        print("OK: version-specific profile and all donor hashes verified.")
        print("State:", "V4/V2 profile" if current==old else ("V5 full" if current==full else "V5 conservative"))
        for r in report: print(r["code"],r["label"]," | ",",".join(r["draw_types"]) or "no layer mapping", " [experimental]" if r["experimental_draw_links"] else "")
        return report
    if mode=="restore":
        if current!=old: replace(path,old)
        if path.read_bytes()!=old: raise RuntimeError("Restore verification failed")
        print("RESTORED: V2 profile; V3/V4 app.asar untouched.")
        return report
    if not backup.exists():
        with backup.open("xb") as f: f.write(old); f.flush(); os.fsync(f.fileno())
    if current!=desired: replace(path,desired)
    if path.read_bytes()!=desired: raise RuntimeError("Patch verification failed")
    replace(state,dump({"original_sha256":sha(old),"patched_sha256":sha(desired),"experimental":experimental,"features":report,"notes":"Profile only. No new preview controls, no device tests; no app.asar modifications."}))
    print("PATCHED:",path)
    print("BACKUP:",backup)
    print("REPORT:",state)
    print("Restart Theme Studio. New data/layer options are experimental until Preview/export/device verified.")
    return report
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path",help="Theme Studio installation folder or Smart JSON")
    ap.add_argument("--mode",choices=["check","apply","restore"],default="check")
    ap.add_argument("--conservative",action="store_true",help="Do not infer absent donor draw-type associations.")
    a=ap.parse_args()
    try: run(a.path,a.mode,not a.conservative)
    except Exception as e: print("ERROR:",e,file=sys.stderr); return 1
    return 0
if __name__=="__main__": sys.exit(main())
