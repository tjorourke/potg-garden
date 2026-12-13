"""C04 P02 review images. Run with bpy 4.5 and Poly Haven CC0 assets cached in /tmp."""
import bpy as b, random as R, math as M, sys
from mathutils import Vector
from pathlib import Path
from habitat import panes,limbs
R.seed(112)
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene; data=b.data; link=s.collection.objects.link
s.render.engine='CYCLES'; s.cycles.samples=32; s.cycles.use_denoising=True
s.cycles.max_bounces=7; s.cycles.adaptive_threshold=.045
s.render.resolution_x=1800;s.render.resolution_y=1125;s.render.resolution_percentage=100
s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=96
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
def mat(name,c,rough=.5,tex=None,metal=0,light=0):
    m=data.materials.new(name);m.use_nodes=True;t=m.node_tree;n=t.nodes;wire=t.links.new
    p=n.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Roughness'].default_value=rough;p.inputs['Metallic'].default_value=metal
    if light:
        p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=light
    if tex:
        img=n.new('ShaderNodeTexImage');img.image=data.images.load('/tmp/potg'+tex+'.jpg',check_existing=True)
        img.projection='BOX';img.projection_blend=.15
        scale=n.new('ShaderNodeVectorMath');scale.operation='MULTIPLY';scale.inputs[1].default_value={'wood':(1.6,1.6,.22),'bark':(2,2,.9),'rock':(.8,.8,.8)}.get(tex,(.26,.26,.26))
        wire(n.new('ShaderNodeTexCoord').outputs['Object'],scale.inputs[0]);wire(scale.outputs[0],img.inputs[0])
        mul=n.new('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1;mul.inputs[2].default_value=(*c,1)
        wire(img.outputs[0],mul.inputs[1]);wire(mul.outputs[0],p.inputs['Base Color'])
        bump=n.new('ShaderNodeBump');bump.inputs['Distance'].default_value=.005 if tex=='wood' else .07;bump.inputs['Strength'].default_value=.52
        wire(img.outputs[0],bump.inputs['Height']);wire(bump.outputs[0],p.inputs['Normal'])
    return m
dark=mat('Powdercoat',(.026,.034,.038),.35,metal=.38);black=mat('Mesh',(.012,.015,.015),.45,metal=.6)
wall=mat('Warm ivory',(.76,.73,.64));floor=mat('Stone',(.36,.34,.29));bronze=mat('Hardware',(.43,.35,.23),.26,metal=.86)
woods=[mat('Thermal ash',(i,.61*i,.36*i),.54,'wood') for i in (.75,.88,.97,1.09,1.18)]
sand=mat('Earth',(2.2,1.54,.97),.92,'grass');grass=mat('Lawn',(.64,1.06,.49),.92,'lawn')
leaves=[mat('Foliage',(v*.48,v,v*.21),.67) for v in (.055,.105,.15,.23,.29)]
glow=mat('Opal',(1,.82,.59),light=5); glass=mat('Viewing pane',(.91,.98,.98),.055)
glass.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value=.92
glass.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value=(.72,.87,.89,1)
def obj(name,o,loc):
    a=data.objects.new(name,o);link(a);a.location=loc;return a
def mesh(name,verts,faces,material,loc=(0,0,0)):
    m=data.meshes.new(name);m.from_pydata(verts,[],faces);m.materials.append(material);return obj(name,m,loc)
def box(loc,size,m,bevel=.005):
    a=mesh(m.name,[(x*size[0]/2,y*size[1]/2,z*size[2]/2) for z in (-1,1) for y in (-1,1) for x in (-1,1)],[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)],m,loc)
    if bevel:
        mod=a.modifiers.new('Edge','BEVEL');mod.width=bevel;mod.segments=2;mod.harden_normals=True
    return a
def aim(o,to):o.rotation_euler=(Vector(to)-o.location).to_track_quat('-Z','Y').to_euler()
def area(loc,watts,size):
    a=obj('Soft light',data.lights.new('Panel','AREA'),loc);a.data.energy=watts;a.data.size=size;a.data.color=(1,.88,.71)
