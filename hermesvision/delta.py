"""Read-only exact RGB visual evidence, v1. Explicit local image inputs only.
No identity, action authority, raw output, or background monitoring.
"""
import argparse, hashlib, json, pathlib, sys
from PIL import Image, ImageChops
VERSION="0.1.0"
MAX_PIXELS=4096*2160
MAX_BYTES=64*1024*1024
def require(x,m):
    if not x:raise ValueError(m)
def parts(r,n,m):
    x,y,X,Y=r
    for j in range(m):
        for i in range(n):
            z=(x+(X-x)*i//n,y+(Y-y)*j//m,x+(X-x)*(i+1)//n,y+(Y-y)*(j+1)//m)
            if z[0]<z[2] and z[1]<z[3]:yield f"{j}:{i}",z
def compare(a,b):
    require(a.mode==b.mode=="RGB","RGB frames required")
    for im in (a,b):require(min(im.size)>=32 and im.width*im.height<=MAX_PIXELS,"frame bounds")
    if a.size!=b.size:return {"state":"HOLD_GEOMETRY_MISMATCH","before_size":list(a.size),"after_size":list(b.size)}
    d=ImageChops.difference(a,b); extent=d.getbbox()
    def hit(r):return extent is not None and max(extent[0],r[0])<min(extent[2],r[2]) and max(extent[1],r[1])<min(extent[3],r[3])
    leaves=[];count=0
    for addr,r in parts((0,0,*a.size),8,6):
        for s,q in parts(r,2,2):
            for t,z in parts(q,2,2):
                count+=1
                if hit(z) and d.crop(z).getbbox() is not None:
                    leaves.append({"address":"grid:"+addr+"/"+s+"/"+t,"bounds_xyxy":list(z)})
    return {"state":"CHANGED" if extent is not None else "UNCHANGED","dimensions":list(a.size),"grid":{"columns":8,"rows":6,"refinement_levels":2,"leaf_count":count},"changed_bbox_xyxy":list(extent) if extent else None,"changed_leaves":leaves,"changed_leaf_count":len(leaves),"exact_rgb_comparison":True}
def load(p,expected):
    p=pathlib.Path(p);require(p.is_file() and p.stat().st_size<=MAX_BYTES,"file missing or exceeds bound")
    # Hash and decode the same byte sequence to avoid a path replacement race.
    import io
    with p.open("rb") as f:raw=f.read(MAX_BYTES+1)
    require(len(raw)<=MAX_BYTES,"file exceeds byte bound")
    digest=hashlib.sha256(raw).hexdigest();require(digest==expected.lower(),"source hash mismatch")
    with Image.open(io.BytesIO(raw)) as im:
        require(im.format=="PNG" and im.mode=="RGB","only RGB PNG accepted; explicit conversion required for other modes")
        require(not getattr(im,"is_animated",False),"animated PNG not accepted")
        require(im.width*im.height<=MAX_PIXELS and min(im.size)>=32,"image bounds")
        return im.copy(),digest
def self_test():
    from PIL import ImageDraw
    a=Image.new("RGB",(641,347),"white")
    for coords in [[],[(640,346)],[(5,5),(320,170)],[(0,0),(640,346)]]:
        b=a.copy()
        for xy in coords:ImageDraw.Draw(b).point(xy,fill=(255,255,254))
        r=compare(a,b)
        expected=[]
        for i,z in parts((0,0,*a.size),8,6):
            for j,q in parts(z,2,2):
                for k,v in parts(q,2,2):
                    if a.crop(v).tobytes()!=b.crop(v).tobytes():expected.append("grid:"+i+"/"+j+"/"+k)
        require([x["address"] for x in r["changed_leaves"]]==expected,"flat reference mismatch")
    require(compare(a,Image.new("RGB",(642,347)))["state"]=="HOLD_GEOMETRY_MISMATCH","size guard")
    a=Image.new("RGB",(32,32),(255,0,0));b=Image.new("RGB",(32,32),(0,130,0))
    require(compare(a,b)["changed_leaf_count"]==768,"color guard")
    print(json.dumps({"ok":True,"tests":6,"version":VERSION}))
def compare_files(before,after,before_sha256,after_sha256):
    """Compare explicitly selected PNG files with expected SHA-256 hashes."""
    a,ah=load(before,before_sha256);b,bh=load(after,after_sha256)
    return {"contract":"HERMES_VISUAL_ADDRESS_DELTA_V1","version":VERSION,"source_hashes":[ah,bh],**compare(a,b),"policy":{"assessment_only":True,"identity_confirmed":False,"action_authority_created":False,"raw_output_retained":False}}

def main():
    p=argparse.ArgumentParser();p.add_argument("--self-test",action="store_true");p.add_argument("--before");p.add_argument("--after");p.add_argument("--before-sha256");p.add_argument("--after-sha256")
    x=p.parse_args()
    if x.self_test:return self_test()
    require(all((x.before,x.after,x.before_sha256,x.after_sha256)),"two input paths and SHA256 hashes required")
    result=compare_files(x.before,x.after,x.before_sha256,x.after_sha256)
    print(json.dumps(result,separators=(",",":")))
    if result["state"].startswith("HOLD"):raise SystemExit(3)
def cli():
    try:main()
    except Exception as e:
        print(json.dumps({"state":"HOLD","error":str(e)}),file=sys.stderr);raise SystemExit(2)

if __name__=="__main__":cli()
