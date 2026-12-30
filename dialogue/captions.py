"""Frame-timed transparent titles. FFmpeg composites these after denoising."""
from functools import lru_cache
from pathlib import Path
from math import sin,pi
from PIL import Image,ImageDraw,ImageFont

@lru_cache(maxsize=48)
def font(size):
    return ImageFont.truetype(str(Path(__file__).with_name("fonts")/"LilitaOne-Regular.ttf"),size)

def caption(lines,t,width,height):
    image=Image.new("RGBA",(width,height//6))
    for line in lines:
        if not line["start"]<=t<line["end"]:
            continue
        words=line["text"].upper().split()
        age=(t-line["start"])/(line["end"]-line["start"])
        group=int(age*len(words))//3
        phrase=" ".join(words[3*group:3*group+3])
        beat=(age*len(words))%1
        pop=sin(pi*min(1,beat*1.7))
        px=int(min(width*.111,width*.79*64/max(1,font(64).getlength(phrase)))*(1+.09*pop))
        face=font(max(1,px))
        draw=ImageDraw.Draw(image)
        xy=(width//2,image.height//2-round(pop*.009*height))
        stroke=max(2,round(width*.01))
        draw.text((xy[0],xy[1]+stroke),phrase,font=face,anchor="mm",fill="black",stroke_width=stroke,stroke_fill="black")
        draw.text(xy,phrase,font=face,anchor="mm",fill="#FFE516",stroke_width=stroke,stroke_fill="#110C17")
        break
    return image

def make_titles(out,data,preset,count):
    folder=out/"titles"
    folder.mkdir(exist_ok=True)
    for f in range(1,count+1):
        caption(data["lines"],(f-.5)/preset["fps"],preset["width"],preset["height"]).save(folder/f"{f:05}.png",compress_level=2)
    return str(folder/"%05d.png")