def bar(axis,c,u,z,w,t,h,m,bv=.004):return box((c,u,z) if axis else (u,c,z),(t,w,h) if axis else (w,t,h),m,bv)
def facade(axis,c,l,r,lo,hi,material):
    if r<=l:return
    bar(axis,c,(l+r)/2,(lo+hi)/2,r-l+.002,.075,hi-lo+.002,material,0)
    if material==wall and lo==0:bar(axis,c,(l+r)/2,.05,r-l,.097,.1,dark)
def boards(axis,c,l,r,h):
    count=max(1,round((r-l)/.115));w=(r-l)/count
    for i in range(count):bar(axis,c,l+w*(i+.5),h/2,w-.004,.034,h,R.choice(woods),.002)
def door(axis,c,u,sign=1,hatch=False,signage=None):
    def part(du,z,w,t,h,m,offset):bar(axis,c+sign*offset,u+du,z,w,t,h,m)
    part(0,1.045,.99,.1,2.09,black,0);part(0,1.032,.903,.114,2.045,dark,0)
    for side in [1,-1]:
        part(.357,1.016,.047,.024,.19,bronze,.065*side);part(.298,1.04,.154,.049,.025,bronze,.096*side)
        for z in (.24,1.04,1.84):part(-.452,z,.021,.024,.105,bronze,.061*side)
        if hatch:
            part(0,.244,.44,.034,.468,black,.069*side);part(0,.24,.35,.023,.383,woods[2],.09*side)
            part(0,.388,.155,.033,.03,bronze,.116*side);part(.085,.375,.027,.036,.077,bronze,.118*side)
    if signage:
        part(0,1.55,.53,.022,.137,woods[4],.069)
        f=data.curves.new('Plaque','FONT');f.body=signage;f.align_x='CENTER';f.align_y='CENTER';f.size=.057;f.extrude=.001;f.materials.append(black)
        a=obj('Room name',f,(c+sign*.082,u,1.55) if axis else (u,c+sign*.082,1.55));a.rotation_euler=(M.pi/2,0,sign*M.pi/2 if axis else 0)
def glazed(axis,c,start,width,height):
    # habitat stores the fixed coordinate; bar() takes the direction along the wall.
    axis=1-axis
    lo=1.95-height;end=start+width;mid=(start+end)/2
    facade(axis,c,start,end,0,lo,wall);facade(axis,c,start,end,1.95,2.27,wall)
    if c==0:
        boards(axis,-.056,start,end,lo);bar(axis,-.056,mid,2.11,width,.034,.32,woods[2]);bar(axis,-.07,mid,.052,width,.032,.104,dark)
    for pos in (start+.0275,end-.0275):bar(axis,c,pos,(lo+1.95)/2,.055,.18,height,dark)
    for z in (lo+.0275,1.9225):bar(axis,c,mid,z,width,.18,.055,dark)
    bar(axis,c,mid,(lo+1.95)/2,width-.104,.018,height-.104,glass)
    bar(axis,c,mid,lo,width+.02,.24,.035,bronze)
def partition(axis,c,l,r,u,sign,name,pane):
    facade(axis,c,l,u-.49,0,2.27,wall);facade(axis,c,u-.49,u+.49,2.08,2.27,wall)
    start,w=pane[2:4];facade(axis,c,u+.49,start,0,2.27,wall);door(axis,c,u,sign,False,name)
    glazed(*pane);facade(axis,c,start+w,r,0,2.27,wall)
def outside(axis,c,l,r,u,sign,hatch):
    spans=[(l,r)] if u is None else [(l,u-.49),(u+.49,r)]
    for a,bx in spans:
        facade(axis,c,a,bx,0,2.27,wall);boards(axis,c+sign*.056,a,bx,2.27)
        bar(axis,c+sign*.07,(a+bx)/2,.052,bx-a,.032,.104,dark)
    if u is not None:
        facade(axis,c,u-.49,u+.49,2.08,2.27,wall);bar(axis,c+sign*.055,u,2.17,1,.042,.19,dark);door(axis,c,u,sign,hatch)
