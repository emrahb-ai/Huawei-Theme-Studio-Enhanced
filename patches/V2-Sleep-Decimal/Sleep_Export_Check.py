#!/usr/bin/env python3
"""Read-only check of original sleep decimal fields in a compiled HWT."""
import argparse, sys, json, io, zipfile, xml.etree.ElementTree as ET
from HWT_Binary_Inspect import inspect
def main():
    ap=argparse.ArgumentParser();ap.add_argument("hwt");a=ap.parse_args()
    report,xml,_,_=inspect(a.hwt)
    layers=[l for l in ET.fromstring(xml).iter("layer") if l.get("draw_type")=="combined_res" and l.get("value_type")=="357"]
    compiled=[x for x in report["combined"] if x["value_type"]==357]
    def ids(s):return [x.strip().split("_")[-1].split(".")[0] for x in s.split(",") if x.strip()]
    expected=[(tuple(ids(l.get("res_decimal_point",""))),tuple(ids(l.get("res_unit_icon","")))) for l in layers if l.get("float_data","").lower() in ("true","1") and l.get("unit_icon","").lower() in ("true","1")]
    actual=[(tuple(x["decimal_point"]),tuple(x["units"])) for x in compiled if x["float_data"]==1 and x["unit_enabled"]==1]
    with zipfile.ZipFile(a.hwt) as z:
        with zipfile.ZipFile(io.BytesIO(z.read("com.huawei.watchface"))) as inner:
            names=set(inner.namelist())
    assets_ok=all("watchface/res/"+v.strip() in names for l in layers for key in ("res_decimal_point","res_unit_icon") for v in l.get(key,"").split(",") if v.strip())
    ok=bool(layers) and len(layers)==len(compiled)==len(expected)==len(actual) and sorted(expected)==sorted(actual) and all(x and y for x,y in expected) and assets_ok
    print(json.dumps({"xml_sleep_layers":[l.attrib for l in layers],"compiled_sleep_layers":compiled,"resources_present":assets_ok,"decimal_fields_preserved":ok},indent=2,ensure_ascii=False))
    return 0 if ok else 1
if __name__=="__main__":sys.exit(main())
