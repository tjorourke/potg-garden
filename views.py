"""C03 P08. Metres on C01 P07 clear-zone grid. Render with Python, numpy and Pillow."""
from habitat import panes,limbs
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
out=Path('views'); out.mkdir(exist_ok=True)
W,H=2400,1400
def unit(v): return v/np.linalg.norm(v)
def font(n):
    for f in ['/System/Library/Fonts/Supplemental/Arial Bold.ttf','DejaVuSans-Bold.ttf']:
        try: return ImageFont.truetype(f,n)
        except OSError: pass
    return ImageFont.load_default(size=n)
def render(name,title,eye,target,span,mode,labels,note):
    eye=np.array(eye,float); d=unit(np.array(target)-eye); r=unit(np.cross(d,[0,0,1])); up=np.cross(r,d)
    persp=mode in ('inside','lobby','run'); focal=W/span
    def project(p):
        v=np.array(p)-eye; k=focal/(v@d if persp else 1)
        return W/2+k*(v@r), H/2-k*(v@up)
    x=(np.arange(W,dtype='f')-W/2)/focal; rows=(H/2-np.arange(H,dtype='f'))/focal
    buf=np.zeros((H,W,3),dtype='uint8'); buf[:]=[232,237,229]; depth=np.full((H,W),1e5,'f')
    def plane(a,c,s,t,col,tex=''):
        b,e=[i for i in range(3) if i!=a]
        corners=np.array([[c if i==a else u if i==b else v for i in range(3)] for u in s for v in t]); z=(corners-eye)@d
        if max(z)<.01:return
        if persp and min(z)<=0: X,Y=slice(0,W),slice(0,H)
        else:
            xx,yy=zip(*map(project,corners)); X=slice(max(0,int(min(xx))-1),min(W,int(max(xx))+2)); Y=slice(max(0,int(min(yy))-1),min(H,int(max(yy))+2))
            if X.start>=X.stop or Y.start>=Y.stop:return
        def off(i):return x[None,X]*r[i]+rows[Y,None]*up[i]
        if persp:
            dist=(c-eye[a])/(d[a]+off(a)+1e-9); u=eye[b]+dist*(d[b]+off(b)); v=eye[e]+dist*(d[e]+off(e))
        else:
            dist=(c-eye[a]-off(a))/(d[a]+1e-9); u=eye[b]+off(b)+dist*d[b];v=eye[e]+off(e)+dist*d[e]
        dep=depth[Y,X]; ok=(dist>.01)&(dist<dep+.00001)&(u>=s[0])&(u<s[1])&(v>=t[0])&(v<t[1])
        if not ok.any():return
        u,v=u[ok],v[ok]; dst=buf[Y,X]; k=np.ones_like(u)
        if tex=='mesh':
            line=((u%.069)<.008)|((v%.069)<.008); vals=dst[ok]; vals[line]=vals[line]*.47+np.array(col)*.53; dst[ok]=vals;return
        dep[ok]=dist[ok]
        if tex=='wood':
            k+=.105*np.sin(np.floor(u/.117)*77)+.022*np.sin(u*314+np.sin(v*3))-.42*((u%.117)<.008)-.28*np.exp(-abs(v-2.25)*8)
        if tex=='grass':
            k+=.025*np.sin(u*3)+.012*np.sin(u*168+v*317); k-=.24*((u>-.4)&(u<10.4)&(v>-.2)&(v<4.4))
            k-=.15*((u>-.4)&(u<3.6)&(v>-4.2)&(v<.1))
        if tex=='floor':k+=.025*np.sin(73*u+15*np.sin(4*v))-.16*np.exp(-7*np.minimum(abs(v),abs(v-3.5)))
        if tex=='sand':k+=.05*np.sin(u*784+v*937)-.1*(v>-.8)
        if tex=='wall':k-=.2*np.exp(-v*6)+.12*np.exp(-abs(v-2.25)*5)
        if tex=='pane':
            k+=.17*(v-1.4)+.18*((u-.75*v)%1.7<.09)+.09*((u-.75*v+.2)%1.7<.045)
        if a==0:k*=.83
        dst[ok]=np.clip(k[:,None]*col,0,255)
    def box(x,X,y,Y,z,Z,col):
        for i,(lo,hi) in enumerate(((x,X),(y,Y),(z,Z))):
            q=[(x,X),(y,Y),(z,Z)];q.pop(i)
            plane(i,lo if d[i]>0 else hi,*q,col)
    dark=(40,49,50); wood=(170,107,63); ivory=(239,231,212); door=(64,79,81); gold=(223,175,99)
    detail=mode=='detail';cut=mode=='cut'; h=2 if cut else 2.27
    if not persp or mode=='run':plane(2,-.045,(-80,80),(-80,80),(164,183,140),'grass')
    plane(2,0,(0,10),(0,3.5),(191,147,98),'floor')
    if not persp:plane(2,-.012,(4.37,6.13),(-10,0),(214,207,187),'floor')
    def wall(a,c,l,L,ext=False):
        timber=(ext and (not persp or mode=='run')) or (mode=='inside' and (eye[0]<3.5 or eye[0]>7))
        plane(a,c,(l,L),(0,h),wood if timber else ivory,'wood' if timber else 'wall')
        if cut: return
        plane(a,c,(l,L),(0,.085),dark)
    def opening(a,c,p,width=.9,ht=2.06,hatch=None):
        if cut:return
        plane(a,c,(p-.045,p+width+.045),(0,ht+.04),dark)
        plane(a,c,(p,p+width),(.018,ht),door)
        plane(a,c,(p+width-.18,p+width-.055),(.98,1.014),gold)
        plane(a,c,(p+.22,p+width-.22),(1.47,1.57),gold)
        if hatch:
            w,z=hatch; m=p+width/2
            plane(a,c,(m-w/2-.04,m+w/2+.04),(0,z+.06),dark)
            plane(a,c,(m-w/2,m+w/2),(.025,z+.02),(182,124,71))
            plane(a,c,(m-.07,m+.07),(z-.07,z-.02),gold)
    if cut:
        for l,L in [(0,2.05),(2.95,4.8),(5.7,10)]:wall(1,0,l,L,True)
    elif mode!='lobby':
        wall(1,0,0,10,True);opening(1,0,4.8);opening(1,0,2.05,hatch=(.32,.38))
    wall(1,3.5,0,10,True);wall(0,0,0,3.5,True)
    if cut:
        for l,L in [(0,.45),(1.35,3.5)]:wall(0,10,l,L,True)
    else:
        wall(0,10,0,3.5,True);opening(0,10,.45,hatch=(.35,.4))
    for i in [3.5,7]:
        if cut:wall(0,i,0,.1);wall(0,i,1,3.5)
        else:wall(0,i,0,3.5);opening(0,i,.1)
    if cut:wall(1,1.5,3.5,4.8);wall(1,1.5,5.7,7)
    else:wall(1,1.5,3.5,7);opening(1,1.5,4.8)
    # Meerkat window faces the run, skunk window the lawn. Other panes face the lobby.
    for axis,c,start,width,height in panes:
        if mode=='lobby' and axis==1 and c==0:continue
        plane(axis,c,(start,start+width),(1.95-height,1.95),dark)
        plane(axis,c,(start+.055,start+width-.055),(2.005-height,1.895),(115,185,207),'pane')
    if not cut:
        plane(2,2.27,(0,10),(0,3.5),(221,192,148) if mode=='inside' and (eye[0]<3.5 or eye[0]>7) else (247,243,230))
        box(-.12,10.12,-.15,3.62,2.28,2.4,dark)
    for i in [.65,7.4]:
        plane(1,3.44,(i+.04,i+2.16),(.42,1.74),wood,'wood')
        box(i,i+2.2,2.98,3.43,0,.39,(111,78,57));box(i-.02,i+2.22,2.97,3.44,.39,.46,(196,139,84))
    grids=[]
    def screen(a,c,l,L,n):
        plane(a,c,(l,L),(0,.75),wood,'wood')
        for z in [0,.7,2.21]:
            if z<h:plane(a,c,(l,L),(z,z+.06),dark)
        for i in np.linspace(l,L,n+1):plane(a,c,(i-.03,i+.03),(0,h),dark)
        if not cut:grids.append((a,c,(l,L),(.75,h)))
    plane(2,0,(0,3.5),(-4,0),(212,183,133),'sand');plane(2,0,(10,11),(0,3.5),(202,167,115),'sand')
    screen(0,0,-4,0,4);screen(0,3.5,-4,0,4)
    if not detail:screen(1,-4,0,3.5,3)
    for a,b,ra,rb in limbs:
        for t in np.linspace(0,1,48):
            p=np.array(a)*(1-t)+np.array(b)*t; z=(p-eye)@d; radius=ra*(1-t)+rb*t
            if z<=.02:continue
            cx,cy=project(p);q=radius*focal/(z if persp else 1)
            if cx+q<0 or cy+q<0 or cx-q>=W or cy-q>=H:continue
            l=max(0,int(cx-q));top=max(0,int(cy-q));rgt=min(W,int(cx+q+1));btm=min(H,int(cy+q+1))
            yy,xx=np.ogrid[top:btm,l:rgt];ux=(xx-cx)/q;uy=(yy-cy)/q;rr=1-ux*ux-uy*uy
            dz=z-radius*np.sqrt(rr.clip(0));dep=depth[top:btm,l:rgt];hit=(rr>0)&(dz<dep)
            dep[hit]=dz[hit];shade=.94-.24*ux-.27*uy+.055*np.cos(xx*.73+yy*.14)
            buf[top:btm,l:rgt][hit]=shade[hit,None]*[132,86,52]
    # Accessible tunnel bank: surface lids on an independent chamber, not buried loose covers.
    for j in range(3):
        y=-3.32+j*.72
        box(.17,.8,y,y+.71,0,.14,(130,100,70));box(.14,.83,y,y+.7,.14,.18,(111,122,99));box(.42,.55,y+.29,y+.34,.18,.19,dark)
    for y in [-3.14,-1.68]:
        box(.8,.99,y,y+.38,0,.24,(137,105,68));plane(0,.991,(y+.055,y+.325),(0,.18),dark)
    screen(0,11,0,3.5,3);screen(1,0,10,11,1);screen(1,3.5,10,11,1)
    if detail:
        for g in grids:plane(*g,dark,'mesh')
    elif not cut:
        grids.extend([(2,h,(0,3.5),(-4,0)),(2,h,(10,11),(0,3.5))]);
        for j in [-3,-2,-1]:box(0,3.5,j,j+.04,2.22,2.27,dark)
        for g in grids:plane(*g,dark,'mesh')
    im=Image.fromarray(buf).resize((1440,840),Image.Resampling.LANCZOS); dr=ImageDraw.Draw(im); ink='#193a39'; cream='#faf7ed'
    dr.rectangle((0,0,1440,70),fill=cream);dr.text((34,17),title,font=font(30),fill=ink); dr.text((1400,23),'PotG-C03   /   P08   /   13 DEC 2026',anchor='ra',font=font(18),fill=ink)
    for p,txt in labels:
        a,b=np.array(project(p))*.6; f=font(18);w=dr.textlength(txt,font=f)/2+12
        assert w<a<1440-w and 90<b<752,(name,txt,a,b)
        dr.rounded_rectangle((a-w,b-18,a+w,b+18),6,fill=ink);dr.text((a,b),txt,font=f,fill='white',anchor='mm')
    dr.rectangle((0,775,1440,840),fill=cream);dr.text((32,797),note,font=font(18),fill=ink);dr.text((1405,797),'NTS   /   CONCEPT ONLY',font=font(18),anchor='ra',fill='#954627')
    im.save(out/(name+'.png'));print(name,flush=True)
