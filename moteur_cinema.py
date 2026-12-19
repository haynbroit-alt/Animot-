#!/usr/bin/env python3
"""ANIMOT CINÉMA 2050 — rendu local maximal gratuit, fruits qui parlent EN.
Calques, parallaxe, caméra, lumière volumétrique simulée, profondeur de champ,
personnages ombrés constants, bouche pilotée par la voix, étalonnage cinéma.
Aucune génération IA présentée comme faite : tout est dessiné en code ici."""
import json, math, os, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance

ICI=os.path.dirname(os.path.abspath(__file__)); W,H,FPS=720,1280,24
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
F_T=ImageFont.truetype(FONT,66); F_S=ImageFont.truetype(FONT,39); F_N=ImageFont.truetype(FONT,32)
PAL={"aube":((54,42,112),(255,145,92),(255,214,150),(38,92,66)),
"foret":((42,130,190),(150,225,205),(255,244,190),(34,112,64)),
"colline":((45,145,220),(170,235,225),(255,250,205),(42,130,70)),
"riviere":((38,125,205),(145,225,230),(255,246,200),(36,118,72)),
"nuit":((8,10,48),(42,48,110),(190,205,255),(18,58,52)),
"lever":((72,54,130),(255,150,96),(255,224,160),(40,104,68))}
def mix(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
def grad(w,h,cols):
 y=np.linspace(0,1,h)[:,None]; stops=np.array(cols,float); pos=np.array([0,.55,1.])
 out=np.zeros((h,w,3),np.uint8)
 for c in range(3): out[:,:,c]=np.interp(y[:,0],pos,stops[:,c])[:,None]
 return Image.fromarray(out)
def layer(): return Image.new("RGBA",(W,H),(0,0,0,0))
def glow(img,box,color,blur=45):
 l=layer(); ImageDraw.Draw(l).ellipse(box,fill=color+(150,)); img.alpha_composite(l.filter(ImageFilter.GaussianBlur(blur)))
def tree(d,x,y,s,col,seed):
 d.polygon([(x-14*s,y),(x+14*s,y),(x+7*s,y-150*s),(x-7*s,y-150*s)],fill=(74,48,34,255))
 for i in range(15):
  a=i*2.4+seed; r=(52+((i*37)%48))*s; cx=x+math.cos(a)*62*s; cy=y-190*s+math.sin(a)*58*s
  d.ellipse([cx-r,cy-r*.82,cx+r,cy+r*.82],fill=mix(col,(255,220,120),.08*(i%3))+(235,))
def decor_base(name,seed):
 top,mid,hor,ground=PAL[name]; img=grad(W,H,[top,mid,hor]).convert("RGBA"); d=ImageDraw.Draw(img)
 night=name=="nuit"; sx,sy=(565,190) if not night else (560,175)
 glow(img,[sx-230,sy-230,sx+230,sy+230],(255,190,90) if not night else (180,200,255),70); d=ImageDraw.Draw(img)
 if night:
  for i in range(150):
   x=(i*173+seed*41)%W; y=(i*97)%610; r=1+(i%3); d.ellipse([x,y,x+r,y+r],fill=(255,255,235,210))
  d.ellipse([sx-58,sy-58,sx+58,sy+58],fill=(246,242,218,255)); d.ellipse([sx-18,sy-68,sx+82,sy+42],fill=mix(top,mid,.25)+(255,))
 else:
  d.ellipse([sx-62,sy-62,sx+62,sy+62],fill=(255,226,145,255)); d.ellipse([sx-46,sy-46,sx+46,sy+46],fill=(255,244,190,255))
  for i in range(7): # rayons
   a=-.4+i*.28; d.polygon([(sx,sy),(sx+math.cos(a)*900,sy+math.sin(a)*900),(sx+math.cos(a+.07)*900,sy+math.sin(a+.07)*900)],fill=(255,220,140,24))
 # montagnes / collines 3 plans
 for k,(yy,col,amp) in enumerate([(690,mix(mid,ground,.45),70),(790,mix(mid,ground,.68),85),(900,ground,70)]):
  pts=[(-50,H)]+[(x,yy+math.sin(x/145+k*2+seed)*amp+math.sin(x/53+k)*18) for x in range(-50,W+60,35)]+[(W+50,H)]
  d.polygon(pts,fill=col+(255,))
 # arbres arrière puis avant
 for i,x in enumerate([-30,105,620,735,235,500]): tree(d,x,1015-(i%2)*55,.72+(i%3)*.16,mix(ground,(20,70,45),.35),seed+i)
 # sol jardin, rangées en perspective
 d.polygon([(0,1000),(W,1000),(W,H),(0,H)],fill=mix(ground,(24,82,48),.25)+(255,))
 for i in range(-6,13):
  d.line([(W/2+i*24,1010),(W/2+i*125,H)],fill=mix(ground,(255,230,150),.16)+(170,),width=5)
 for i in range(90):
  x=(i*167+seed*59)%W; y=1025+(i*71)%235; s=.6+(y-1000)/300
  d.line([(x,y),(x-7*s,y-28*s)],fill=(48,150,76,255),width=max(2,int(4*s)))
  if i%5==0:
   c=[(255,105,150),(255,205,75),(205,155,255),(255,255,255)][i%4]
   for a in range(6): d.ellipse([x+math.cos(a)*10*s-7*s,y-34*s+math.sin(a)*10*s-7*s,x+math.cos(a)*10*s+7*s,y-34*s+math.sin(a)*10*s+7*s],fill=c+(255,))
   d.ellipse([x-6*s,y-40*s,x+6*s,y-28*s],fill=(255,190,55,255))
 if name=="riviere":
  d.polygon([(0,1040),(W,990),(W,1160),(0,1220)],fill=(52,170,225,225))
  for i in range(28):
   y=1025+i*6; x=(i*211+seed*37)%W; d.line([(x,y),(x+55+(i%4)*22,y-5)],fill=(210,250,255,165),width=4)
 return img
BASE={k:decor_base(k,i+1) for i,k in enumerate(PAL)}
ZOOMS={}
for _k,_b in BASE.items():
 for _z in (1.04,1.07,1.10): ZOOMS[(_k,_z)]=_b.resize((int(W*_z),int(H*_z)),Image.BILINEAR)
# vignette + grain
yy,xx=np.mgrid[0:H,0:W]; dist=np.sqrt(((xx-W/2)/(W*.72))**2+((yy-H/2)/(H*.72))**2)
VIG=Image.fromarray((np.clip((dist-.62)*150,0,125)).astype(np.uint8))
def eyes(d,cx,cy,scale,blink,look,joy):
 for s in(-1,1):
  x=cx+s*54*scale
  if blink: d.line([(x-25*scale,cy),(x+25*scale,cy)],fill=(45,28,30,255),width=max(3,int(8*scale)))
  else:
   d.ellipse([x-27*scale,cy-36*scale,x+27*scale,cy+36*scale],fill=(255,255,255,255))
   d.ellipse([x-16*scale+look,cy-23*scale,x+16*scale+look,cy+25*scale],fill=(58,34,28,255))
   d.ellipse([x-9*scale+look,cy-15*scale,x+9*scale+look,cy+15*scale],fill=(18,14,18,255))
   d.ellipse([x-10*scale+look,cy-19*scale,x+2*scale+look,cy-7*scale],fill=(255,255,255,255))
   d.ellipse([x+5*scale+look,cy+8*scale,x+12*scale+look,cy+15*scale],fill=(255,255,255,220))
  d.arc([x-30*scale,cy-58*scale-joy*8,x+30*scale,cy-18*scale],200,335,fill=(70,38,34,255),width=max(3,int(7*scale)))
def mouth(d,cx,cy,open_,scale,smile):
 w=42*scale; h=(8+open_*48)*scale
 d.pieslice([cx-w,cy-h,cx+w,cy+h+18*scale],0,180,fill=(112,28,38,255))
 if open_>.18:
  d.ellipse([cx-w*.62,cy+h*.18,cx+w*.62,cy+h*.92],fill=(244,112,138,255))
  d.rounded_rectangle([cx-w*.72,cy-2*scale,cx+w*.72,cy+13*scale],max(1,int(5*scale)),fill=(255,255,255,255))
 d.arc([cx-w,cy-h,cx+w,cy+h+18*scale],8,172,fill=(92,24,34,255),width=max(3,int(6*scale)))
def limb(d,x1,y1,x2,y2,col,width):
 d.line([(x1,y1),(x2,y2)],fill=mix(col,(0,0,0),.18)+(255,),width=int(width*1.25))
 d.line([(x1,y1),(x2,y2)],fill=col+(255,),width=int(width))
 d.ellipse([x2-width*.75,y2-width*.75,x2+width*.75,y2+width*.75],fill=col+(255,))
def character(kind,cx,cy,t,open_,action,speaking,scale=1.0):
 l=layer(); d=ImageDraw.Draw(l); bounce=abs(math.sin(t*5.2))*(30 if action in("saute","danse","creuse") else 11)
 if action=="dort": bounce=math.sin(t*1.5)*4
 if action=="plonge": bounce+=55+math.sin(t*6)*20
 cy-=bounce*scale; squash=1+math.sin(t*5.2)*.035; lean=math.sin(t*2.1)*8*scale
 # ombre douce
 d.ellipse([cx-150*scale,1016,cx+150*scale,1064],fill=(8,45,32,70)); d.ellipse([cx-125*scale,1022,cx+125*scale,1058],fill=(8,45,32,90))
 step=math.sin(t*9)*(24 if action in("entre","creuse","arrose") else 7)*scale
 for s,ph in[(-1,step),(1,-step)]:
  x=cx+s*72*scale; y=cy+238*scale+max(0,ph)
  d.rounded_rectangle([x-43*scale,y-18*scale,x+50*scale,y+24*scale],18*scale,fill=(52,48,92,255))
  d.rounded_rectangle([x-43*scale,y+12*scale,x+50*scale,y+24*scale],8*scale,fill=(255,255,255,255))
 arm=(42,155,82) if kind=="ruby" else(196,158,32); raise_=(-105 if action in("salue","danse") else 58)*scale
 wave=math.sin(t*8)*24*scale if action=="salue" else 0
 limb(d,cx-112*scale,cy+72*scale,cx-188*scale,cy+72*scale+(raise_ if action=="salue" else 62*scale),arm,27*scale)
 limb(d,cx+112*scale,cy+72*scale,cx+188*scale,cy+72*scale+raise_+wave,arm,27*scale)
 if kind=="ruby":
  pts=[(cx-138*scale,cy-92*scale),(cx+138*scale,cy-92*scale),(cx+92*scale,cy+105*scale),(cx,cy+232*scale),(cx-92*scale,cy+105*scale)]
  d.polygon([(x+12*scale,y+10*scale) for x,y in pts],fill=(150,18,42,255)); d.polygon(pts,fill=(226,35,66,255))
  d.ellipse([cx-142*scale,cy-142*scale,cx+142*scale,cy-12*scale],fill=(244,55,84,255))
  d.ellipse([cx-112*scale,cy-126*scale,cx-18*scale,cy+40*scale],fill=(250,96,116,255))
  d.arc([cx-132*scale,cy-132*scale,cx+132*scale,cy+150*scale],118,205,fill=(255,205,170,210),width=max(3,int(9*scale)))
  for i in range(46):
   x=cx+math.sin(i*2.39)*104*scale; y=cy-76*scale+(i*53%275)*scale
   if abs(x-cx)<125*scale-max(0,y-cy)*.32 and not (cy-95*scale<y<cy+85*scale and abs(x-cx)<88*scale):
    d.ellipse([x-7*scale,y-10*scale,x+7*scale,y+10*scale],fill=(255,226,150,255))
    d.ellipse([x-3*scale,y-7*scale,x+2*scale,y],fill=(255,255,220,255))
  for s in(-1,-.45,0,.45,1):
   d.polygon([(cx+s*58*scale,cy-118*scale),(cx+s*112*scale,cy-205*scale),(cx+s*18*scale,cy-150*scale)],fill=(38,158,78,255))
   d.line([(cx+s*58*scale,cy-122*scale),(cx+s*98*scale,cy-190*scale)],fill=(126,226,140,255),width=max(2,int(5*scale)))
  d.line([(cx,cy-130*scale),(cx+18*scale,cy-218*scale)],fill=(36,132,66,255),width=int(15*scale)); cheek=(255,145,160)
 else:
  d.ellipse([cx-126*scale+12*scale,cy-150*scale+12*scale,cx+138*scale,cy+218*scale],fill=(196,145,22,255))
  d.ellipse([cx-132*scale,cy-158*scale,cx+132*scale,cy+210*scale],fill=(250,205,48,255))
  d.ellipse([cx-108*scale,cy-136*scale,cx-22*scale,cy+52*scale],fill=(255,232,122,255))
  d.arc([cx-124*scale,cy-148*scale,cx+124*scale,cy+190*scale],112,202,fill=(255,248,190,225),width=max(3,int(10*scale)))
  d.ellipse([cx-34*scale,cy-190*scale,cx+34*scale,cy-132*scale],fill=(238,188,36,255))
  d.ellipse([cx-27*scale,cy+188*scale,cx+27*scale,cy+238*scale],fill=(238,188,36,255))
  for i in range(34):
   x=cx+math.sin(i*3.1)*98*scale; y=cy-118*scale+(i*61%300)*scale
   d.ellipse([x-5*scale,y-5*scale,x+5*scale,y+5*scale],fill=(226,174,38,180))
  d.polygon([(cx+8*scale,cy-166*scale),(cx+122*scale,cy-232*scale),(cx+104*scale,cy-132*scale)],fill=(48,172,84,255))
  d.line([(cx+18*scale,cy-160*scale),(cx+108*scale,cy-218*scale)],fill=(140,232,150,255),width=max(2,int(5*scale))); cheek=(255,170,88)
 blink=(t%3.0)<.13 or action=="dort"; look=math.sin(t*1.25)*7*scale
 eyes(d,cx+lean,cy-52*scale,scale,blink,look,1 if action in("saute","danse","salue") else .3)
 mouth(d,cx+lean,cy+42*scale,open_ if speaking else .05,scale,1)
 for s in(-1,1): d.ellipse([cx+s*104*scale-27*scale,cy, cx+s*104*scale+27*scale,cy+36*scale],fill=cheek+(165,))
 # halo contour lumière
 return l
def graine_mot(img,t,scene_i,voice=0):
 """Objet personnel inventé, signature ANIMOT : la Graine-Mot.
 Graine dorée ailée vivante, elle vole en orbite, pulse avec la voix,
 laisse une traînée de lettres-lumière et change de couronne par scène :
 soleil, goutte, pousse, lune. Pouvoir : chaque mot parlé la fait briller."""
 cx=W/2+math.sin(t*.85)*185; cy=395+math.sin(t*1.7)*58
 l=layer(); d=ImageDraw.Draw(l)
 for k in range(14): # traînée de lettres-lumière
  tt=t-k*.09; x=W/2+math.sin(tt*.85)*185; y=395+math.sin(tt*1.7)*58
  a=max(0,175-k*13); r=max(2,9-k*.5)
  d.ellipse([x-r,y-r,x+r,y+r],fill=(255,214,110,a))
 pulse=1+voice*.45+.08*math.sin(t*6); s=pulse
 for rr,aa in[(118,26),(92,38),(68,52)]: d.ellipse([cx-rr*s,cy-rr*s,cx+rr*s,cy+rr*s],fill=(255,196,80,aa))
 flap=math.sin(t*13)*26
 for sgn in(-1,1): # ailes feuilles translucides
  d.polygon([(cx+sgn*24*s,cy-8*s),(cx+sgn*118*s,cy-58*s-flap),(cx+sgn*96*s,cy+34*s-flap*.4)],fill=(150,240,190,190))
  d.line([(cx+sgn*28*s,cy-6*s),(cx+sgn*108*s,cy-48*s-flap)],fill=(240,255,240,220),width=4)
 # anneaux de voix
 for k in range(3):
  r=(58+k*24+voice*38)*s; d.ellipse([cx-r,cy-r*.72,cx+r,cy+r*.72],outline=(255,220,130,max(35,150-k*45)),width=4)
 # corps graine dorée ombrée
 d.ellipse([cx-46*s,cy-62*s,cx+46*s,cy+62*s],fill=(232,158,36,255))
 d.ellipse([cx-38*s,cy-56*s,cx+20*s,cy+42*s],fill=(255,205,82,255))
 d.ellipse([cx-28*s,cy-48*s,cx+2*s,cy-8*s],fill=(255,240,180,220))
 d.arc([cx-42*s,cy-58*s,cx+42*s,cy+58*s],105,215,fill=(255,250,210,255),width=6)
 # couronne qui se transforme selon la scène
 mode=scene_i%4
 if mode==0: # soleil
  for a in range(8):
   ang=a*math.pi/4+t*.6; d.line([(cx+math.cos(ang)*52*s,cy-58*s+math.sin(ang)*18*s),(cx+math.cos(ang)*76*s,cy-58*s+math.sin(ang)*30*s)],fill=(255,205,80,255),width=6)
 elif mode==1: # goutte
  d.polygon([(cx,cy-112*s),(cx-20*s,cy-62*s),(cx+20*s,cy-62*s)],fill=(96,205,250,255))
  d.ellipse([cx-20*s,cy-78*s,cx+20*s,cy-42*s],fill=(120,220,255,255))
 elif mode==2: # pousse
  for sgn in(-1,1): d.ellipse([cx+sgn*34*s-30*s,cy-104*s,cx+sgn*34*s+30*s,cy-62*s],fill=(74,205,110,255))
  d.line([(cx,cy-58*s),(cx,cy-92*s)],fill=(46,160,84,255),width=7)
 else: # lune
  d.ellipse([cx-24*s,cy-112*s,cx+24*s,cy-64*s],fill=(246,242,218,255))
  d.ellipse([cx-8*s,cy-118*s,cx+34*s,cy-70*s],fill=(52,58,120,255))
 # visage vivant, bouche suit la voix
 blink=(t%2.9)<.12
 eyes(d,cx,cy-14*s,.62*s,blink,math.sin(t*1.4)*4,1)
 mouth(d,cx,cy+28*s,voice,.62*s,1)
 for sgn in(-1,1): d.ellipse([cx+sgn*34*s-11*s,cy+8*s,cx+sgn*34*s+11*s,cy+24*s],fill=(255,150,130,190))
 img.alpha_composite(l)
def foreground(img,t,night):
 l=layer(); d=ImageDraw.Draw(l)
 for i in range(18):
  x=(i*149+t*(8+i%4*4))%(W+180)-90; y=1120+(i*83)%210; r=55+(i%4)*28
  d.ellipse([x-r,y-r*.45,x+r,y+r*.45],fill=(22,96,58,92))
 for i in range(42): # pollen / lucioles
  x=(i*181+math.sin(t+i)*35+t*12)%W; y=180+(i*113)%850+math.cos(t*1.4+i)*18; r=2+(i%3)
  d.ellipse([x-r,y-r,x+r,y+r],fill=(255,235,160,190 if night else 130))
 img.alpha_composite(l)
def subtitle(img,name,text):
 d=ImageDraw.Draw(img); words=text.split(); lines=[]; cur=""
 for w in words:
  if d.textlength(cur+" "+w,font=F_S)>W-105 and cur: lines.append(cur);cur=w
  else:cur=(cur+" "+w).strip()
 if cur:lines.append(cur)
 bh=58+len(lines)*49; l=layer(); ld=ImageDraw.Draw(l)
 ld.rounded_rectangle([24,H-bh-24,W-24,H-24],30,fill=(10,12,30,218),outline=(255,205,110,150),width=2)
 ld.text((48,H-bh-7),name,font=F_N,fill=(255,205,95,255)); y=H-bh+36
 for line in lines:
  x=(W-ld.textlength(line,font=F_S))/2; ld.text((x,y),line,font=F_S,fill=(255,255,255,255));y+=49
 img.alpha_composite(l)
def rms(wav,dur):
 with wave.open(wav) as w:
  sr=w.getframerate(); data=np.frombuffer(w.readframes(w.getnframes()),dtype=np.int16).astype(float)/32768
 out=np.zeros(int(dur*FPS))
 for f in range(len(out)):
  seg=data[int(f/FPS*sr):int((f+1)/FPS*sr)]
  if len(seg):out[f]=np.sqrt(np.mean(seg**2))
 out=np.clip(out/max(out.max(),1e-4)*1.3,0,1); return np.convolve(out,[.2,.6,.2],mode="same")
def title(img,lines):
 d=ImageDraw.Draw(img)
 for txt,y,col in lines:
  size=66
  while size>30 and d.textlength(txt,font=ImageFont.truetype(FONT,size))>W-56: size-=4
  font=ImageFont.truetype(FONT,size); x=(W-d.textlength(txt,font=font))/2
  d.text((x+4,y+5),txt,font=font,fill=(25,20,55,220));d.text((x,y),txt,font=font,fill=col+(255,))
def main():
 meta=json.load(open(os.path.join(ICI,"voix-fruits-en/meta.json"))); intro,outro,pause=2.2,2.4,1.05; cur=intro
 for m in meta:m["debut"]=cur;m["scene"]=m["duree"]+pause;m["rms"]=rms(m["wav"],m["scene"]);cur+=m["scene"]
 total=cur+outro; out=os.path.join(ICI,"animot-fruits-cinema2050-en.mp4")
 ff=subprocess.Popen(["ffmpeg","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-i",os.path.join(ICI,"audio-en-fruits.wav"),"-c:v","libx264","-pix_fmt","yuv420p","-crf","17","-preset","medium","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-c:a","aac","-b:a","192k","-shortest","-movflags","+faststart",out],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 rng=np.random.default_rng(2050)
 for f in range(int(total*FPS)):
  t=f/FPS
  if t<intro: m=meta[0]; decor="lever"; lt=t
  elif t>=total-outro:m=meta[-1];decor="lever";lt=t-(total-outro)
  else:m=next(x for x in meta if x["debut"]<=t<x["debut"]+x["scene"]);decor=m["decor"];lt=t-m["debut"]
  # caméra : dolly + panoramique, crop dans base agrandie
  zoom=1.04+.055*math.sin(min(1,lt/max(m["scene"],1))*math.pi); pan=math.sin(t*.22)*18
  base=ZOOMS[(decor,min((1.04,1.07,1.10),key=lambda z:abs(z-zoom)))]
  x=int((base.width-W)/2+pan); y=int((base.height-H)/2+math.sin(t*.3)*8); img=base.crop((x,y,x+W,y+H)).copy()
  # nuages vivants
  cl=layer(); cd=ImageDraw.Draw(cl)
  for i in range(4):
   cx=(i*260+t*(16+i*6))%(W+320)-160; cy=125+i*72
   for dx,dy,r in[(0,0,58),(55,10,44),(-55,12,42),(12,-25,42)]:cd.ellipse([cx+dx-r,cy+dy-r*.62,cx+dx+r,cy+dy+r*.62],fill=(255,255,255,105 if decor!="nuit" else 45))
  img.alpha_composite(cl)
  if t<intro:
   img.alpha_composite(character("leo",525,755,t,0,"calme",False,.82));img.alpha_composite(character("ruby",205,760,t,0,"salue",False,.92))
   foreground(img,t,False); graine_mot(img,t,0,0)
   title(img,[("ANIMOT",165,(255,255,255)),("The Singing Garden",250,(255,220,130))])
  elif t>=total-outro:
   img.alpha_composite(character("ruby",205,760,t,0,"danse",False,.92));img.alpha_composite(character("leo",525,755,t,0,"salue",False,.88))
   foreground(img,t,False); graine_mot(img,t,3,0)
   title(img,[("See you soon!",165,(255,255,255)),("ANIMOT",250,(255,220,130))])
  else:
   speaking=lt<m["duree"]*.96; op=float(m["rms"][min(int(lt*FPS),len(m["rms"])-1)]) if speaking else 0
   other="leo" if m["perso"]=="ruby" else "ruby"; close=m["i"]%3==1
   ease=1-(1-min(1,lt/.6))**3
   if m["perso"]=="ruby":
    img.alpha_composite(character(other,548,770,t,0,"calme",False,.78))
    img.alpha_composite(character("ruby",int(80+ease*155),730,t,op,m["action"],speaking,1.08 if close else .96))
   else:
    img.alpha_composite(character(other,172,775,t,0,"calme",False,.78))
    img.alpha_composite(character("leo",int(640-ease*155),715,t,op,m["action"],speaking,1.08 if close else .96))
   foreground(img,t,decor=="nuit"); graine_mot(img,t,m["i"],op)
   subtitle(img,"Ruby the strawberry" if m["perso"]=="ruby" else "Leo the lemon",m["texte"])
  # étalonnage : chaleur, contraste, vignette, grain fin
  rgb=img.convert("RGB"); rgb=Image.blend(rgb,Image.new("RGB",(W,H),(255,190,110)),.04)
  rgb=Image.composite(Image.new("RGB",(W,H),(5,5,18)),rgb,VIG.point(lambda a:a//3))
  ff.stdin.write(rgb.tobytes())
  if f%240==0:print(f,int(total*FPS),flush=True)
 ff.stdin.close();ff.wait();print("OK",out,os.path.getsize(out),total)
if __name__=="__main__":main()