outside(0,0,0,.12,None,-1,False);outside(0,0,1.92,3.5,2.5,-1,True)
outside(0,0,7,7.6,None,-1,False);outside(0,0,9.4,10,None,-1,False)
for pane in panes[:2]:glazed(*pane)
before=set(s.objects);outside(0,0,3.5,7,5.25,-1,False);front=set(s.objects)-before
outside(0,3.5,0,10,None,1,False);outside(1,0,0,3.5,None,-1,False);outside(1,10,0,3.5,.9,1,True)
partition(1,3.5,0,3.5,.55,1,'MEERKATS',panes[2]);partition(1,7,0,3.5,.55,-1,'SKUNK',panes[3])
before=set(s.objects);partition(0,1.5,3.5,7,5.25,-1,'RONNIE',panes[4]);iguana_front=set(s.objects)-before
before=set(s.objects)
box((5,1.75,2.33),(10.31,3.92,.15),dark,.012);box((5,1.75,2.247),(10,3.5,.03),wall)
roof=set(s.objects)-before
earth=mat('Sandy ochre',(.46,.279,.14),.86)
t=earth.node_tree;noise=t.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=7;noise.inputs['Detail'].default_value=6
t.links.new(t.nodes.new('ShaderNodeTexCoord').outputs['Object'],noise.inputs['Vector']);ramp=t.nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].color=(.154,.072,.031,1);ramp.color_ramp.elements[1].color=(.58,.395,.209,1)
t.links.new(noise.outputs['Fac'],ramp.inputs[0]);t.links.new(ramp.outputs[0],t.nodes['Principled BSDF'].inputs['Base Color'])
box((5,1.75,-.067),(10.14,3.64,.134),earth,0)
for x in [0,10]:
    for y in [0,3.5]:box((x,y,1.135),(.163,.163,2.27),dark)
for x in [.12,1.92,7.6,9.4]:bar(0,-.092,x,1.45,.077,.056,1.088,dark)
for x in [1.02,8.5]:
    bar(0,-.093,x,1.95,1.876,.055,.076,dark);bar(0,-.094,x,.946,1.89,.172,.076,dark)
for y in [0,3.5]:bar(0,y,5,2.23,10.16,.204,.095,dark)
for x in [0,10]:bar(1,x,1.75,2.23,3.5,.204,.095,dark)
# Vertical wall linings with continuous backing. The lobby and its partitions are independent.
for l,r in [(0,3.5),(7,10)]:
    boards(0,3.444,l,r,2.23)
    for j in range(9):bar(0,3.422,(l+r)/2,1.87+j*.038,r-l,.018,.027,woods[j%5])
    for j in range(15):
        xx=l+(r-l)*(j+.5)/15
        if not 1.88<xx<3.12:bar(0,.055,xx,2.113,(r-l)/15-.004,.032,.303,woods[2])
    for j in range(11):bar(0,(j+.5)*3.5/11,(l+r)/2,2.192,r-l,.056,.072,woods[1])
for x,a,bx in [(.056,0,3.5),(3.444,1.425,3.5),(7.056,1.425,3.5),(9.944,1.4,3.5),(9.944,0,.4)]:boards(1,x,a,bx,2.22)
for a,bx,h in [(0,.12,2.22),(.12,1.92,.94),(1.92,2.0,2.22),(3,3.5,2.22),(7,7.6,2.22),(7.6,9.4,.94),(9.4,10,2.22)]:boards(0,.056,a,bx,h)
for x in [3.444,7.056]:
    boards(1,x,1.05,1.425,1.03);bar(1,x,1.25,2.09,.4,.034,.26,woods[1]);bar(1,x,.55,2.16,.99,.034,.13,woods[2])
for x in [1.75,8.5]:
    for j in range(15):bar(0,3.394,x-.99+j*.1415,1.092,.135,.028,1.34,woods[1])
    bar(0,3.375,x,1.12,2.17,.026,.031,woods[4])
before=set(s.objects)
for x,y in [(1.75,1.75),(5.25,.75),(5.25,2.5),(8.5,1.75)]:
    if x==5.25:box((x,y,2.21),(1.25,.135,.047),dark);box((x,y,2.18),(1.19,.11,.021),glow)
    area((x,y,2.13),100 if x==5.25 else 128,1.26)