for i,(x,y,desc) in enumerate([(-9,-17,'Garden / meerkat end'),(10,-17,'Garden / skunk end'),(12,16,'Rear / skunk end'),(-12,16,'Rear / meerkat end')]):
    render('angle'+str(i+1),'0%d    %s'%(i+1,desc),(5.5+x,y,9),(5.5,0,1),15.6,'outside',[], 'Matching timber bases and open mesh above. Mesh roofs shown schematically. Fences and planting omitted.')
render('cut','05    Roof off / both picture windows',(4,-15,18),(5.5,-.25,.9),18.2,'cut', [((1.75,2.6,.65),'Meerkat room'),((1.75,-3.1,.2),'Meerkat run'),((5.25,2.8,1.25),'Ronnie / store'),((5.25,.7,.55),'Lobby'),((8.5,2.6,.65),'Skunk room'),((10.5,1.8,.3),'Skunk run'),((5.25,-.85,0),'Entrance')], 'Blue glazing: meerkat room to its run, skunk room to the lawn. Door leaves and roof omitted.')
render('lobby','06    From the main entrance',(5.25,-1.35,1.32),(5.25,1.5,1.15),2.88,'lobby',[((3.5,.55,1.55),'Meerkats'),((5.25,1.5,1.52),'Ronnie / store'),((7,.55,1.55),'Skunk')], 'Front wall cut away. Trial narrow panels beside each side door. Check door and frame clearances.')
for name,title,eye,aim,labels in [('meerkats','07    Inside the meerkat room',( .23,3.05,1.45),(2.1,0,1.1),[((2.5,0,.62),'Hatch'),((2.5,0,1.56),'To run'),((3.5,.75,1.56),'Lobby')]),('skunk','08    Inside the skunk room',(8.5,2.96,1.47),(8.5,0,1.12),[((7,.75,1.56),'Lobby'),((10,.9,1.56),'To run')])]:
    render(name,title,eye,aim,2.05,'inside',labels,'Door locations only. Interior finishes illustrative. Animal furnishings, services and holding areas still to design.')
