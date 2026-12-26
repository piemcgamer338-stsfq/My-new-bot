from PIL import Image, ImageDraw, ImageFont
import os, random
W,H=800,600
BG=(13,17,31); PANEL=(24,29,49); BLUE=(63,100,255); PURPLE=(145,100,255); GREEN=(39,211,158); RED=(245,68,92); WHITE=(239,241,255); MUTED=(155,160,190)

def font(size,bold=False):
    candidates=['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf']
    for p in candidates:
        if os.path.exists(p): return ImageFont.truetype(p,size)
    return ImageFont.load_default()

def make_result(game,headline,subline,won=True,detail=''):
    im=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(im)
    # subtle layered glow
    for r in range(280,20,-10):
        col=(int(20+r/35),int(22+r/45),int(50+r/20))
        d.ellipse((W//2-r,H//2-r,W//2+r,H//2+r),fill=col)
    d.rounded_rectangle((28,24,W-28,H-24),radius=30,outline=(49,57,91),width=2)
    d.text((58,48),game.upper(),font=font(25,True),fill=(174,169,215))
    d.rounded_rectangle((W-240,42,W-58,86),radius=18,fill=(36,39,66))
    d.text((W-218,51),'ROWAGER',font=font(20,True),fill=WHITE)
    color=GREEN if won else RED
    bbox=d.textbbox((0,0),headline,font=font(78,True)); x=(W-(bbox[2]-bbox[0]))//2
    d.text((x,205),headline,font=font(78,True),fill=color,stroke_width=2,stroke_fill=(25,20,40))
    bbox=d.textbbox((0,0),subline,font=font(27,True)); x=(W-(bbox[2]-bbox[0]))//2
    d.text((x,315),subline,font=font(27,True),fill=color)
    if detail:
        bbox=d.textbbox((0,0),detail,font=font(23)); x=(W-(bbox[2]-bbox[0]))//2
        d.text((x,390),detail,font=font(23),fill=MUTED)
    d.line((90,500,W-90,500),fill=(57,65,103),width=3)
    d.text((58,526),'FAIR PLAY  •  VIRTUAL CREDITS ONLY',font=font(17,True),fill=MUTED)
    return im

def save_result(path,*args,**kwargs):
    os.makedirs(os.path.dirname(path),exist_ok=True)
    make_result(*args,**kwargs).save(path,'PNG')