roof.update(set(s.objects)-before)
for x in [1.75,8.5]:
    for i in range(4):box((x,3.02+.112*i,.45),(2.2,.108,.058),woods[i])
    for i in [-.9,.9]:box((x+i,3.2,.21),(.065,.39,.42),dark)
def grid(axis,c,l,r):
    n=round(r-l)
    bar(axis,c,(l+r)/2,.355,r-l,.023,.79,woods[0],0)
    boards(axis,c,l,r,.75)
    for j in range(n+1):bar(axis,c,l+j*(r-l)/n,1.135,.067,.086,2.27,dark)
    for z in [.035,.75,2.23]:bar(axis,c,(l+r)/2,z,r-l,.082,.07,dark)
    for j in range(1,int((r-l)*40)):bar(axis,c,l+j*.025,1.49,.002,.002,1.48,black,0)
    for j in range(1,60):bar(axis,c,(l+r)/2,.75+j*.025,r-l,.002,.002,black,0)
for x in (0,3.5):grid(1,x,-4,0)
grid(0,-4,0,3.5);grid(0,0,10,11);grid(0,3.5,10,11);grid(1,11,0,3.5)
for x,y,w,h in [(0,-4,3.5,4),(10,0,1,3.5)]:
    box((x+w/2,y+h/2,-.054),(w,h,.1),sand)
    for j in range(int(w*40)):box((x+j*.025,y+h/2,2.26),(.002,h,.002),black,0)
    for j in range(int(h*40)):box((x+w/2,y+j*.025,2.26),(w,.002,.002),black,0)
    for j in range(1,int(h)):box((x+w/2,y+j,2.22),(w,.042,.065),dark)
bark=mat('Bark',(1.12,.85,.65),.87,'bark')
def log(a,bp,r1,r2):
    v=Vector(bp)-Vector(a);n=15;vs=[];fs=[]
    for z,radius in [(-v.length/2,r1),(v.length/2,r2)]:
        for i in range(n):
            angle=i*2*M.pi/n;rad=radius*R.uniform(.9,1.1);vs.append((rad*M.cos(angle),rad*M.sin(angle),z))
    for i in range(n):fs.append((i,(i+1)%n,n+(i+1)%n,n+i))
    fs.extend([tuple(reversed(range(n))),tuple(range(n,n*2))]);o=mesh('Forked log',vs,fs,bark,Vector(a)+v/2);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
for limb in limbs:log(*limb)
for x in [1.75,8.5]:
    for i in range(18):box((x-.9975+i*.11735,3.41,1.08),(.116,.018,1.32),R.choice(woods))
for j in range(3):
    y=-2.97+j*.72;box((.48,y,.069),(.61,.71,.15),woods[2]);box((.48,y,.162),(.66,.698,.045),dark);box((.48,y,.188),(.12,.052,.01),bronze)
for y in [-2.95,-1.49]:box((.89,y,.12),(.21,.38,.24),woods[1]);box((1,y,.088),(.015,.267,.18),black)
box((5,0,-.175),(60,60,.26),grass)
for j in range(12):
    for i in [-1,1]:box((5.25+i*.44,-.43-j*.85,-.039),(.867,.839,.065),floor,.006)
# Layered foliage along an illustrative boundary, not a survey.
for j in range(5):
    vs=[];fs=[]
    for k in range(18000):
        t=R.uniform(-13,31);x,y=(R.uniform(-2,-1.1),t+1) if t<4 else (t-7,R.uniform(4.58,5.6))
        z=R.uniform(.05,2.6+.24*M.sin(t)+.11*M.cos(t*3));a=R.uniform(0,6.28);q=R.uniform(.045,.145);u=q*M.cos(a);v=q*M.sin(a);i=len(vs)
        vs.extend([(x-u,y-v,z-.04),(x-v*.53,y+u*.53,z),(x+u,y+v,z+R.uniform(-.1,.14)),(x+v*.53,y-u*.53,z+.02)]);fs.append((i,i+1,i+2,i+3))
    mesh('Boundary foliage',vs,fs,leaves[j])
