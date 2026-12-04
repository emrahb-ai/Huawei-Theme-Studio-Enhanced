#!/usr/bin/env python3
"""Reversible experimental sleep profile patch for Theme Studio 11.0.20.310."""
import argparse
import copy
import hashlib
import json
import os
import sys
from pathlib import Path

NAME = "smart-watch-spec-1.0.json"
ORIGINAL_SHA = "2e19589acfd87603de6ff07a1e0d99244f3a227f38d2cf6044a11859daad5fcc"
RATIO = {"id":"SLEEP_BAR","enum":143,"label_cn":"睡眠比例","label_en":"Sleep Ratio",
         "vmask":1,"group":"HEALTH/APP_DATA_TYPE_SLEEP","type":"Ratio",
         "value":{"minNum":0,"maxNum":100,"step":0.01,"unit":"%"}}
# Experimental UI declaration, not a manufacturer-supplied definition.
DURATION = {"id":"DATA_SLEEP_DURATION_EXPERIMENTAL","enum":357,
            "label_cn":"睡眠时长（实验）","label_en":"Sleep Duration (experimental)",
            "vmask":1,"group":"HEALTH/APP_DATA_TYPE_SLEEP","type":"Raw",
            "value":{"minNum":0,"maxNum":24,"default":7}}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def locate(path):
    p = Path(path).expanduser().resolve()
    if p.is_file() and p.name == NAME:
        return p
    candidates = [p/NAME, p/"watchface-template"/NAME,
                  p/"resources"/"watchface-template"/NAME,
                  p/"resources"/"resources"/"watchface-template"/NAME]
    found = [x for x in candidates if x.is_file()]
    if len(found) != 1:
        raise ValueError("Select the exact smart-watch-spec-1.0.json file.")
    return found[0]

def build(original, ratio_only=False):
    if sha(original) != ORIGINAL_SHA:
        raise ValueError("Unexpected original SHA-256. No changes made.")
    model = json.loads(original.decode("utf-8-sig"))
    c = model["constraint"]
    if model["watchVersion"]["type"] != "Smart" or "HWHD09" not in c["general"]:
        raise ValueError("Wrong device profile.")
    sleep = next(x for x in c["dataTypes"] if x["enum"] == 25)
    arc = next(x for x in c["drawTypes"] if x["id"] == "arcRes")
    combined = next(x for x in c["drawTypes"] if x["id"] == "combinedRes")
    if any(x["enum"] in (143,357) for x in c["valueTypes"]):
        raise ValueError("Sleep definitions already exist.")
    c["valueTypes"].append(copy.deepcopy(RATIO))
    sleep["drawTypes"] = ["singleRes","arcRes"]
    sleep["valueTypes"] = [143]
    arc["valueTypes"].append(143)
    if not ratio_only:
        c["valueTypes"].append(copy.deepcopy(DURATION))
        sleep["drawTypes"].append("combinedRes")
        sleep["valueTypes"].append(357)
        combined["valueTypes"].append(357)
    return (json.dumps(model, ensure_ascii=False, indent=2)+"\n").encode("utf-8")

def atomic_replace(path, data):
    tmp = path.with_name(path.name+".sleep-patch.tmp")
    with tmp.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    try:
        os.replace(tmp,path)
    finally:
        if tmp.exists():
            tmp.unlink()

def run(path, mode):
    target = locate(path)
    backup = target.with_name(target.name+".sleep-original.bak")
    current = target.read_bytes()
    if backup.exists():
        original = backup.read_bytes()
        if sha(original) != ORIGINAL_SHA:
            raise ValueError("Unexpected backup; no changes made.")
    else:
        original = current
    ratio_patch = build(original, True)
    full_patch = build(original, False)
    if current not in (original,ratio_patch,full_patch):
        raise ValueError("Profile has other changes; no changes made.")
    if mode == "restore":
        if not backup.exists():
            print("Original already present; no backup needed.")
            return
        atomic_replace(target, original)
        assert target.read_bytes() == original
        print("RESTORED:",target)
        print("Backup retained:",backup)
        return
    if not backup.exists():
        with backup.open("xb") as f:
            f.write(original)
    desired = ratio_patch if mode == "ratio" else full_patch
    if current != desired:
        atomic_replace(target, desired)
    assert target.read_bytes() == desired
    print("PATCHED:",target)
    print("Backup:",backup)
    print("Enabled: Sleep Ratio 143")
    if mode == "both":
        print("Enabled: Sleep Duration 357 (experimental integer preview only)")
    print("SHA-256:",sha(desired))
    print("Restart Theme Studio and import an HWT containing the original sleep codes.")
    print("No app.asar, executable or HWT file was modified.")

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("path", nargs="?", help="Theme Studio directory or exact profile JSON")
    ap.add_argument("--mode",choices=["both","ratio","restore"],default="both")
    args=ap.parse_args()
    path=args.path
    if not path:
        from tkinter import Tk,filedialog
        root=Tk(); root.withdraw()
        path=filedialog.askopenfilename(title="Select smart-watch-spec-1.0.json",filetypes=[("JSON","*.json")])
        root.destroy()
        if not path: return 0
    try:
        run(path,args.mode)
    except Exception as exc:
        print("ERROR:",exc,file=sys.stderr)
        return 1
    return 0

if __name__=="__main__":
    sys.exit(main())
