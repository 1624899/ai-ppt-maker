"""只模拟本工具输出的原生形状，用于静态位置检查。"""
import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from pptx.oxml.ns import qn


def grad(el,w,h):
    colors=np.array([list(bytes.fromhex(c.get('val'))) for c in el.iter(qn('a:srgbClr'))])
    ang=math.radians(int(el.find(qn('a:lin')).get('ang'))/60000)
    vals=np.arange(w)[None,:]*math.cos(ang)+np.arange(h)[:,None]*math.sin(ang)
    vals=(vals-vals.min())/max(1,vals.max()-vals.min())
    return Image.fromarray(np.stack([np.interp(vals,np.linspace(0,1,len(colors)),col) for col in colors.T],axis=-1).astype('uint8'))

def polygon(g,sc):
    pts=[]
    for el in g.find('.//'+qn('a:path')):
        step=[(int(c.get('x'))*sc,int(c.get('y'))*sc) for c in el]
        if len(step)==1:pts.extend(step)
        if len(step)==3:
            arr=np.array([pts[-1]]+step)
            for t in np.linspace(0,1,100):
                b=1-t
                pts.append(tuple(np.array([b**3,3*b*b*t,3*b*t*t,t**3])@arr))
        if el.tag==qn('a:close'):pts.append(pts[0])
    return pts
def shape(im,sh,x,y,w,h,sc):
    pr=sh._element.spPr
    mask=Image.new('L',(w,h))
    d=ImageDraw.Draw(mask)
    g=pr.find(qn('a:custGeom'))
    line=pr.find(qn('a:ln'))
    bounds=(0,0,w-1,h-1)
    def paint(d,fill,stroke,width):
        if g is not None:
            pts=polygon(g,sc)
            if fill:d.polygon(pts,fill)
            if stroke:d.line(pts,stroke,width)
        elif pr.prstGeom.get('prst')=='ellipse':d.ellipse(bounds,fill,stroke,width)
        else:
            adj=pr.find('.//'+qn('a:gd'))
            r=0 if adj is None else int(adj.get('fmla').split()[1])/1e5*min(w,h)
            d.rounded_rectangle(bounds,r,fill,stroke,width)
    paint(d,255,None,0)
    if pr.find('.//'+qn('a:outerShdw')) is not None:
        effect=pr.find('.//'+qn('a:outerShdw'))
        opacity=int(effect[0][0].get('val'))/100000
        offset=round(sc*int(effect.get('dist')))
        radius=sc*int(effect.get('blurRad'))/2
        shadow=Image.new('L',(w+48,h+48))
        shadow.paste(mask,(24,24))
        im.paste('#'+effect[0].get('val'),(x-24,y-24+offset,x+w+24,y+h+24+offset),shadow.filter(ImageFilter.GaussianBlur(radius)).point(lambda x:x*opacity))
    if pr.find(qn('a:solidFill')) is not None:im.paste('#'+pr.find(qn('a:solidFill'))[0].get('val'),(x,y,x+w,y+h),mask)
    if pr.find(qn('a:gradFill')) is not None:im.paste(grad(pr.find(qn('a:gradFill')),w,h),(x,y),mask)
    if line is not None and line.find(qn('a:solidFill')) is not None:
        stroke='#'+line.find(qn('a:solidFill'))[0].get('val')
        width=max(1,round(int(line.get('w'))*sc))
        strokeim=Image.new('RGBA',(w,h))
        paint(ImageDraw.Draw(strokeim),None,stroke,width)
        im.paste(strokeim,(x,y),strokeim)