box((8,5.5,1),(22,.13,2.24),leaves[0]);box((-2,0,1),(.13,25,2.15),leaves[0])
s.world=data.worlds.new('Garden');s.world.use_nodes=True;t=s.world.node_tree;env=t.nodes.new('ShaderNodeTexEnvironment');env.image=data.images.load('/tmp/potgsky.hdr');bg=t.nodes.get('Background');t.links.new(env.outputs[0],bg.inputs[0]);bg.inputs[1].default_value=.68
sun=obj('Afternoon',data.lights.new('Daylight','SUN'),(6,-8,9));sun.data.energy=3;sun.data.angle=.13;sun.data.color=(1,.88,.71);aim(sun,(0,0,0))
import bmesh
def oval(pt,rad,m,rock=False):
    bm=bmesh.new();bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1)
    if rock:
        for v in bm.verts:
            v.co*=R.uniform(.94,1.06)/max(abs(k) for k in v.co)**.57
    me=data.meshes.new(m.name);bm.to_mesh(me);bm.free();me.materials.append(m)
    for f in me.polygons:f.use_smooth=not rock
    o=obj(m.name,me,pt);o.scale=rad;return o
def limb(a,end,r,m):
    v=Vector(end)-Vector(a);o=oval(Vector(a)+v/2,(r,r,v.length/2+r*.57),m);o.rotation_euler=v.to_track_quat('Z','Y').to_euler()
def spray(x,y,z,length):
    for i in range(27):
        a=R.random()*6.283;v=Vector((M.sin(a),M.cos(a),0));cross=Vector((-v.y,v.x,0));h=R.uniform(.5,1)*length
        pts=[];faces=[]
        for j in range(9):
            u=j/8;w=h*.078*M.sin(u*M.pi)**.6;mid=Vector((x,y,z))+v*(u*h*.65)+Vector((0,0,h*(1.65*u-1.28*u*u)))
            pts.extend([mid+cross*w,mid+Vector((0,0,w*.3)),mid-cross*w]);k=j*3
            if j:faces.extend([(k-3,k-2,k+1,k),(k-2,k-1,k+2,k+1)])
        mesh('Leaves',pts,faces,R.choice(leaves))
stone=[mat('Limestone',(k,k*.87,k*.73),.92,'rock') for k in (.77,1,1.25)]
def rock(p,size):
    o=oval(p,size,R.choice(stone),True);o.rotation_euler=(R.uniform(-.13,.13),R.uniform(-.14,.14),R.uniform(-.17,.17))
for i in range(7):
    x=3.81+.48*i;z=0
    while z<1.62+.36*M.cos(i):
        h=R.uniform(.14,.31);rock((x,3.24,z+h),(.30,R.uniform(.18,.34),h+.04));z+=2*h
    spray(x,3.02,min(z,1.86),.47)
for x,z in [(4.22,.41),(4.51,.78),(5.08,1.12),(6.28,1.36)]:
    rock((x,2.88,z),(.48,.34,.118));spray(x-.3,2.84,z+.09,.42)
for i in range(22):rock((R.uniform(3.8,6.65),R.uniform(2.52,3.1),.09),(.19,.21,.12))
box((5.25,2.5,.038),(3.36,1.85,.075),sand)
for a,end,r1,r2 in [((3.95,2.15,.08),(5.42,2.4,1.15),.155,.128),((5.42,2.4,1.15),(6.61,2.7,1.49),.13,.109),((5.03,2.33,.87),(4.34,2.64,1.49),.09,.056),((6.62,2.22,.1),(6.11,2.57,1.33),.13,.1),((6.23,2.47,1.04),(5.52,2.74,.58),.09,.05)]:log(a,end,r1,r2)
for x,y in [(3.91,2.15),(6.58,2.14),(5.3,2.91),(4.01,2.77),(6.41,2.79)]:spray(x,y,.1,.72)
area((5.98,2.45,2.09),64,.54)
# Shallow perimeter habitat dressing. The middle is kept free for the session test.
for x,side in [(.35,1),(9.66,-1)]:
    if side==1:before_border=set(s.objects)
    for j in range(6):
        rock((x,1.75+j*.185,.13),(.225,.165,R.uniform(.1,.19)))
    log((x,1.87,.19),(x,2.43,.62),.12,.094);log((x,2.34,.54),(x+.19*side,2.68,.82),.087,.059)
    for y in (1.8,2.34,2.78):spray(x,y,.23,.43)
    for i in range(5):rock((x-.18*side,2.43,.17+i*.29),(.135,.46,.17))
    if side==1:meerkat_border=set(s.objects)-before_border
