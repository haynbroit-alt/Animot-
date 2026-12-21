#!/usr/bin/env python3
import json, os, subprocess, sys
ICI=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def probe(f):
    out=subprocess.check_output(["ffprobe","-v","error","-show_entries",
      "format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate",
      "-of","json",os.path.join(ICI,f)],text=True); return json.loads(out)
checks=[]
def ck(name,ok): checks.append((name,bool(ok))); print(("OK " if ok else "FAIL ")+name)
mp4_path = os.path.join(ICI, "animot-fruits-cinema2050-en.mp4")
if os.path.exists(mp4_path):
    v=probe("animot-fruits-cinema2050-en.mp4"); streams=v["streams"]
    vid=[s for s in streams if s["codec_type"]=="video"][0]; aud=[s for s in streams if s["codec_type"]=="audio"]
    ck("durée 55-75 s",55<float(v["format"]["duration"])<75)
    ck("720x1280",vid["width"]==720 and vid["height"]==1280)
    ck("24 fps",vid["r_frame_rate"]=="24/1")
    ck("audio présent",len(aud)==1)
    ck("taille > 1 Mo",int(v["format"]["size"])>1_000_000)
else:
    print("SKIP animot-fruits-cinema2050-en.mp4 (binaire lourd hors git)")
meta=json.load(open(os.path.join(ICI,"voix-fruits-en/meta.json")))
ck("12 scènes",len(meta)==12)
ck("2 personnages parlent",{m["perso"] for m in meta}=={"ruby","leo"})
ck("décors variés",len({m["decor"] for m in meta})>=5)
doc=open(os.path.join(ICI,"docs/MOTEUR-CINEMA-2050.md")).read()
for mot in["LTX-2.5","WAN 2.2","FramePack","LongCat","Kokoro","Rhubarb","Union européenne"]:
    ck("doc "+mot,mot in doc)
reg=open(os.path.join(ICI,"modeles.js")).read()
ck("registre LTX meilleur", "meilleurQueWan:true" in reg)
ck("exclus France", "ANIMOT_EXCLUS_FRANCE" in reg)
print(f"{sum(ok for _,ok in checks)}/{len(checks)} vérifications")
sys.exit(0 if all(ok for _,ok in checks) else 1)