render('hatch','09    Skunk room / run connection',(7.22,1.75,1.3),(10,1.75,1.04),1.85,'inside',[((10,.9,1.53),'Keeper door'),((10,.9,.65),'Animal hatch')],'Solid wall to run. Low hatch locks independently of the keeper door.')
render('side','14    Meerkat room / looking towards the run',(1.75,2.93,1.3),(1.75,0,1.12),1.78,'inside',[((1.02,0,1.45),'Window to run'),((2.5,0,1.55),'Keeper door')],'Fixed window beside the keeper door. Trial size 1.80 × 1.00 m. Check framing before ordering.')
render('store','10    Inside Ronnie’s future room',(5.25,3.4,1.28),(5.25,1.5,1.1),2.6,'inside',[((5.25,1.5,1.52),'Back to lobby')],'Storage shell looking towards the lobby. Adult habitat design and environmental equipment still to be agreed.')
render('run','11    From inside the meerkat run',(2.8,-3.8,1.4),(1.75,0,1.2),1.72,'run', [((2.5,0,.62),'Hatch'),((2.5,0,1.55),'To meerkat room')],'Looking back at the indoor room. Solid wall only at the building end. Mesh sides and roof above timber bases.')
render('lookout','12    Meerkat run / keeper access', (4,-8,6.6),(1.75,-1.65,.8),9.1,'detail',[((.45,-2.2,.42),'Lift-up access lids'),((1.8,-2,1.25),'Timber lookout'),((2.85,-2.6,.1),'Keeper route'),((2.5,0,1.53),'Keeper door + hatch')],'Front and roof cut away. Tunnel lids separate from lookout supports. Entrance sizes and structure for specialist design.')