for x in [1.75,8.5]:
    box((x,3.401,1.83),(2.19,.055,.046),dark);box((x,3.387,1.796),(2.1,.032,.018),glow)
    for i in range(4):box((x-.825+i*.55,3.21,.496),(.532,.394,.052),mat('Sage upholstery',(.163,.218,.159),.8),.023)
    area((x,2.45,2.08),75,1.25)
# Matte gallery figures for testing relative scale, not surveyed people.
skin=mat('Clay',(.57,.36,.23));hair=mat('Umber',(.053,.028,.018));denim=mat('Indigo',(.052,.086,.12));cream=mat('Canvas',(.81,.72,.58))
tees=[mat('Cloth',c,.87) for c in [(.34,.13,.08),(.16,.32,.35),(.68,.42,.14),(.48,.42,.34),(.085,.17,.125)]]
def person(x,y,i):
    standing=i==4;z=.91 if standing else .595;scale=[1,.86,.93,.98,1][i]
    def pt(a,b,h):
        if standing:a,b=-b,a
        return (x+a*scale,y+b*scale,z+h*scale)
    def shape(a,b,h,w,d,t,m):oval(pt(a,b,h),(w*scale,d*scale,t*scale),m)
    shape(0,0,.244,.207,.144,.316,tees[i]);shape(0,0,.55,.061,.067,.11,skin)
    shape(0,-.021,.68,.102,.11,.135,skin);shape(0,.001,.745,.107,.11,.086,hair)
    shape(0,-.127,.664,.018,.02,.026,skin)
    for sign in [-1,1]:
        shape(sign*.037,-.123,.694,.009,.007,.009,hair)
        shape(sign*.1,-.014,.678,.016,.024,.031,skin)
        a=sign*.095;knee=pt(a,-.04 if standing else -.41,-.41 if standing else -.01);foot=(knee[0],knee[1],.102)
        limb(pt(a,0,0),knee,.089,denim);limb(knee,foot,.068,denim)
        oval((foot[0]+(.05 if standing else 0),foot[1]-(0 if standing else .055),.066),(.135,.061,.058) if standing else (.064,.135,.058),cream)
        elbow=pt(sign*.212,-.054,.14);hand=pt(sign*.11,-.304,.29 if standing else .096)
        limb(pt(sign*.17,0,.415),elbow,.066,tees[i]);limb(elbow,hand,.045,skin);oval(hand,(.043,.066,.04),skin)
tan=mat('Ochre',(.46,.25,.106));fur=mat('Soft black',(.017,.016,.014));green=mat('Jade',(.16,.31,.062))
def meerkat(x,y):
    oval((x,y,.157),(.064,.066,.15),tan);oval((x,y-.041,.18),(.045,.032,.115),cream);oval((x,y,.311),(.062,.058,.056),tan)
    limb((x,y,.06),(x+.16,y+.16,.014),.016,tan)
    for sign in (-1,1):
        oval((x+.026*sign,y-.05,.323),(.018,.014,.016),fur);oval((x+.056*sign,y,.323),(.012,.012,.015),hair)
        limb((x+.049*sign,y,.238),(x+.029*sign,y-.075,.181),.013,tan);oval((x+.034*sign,y-.02,.024),(.025,.05,.023),hair)
    oval((x,y-.068,.3),(.023,.025,.018),cream);oval((x,y-.092,.304),(.01,.008,.008),black)
def skunk(x,y):
    oval((x,y,.16),(.22,.127,.126),fur);oval((x-.196,y-.044,.144),(.106,.091,.087),fur)
    oval((x-.281,y-.079,.12),(.055,.053,.044),fur);limb((x-.245,y-.08,.209),(x-.113,y,.243),.017,cream)
    for k in [-1,1]:
        limb((x-.16,y+.045*k,.231),(x+.15,y+.075*k,.257),.024,cream)
        for u in [-.133,.128]:limb((x+u,y+k*.062,.126),(x+u-.024,y+k*.062,.028),.034,fur)
        oval((x-.214,y-.044+k*.079,.17),(.011,.01,.012),bronze)
    limb((x+.165,y,.18),(x+.34,y,.47),.096,fur);limb((x+.34,y,.47),(x+.53,y,.522),.099,fur);limb((x+.26,y-.067,.346),(x+.51,y-.075,.525),.031,cream)
before=set(s.objects)
if __name__=='__main__':
    for x in [1.75,8.5]:
        for i in range(4):person(x-.825+i*.55,3.16,i)
    person(.87,2.03,4);person(7.48,2.04,4)
for pos in [(1.44,1.76),(1.79,1.48),(2.07,1.82),(2.38,1.56)]:meerkat(*pos)
skunk(8.43,1.65);session=set(s.objects)-before
cam=obj('Review',data.cameras.new('Lens'),(0,0,0));s.camera=cam
shots=[('01-lawn',(13,-12,4.8),(5,-.68,1),35),('02-terrace',(5.25,-13.7,1.68),(5.25,-1,1.23),32),('03-overhead',(10,-11,13),(5.3,-.38,.93),40),('04-lobby',(5.25,-1.32,1.33),(5.25,1.5,1.18),15),('05-meerkats',(.28,2.82,1.4),(2.57,.34,1.01),19),('06-skunk',(8.5,2.87,1.42),(8.5,0,1),16),('07-lookout',(3.25,-3.82,1.67),(1.49,-1.32,.85),18),('08-door',(7.32,1.25,1.18),(10,.96,1.02),24)]
shots[2]=('03-overhead',(8,-12,10),(5.25,-.25,.9),36)
shots.append(('09-open-roof',(5.1,-12,13),(5.25,-.45,.9),38))
shots.append(('10-ronnie',(5.25,.42,1.25),(5.25,2.75,1.05),19))
shots.append(('11-front-check',(5.15,-10,2.7),(5.15,0,1.26),29))
for x,key,w in [(1.75,'meerkats',18),(8.5,'skunk',17)]:
    for tag in ['room','session']:
        shots.append((key+'-'+tag,(x+.16,.115,1.14),(x,2.56,.56),w))
Path('renders').mkdir(exist_ok=True)
if 'check' in sys.argv:
    b.context.view_layer.update();g=b.context.evaluated_depsgraph_get();missing=[]
    for length,origin,direction in [(10,lambda u,z:(u,-.19,z),(0,1,0)),(10,lambda u,z:(u,3.69,z),(0,-1,0)),(3.5,lambda u,z:(-.19,u,z),(1,0,0)),(3.5,lambda u,z:(10.19,u,z),(-1,0,0))]:
        for i in range(int(length*50)):
            for j in range(113):
                p=origin(.01+i*.02,.01+j*.02)
                if not s.ray_cast(g,p,direction,distance=.31)[0]:missing.append(p)
    print('Exterior wall check:',len(missing),'missing samples',missing[:10]);assert not missing
    for axis,c,start,w,h in panes:
        pane=next(o for o in s.objects if o.name.startswith('Viewing pane') and abs(o.location[axis]-c)<.001 and abs(o.location[1-axis]-start-w/2)<.001)
        assert abs(pane.dimensions[axis]-.018)<.001 and abs(pane.dimensions[1-axis]-w+.104)<.001
for name,eye,target,lens in (shots if __name__=='__main__' else []):
    if len(sys.argv)>1 and name[:2] not in sys.argv[1:] and name not in sys.argv[1:]:continue
    for a in session:a.hide_render=not name.endswith('session')
    for a in iguana_front:a.hide_render=name=='10-ronnie'
    for a in front:a.hide_render=name=='04-lobby'
    for a in roof:a.hide_render=name=='09-open-roof'
    cam.location=eye;aim(cam,target);cam.data.lens=lens
    s.render.filepath=str(Path('renders',name+'.jpg').resolve());b.ops.render.render(write_still=True)