from zipfile import ZipFile,ZIP_DEFLATED
from base64 import b64encode
pages=['PotG-C01','cut','angle2','PotG-C02','angle1','angle3','angle4','lobby','meerkats','side','skunk','hatch','store','run','lookout','tunnel']
html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Garden house | L-shaped review</title>
<style>body{max-width:1100px;margin:auto;padding:3%;background:#eeeee7;color:#193a39;font:18px/1.5 system-ui}img{width:100%;margin:1em 0;box-shadow:0 3px 14px #193a3922}a{color:inherit;margin-right:1em}nav{position:sticky;top:0;background:#faf7ed;padding:.6em}img{scroll-margin-top:6em}</style>
<h1>Garden house · L-shaped review</h1>Concept — not for construction. 13 Dec 2026. C01 P07 · C02 P07 · C03 P08 · tunnel section P02.
<p>11 m across × 7.5 m deep before walls, posts and access. The meerkat room window overlooks the run beside the keeper door. See views 11 and 14. Both outdoor fronts are mesh above timber.</p>'''
html+='<nav>'+''.join(f'<a href="#{i}">{txt}</a>' for i,txt in [('angle2','Garden'),('PotG-C02','Drawings'),('lobby','Interiors'),('run','Meerkat run'),('tunnel','Section')])+'</nav>'
with ZipFile(out/'PotG-C03.zip','w',ZIP_DEFLATED) as pack:
    for i,key in enumerate(pages,1):
        path=Path(key+'.svg') if key.startswith('PotG') else out/(key+('.svg' if key=='tunnel' else '.png'))
        pack.write(path,f'{i:02}-{path.name}')
        mime='svg+xml' if path.suffix=='.svg' else 'png'
        html+=f'<img id="{key}" alt="{key}" src="data:image/{mime};base64,{b64encode(path.read_bytes()).decode()}">'
    (out/'review.html').write_text(html+'</html>',encoding='utf8')
