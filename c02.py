"""PotG clear layouts. Coordinates in metres from the left garden corner.
python3 c02.py [c03|c01] writes the plans and 1.5x PNG proofs.
/tmp/potg3d/bin/python c02.py render c03 (or c01) builds the Cycles views.
Use --check for geometry only or --only=01,04 to render selected views.
C03 includes the shared detail (--only=05).
"""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
M, S, L, I, T, MR, SR = 'Meerkats', 'Skunk', 'Lobby', 'Ronnie (iguana)', 'Tegu', 'Meerkat run', 'Skunk run'
DOOR = (900, 2060)
HEAD = 1950
HEIGHTS = dict(overall=2400, ceiling=2232, mesh=2260, base=750)
BENCH = (2200, 450)
TEGU_SOIL = 300


def layout_data(both):
    left, rear, run_edge = 2.5, 3.5, 3.5
    right, front, entrance = (7.,1.1,4.75) if both else (5.5,1.5,4.5)
    ronnie = 4.75 if both else left
    end = right + 2.5
    rooms = [(0,0,left,rear,M,'#EDF3EF'), (left,0,right,front,L,'#FCFAF3')]
    # Axis 1 fixes y, 0 fixes x. Doors use centre, panels use start and width.
    doors = {'D1':(1,0,entrance),'D2':(0,left,.55),'D3':(0,right,.55),
             'D4':(1,front,5.3 if both else 3.3),'D5':(1,0,1.9),'D6':(0,end,.9)}
    panels = {'W1':(1,0,.12,1.2),'W2':(0,end,1.9,1.2),
              'W5':(1,front,5.85,1.05) if both else (1,front,4.15,1.2)}
    if both:
        rooms.append((left,front,ronnie,rear,T,'#F4DFCE'))
        doors['D7'] = (1,front,4.2)
        panels['W6'] = (1,front,2.6,1.05)
    rooms.extend([(ronnie,front,right,rear,I,'#D4E9E6'), (right,0,end,rear,S,'#EDF3EF'),
                  (end,0,end+1,rear,SR,'#F6EAD5'), (0,-4,run_edge,0,MR,'#F6EAD5')])
    return dict(rooms=rooms, doors=doors, panels=panels,
                heights={k:1.5 if both and k in ('W5','W6') else 1 for k in panels},
                bounds={name:(x,y,u,v) for x,y,u,v,name,_ in rooms},
                runs=[r[:4] for r in rooms if r[4] in (MR,SR)])


C03, C01 = layout_data(True), layout_data(False)


def shots(d):
    both = T in d['bounds']
    a,_,b,front = d['bounds'][L]
    mid = (a+b)/2
    half = d['bounds'][SR][2]/2
    return [('01-lawn',(half+4.9,-13.5,5.8),(half,-.65,.78),33 if both else 36,'lawn'),
            ('02-lobby',(mid,-1.86 if both else -1.3,1.28),(mid,front,1.12),18 if both else 21,'lobby-cut'),
            ('03-reptile-rooms' if both else '03-ronnie',(mid,-.35 if both else -.22,1.34),
             (mid,2.75,1.03),17 if both else 20,'rooms-in'),
            ('04-roof-off',(half,-1.85,17),(half,-.25,.25),44,'roof-off')]


SHOTS_C03, SHOTS_C01 = shots(C03), shots(C01)

# Same wall, leaf and hatch in both layouts. Render once, before the roof cut.
DETAIL = ('meerkat-door-hatch',(2.67,-2.45,1.11),(1.91,0,1.04),22,'door')
HATCH = (.35,.383,.0485)  # Illustrative insert width, height and sill in metres.

GEO_DOOR = r"""
doorwood=mat('Timber door',(.46,.40,.33),.5,'wood')
framewood=mat('Timber casing',(.30,.25,.20),.5,'wood')
def door(axis,c,u,sign=1,hatch=False,signage=None):
    def part(du,z,w,t,h,m,offset):
        return bar(axis,c+sign*offset,u+du,z,w,t,h,m)
    w,h=(v/1000 for v in DOOR)
    for j in (-1,1):
        part(j*(w/2+.024),h/2,.042,.185,h,framewood,0)
    part(0,h+.023,w+.09,.185,.04,framewood,0)
    leaf=part(0,h/2,w,.114,h,doorwood,0)
    if hatch=='D5':
        # D5 has a through-opening in the leaf. Keep the small timber shutter
        # closed in the views, with one surround, hinges and a locking bolt.
        hw,hh,sill=HATCH
        z=sill+hh/2
        cutter=part(0,z,hw+.008,.2,hh+.008,doorwood,0)
        cut=leaf.modifiers.new('Hatch opening','BOOLEAN')
        cut.object=cutter
        cut.operation='DIFFERENCE'
        leaf.modifiers.move(1,0)
        b.context.view_layer.objects.active=leaf
        b.ops.object.modifier_apply(modifier=cut.name)
        data.objects.remove(cutter,do_unlink=True)
        shutter=part(0,z,hw,.12,hh,woods[1],0)
        shutter.name='D5 integral hatch'
        for side in (-1,1):
            for j in (-1,1):
                part(j*(hw/2+.027),z,.044,.023,hh+.01,framewood,.067*side)
                part(0,z+j*(hh/2+.027),hw+.098,.023,.044,framewood,.067*side)
        for level in (z-.113,z+.113):
            part(-.145,level,.131,.021,.032,dark,.078)
            part(-.177,level,.018,.026,.056,bronze,.087)
            for dx in (-.195,-.097):
                part(dx,level,.009,.006,.009,bronze,.09)
        part(.115,z,.114,.018,.053,dark,.069)
        part(.201,z,.041,.021,.053,dark,.088)
        part(.146,z,.142,.023,.014,bronze,.098)
        part(.114,z-.018,.014,.028,.048,bronze,.106)
        part(.114,z-.046,.038,.028,.043,dark,.119)
        part(.114,z-.046,.008,.004,.012,bronze,.134)
    for side in (1,-1):
        part(.357,1.016,.047,.024,.19,bronze,.065*side)
        part(.298,1.04,.154,.049,.025,bronze,.096*side)
        for z in (.24,1.04,1.84):
            part(-.452,z,.021,.024,.105,bronze,.061*side)
        if hatch=='D6':
            # D6 retains the existing low framed panel and bronze catch.
            part(0,.244,.44,.034,.468,doorwood,.069*side)
            part(0,.24,.35,.023,.383,woods[2],.09*side)
            part(0,.388,.155,.033,.03,bronze,.116*side)
            part(.085,.375,.027,.036,.077,bronze,.118*side)
"""

GEO_BODY = r"""
acrylic=mat('Fixed acrylic',(.86,.92,.88),.03)
ap=acrylic.node_tree.nodes['Principled BSDF']
ap.inputs['Transmission Weight'].default_value=.97
ap.inputs['IOR'].default_value=1.49
bounds=layout['bounds']
left,_,right,front_y=bounds[L]
end,_,edge,rear=bounds[SR]
entry=layout['doors']['D1'][2]
mid=(left+right)/2
ceiling=HEIGHTS['ceiling']/1000
box((end/2,rear/2,-.067),(end+.14,rear+.14,.134),earth,0)
shell=set()
before=set(s.objects)
for x in (0,end):
    for y in (0,rear):box((x,y,1.135),(.163,.163,2.27),dark)
    bar(1,x,rear/2,2.23,rear,.204,.095,dark)
for y in (0,rear):bar(0,y,end/2,2.23,end+.16,.204,.095,dark)
def centre(k):
    return layout['doors'][k][2]
def panel(k):
    return (*layout['panels'][k],layout['heights'][k])
# Clad the two walls facing dedicated runs. Split the lining at each opening.
for ref,k,lo,hi,sign in [('W1','D5',0,left,-1),('W2','D6',0,rear,1)]:
    axis,c,start,width,h=panel(ref)
    u=centre(k)
    outside(1-axis,c,lo,start,u if u<start else None,sign,k)
    glazed(*panel(ref))
    outside(1-axis,c,start+width,hi,u if u>start else None,sign,k)
    if sign==1:
        boards(1,c+.056,start,start+width,HEAD/1000-h)
        bar(1,c+.056,start+width/2,2.11,width,.034,.32,woods[2])
        boards(1,c-.056,lo,u-.49,2.22)
        boards(1,c-.056,u+.49,start,2.22)
        boards(1,c-.056,start+width,hi,2.22)
outside(0,0,right,end,None,-1,False)
outside(0,rear,0,end,None,1,False)
outside(1,0,0,rear,None,-1,False)
mark=set(s.objects)
outside(0,0,left,right,centre('D1'),-1,False)
front=set(s.objects)-mark
for k,sign,name in [('D2',1,'MEERKATS'),('D3',-1,'SKUNK')]:
    _,c,u=layout['doors'][k]
    facade(1,c,0,u-.49,0,2.27,wall)
    facade(1,c,u-.49,u+.49,2.08,2.27,wall)
    facade(1,c,u+.49,rear,0,2.27,wall)
    door(1,c,u,sign,False,name)
    boards(1,c-sign*.056,1.05,rear,2.22)
boards(0,rear-.056,0,end,2.23)
boards(1,.056,0,rear,2.22)
boards(0,.056,right,end,2.22)
if T in bounds:
    facade(1,bounds[I][0],front_y,rear,0,2.27,wall)
for rm in (T,I):
    if rm not in bounds:continue
    x0,y0,x1,y1=bounds[rm]
    for x in (x0+.056,x1-.056):boards(1,x,y0,y1,2.22)
    box(((x0+x1)/2,(y0+y1)/2,.045),(x1-x0-.12,y1-y0-.12,.09),sand)
mark=set(s.objects)
for rm,k,ref,title in [(I,'D4','W5','RONNIE'),(T,'D7','W6','TEGU')]:
    if rm not in bounds:continue
    a,y,z,_=bounds[rm]
    start,w=panel(ref)[2:4]
    u=centre(k)
    for l,r in sorted([(start,start+w),(u-.49,u+.49)]):
        facade(0,y,a,l,0,2.27,wall)
        a=r
    facade(0,y,a,z,0,2.27,wall)
    facade(0,y,u-.49,u+.49,2.08,2.27,wall)
    door(0,y,u,-1,False,title)
    glazed(*panel(ref))
rfront=set(s.objects)-mark
shell.update(set(s.objects)-before)
box((mid,front_y/2,.018),(right-left-.10,front_y-.06,.036),floor,.004)
before=set(s.objects)
top=HEIGHTS['overall']/1000
box((end/2,rear/2,top-.075),(end+.31,rear+.42,.15),dark,.012)
box((end/2,rear/2,ceiling+.015),(end,rear,.03),wall)
for x in (left+(right-left)*.3,left+(right-left)*.7):
    box((x,front_y/2,2.21),(1.25,.135,.047),dark)
    box((x,front_y/2,2.18),(1.19,.11,.021),glow)
    area((x,front_y/2,2.12),105,1.2)
roof=set(s.objects)-before
"""

GEO_RUNS = r"""
before=set(s.objects)
for x,y,u,v in layout['runs']:
    grid(0,y,x,u)
    grid(1,u,y,v)
    if y<0:grid(1,x,y,v)
    else:grid(0,v,x,u)
    w,h=u-x,v-y
    box((x+w/2,y+h/2,-.054),(w,h,.1),sand)
    z=HEIGHTS['mesh']/1000
    for j in range(round(w*40)):box((x+j*.025,y+h/2,z),(.002,h,.002),black,0)
    for j in range(round(h*40)):box((x+w/2,y+j*.025,z),(w,.002,.002),black,0)
    for j in range(1,int(h)):box((x+w/2,y+j,2.22),(w,.042,.065),dark)
run_shell=set(s.objects)-before
shell.update(run_shell)
"""

GEO_DRESS = r"""
# Keep a group per room, including the two runs, for a world-space mesh check.
groups={MR:run_props}
water=mat('Water',(.04,.1,.11),.03)
bulb=mat('Heat bulb',(1,.5,.2),light=30)
def lamp(x,y,z,watts):
    mark=set(s.objects)
    box((x,y,(ceiling+z)/2+.03),(.016,.016,ceiling-z-.06),dark)
    oval((x,y,z),(.11,.11,.07),dark)
    oval((x,y,z-.05),(.055,.055,.04),bulb)
    area((x,y,z-.09),watts,.3)
    roof.update(set(s.objects)-mark)
def uv(rm,watts):
    a,y,u,v=bounds[rm]
    x=(a+u)/2
    z=(y+v)/2
    roof.add(box((x,z,2.205),(.12,v-y-.5,.03),glow))
    area((x,z,2.12),watts,.9)
def stack(x,y,top,rx,ry,z=0):
    while top-z>.06:
        h=min(R.uniform(.13,.24),(top-z)/2)
        rock((x,y,z+h),(rx,ry,h+.03))
        z+=2*h

# Fit the rock face, logs and water dish to each room's actual width and depth.
before=set(s.objects)
x0,y0,x1,y1=bounds[I]
def pos(u,v,z):
    return (x0+u*(x1-x0),y0+v*(y1-y0),z)
count=round((x1-x0)/.44)
for j in range(count):
    x=x0+.43+(x1-x0-.86)*j/(count-1)
    top=1.9-.50*j/(count-1)
    stack(x,y1-.36,top,.26,.19)
    spray(x,y1-.53,top,.4)
box((x1-.40,y1-.65,1.6),(.62,1.0,.05),woods[2])
for a,e,r1,r2 in [((.58,.31,.1),(.51,.42,2.0),.12,.07),((.53,.41,1.1),(.78,.63,1.58),.08,.06),
                  ((.18,.56,.1),(.38,.75,1.85),.1,.06),((.38,.74,1.5),(.82,.74,1.58),.055,.055),
                  ((.14,.27,.12),(.49,.22,.17),.1,.09),((.89,.35,.1),(.80,.55,1.57),.09,.065),
                  ((.88,.25,.1),(.86,.35,1.9),.1,.06),((.87,.32,1.0),(.71,.25,1.4),.05,.04)]:
    log(pos(*a),pos(*e),r1,r2)
for u,v in [(.24,.24),(.78,.23),(.29,.4),(.79,.79),(.74,.46)]:spray(*pos(u,v,.09),.5)
rock(pos(.63,.18,.1),(.2,.2,.05))
oval(pos(.63,.18,.15),(.17,.17,.014),water)
for i in range(9):rock(pos(R.uniform(.14,.86),R.uniform(.29,.8),.09),(.12,.12,.06))
uv(I,140)
lamp(x1-.40,y1-.65,2.0,70)
groups[I]=set(s.objects)-before
if T in bounds:
    before=set(s.objects)
    x0,y0,x1,y1=bounds[T]
    soil=TEGU_SOIL/1000
    box(pos(.5,.5,soil/2),(x1-x0-.17,y1-y0-.2,soil),sand,.01)
    for j,h in enumerate([.55,.7,.45]):stack(x0+1.25+.3*j,y1-.31,h+soil,.17,.13,soil)
    log(pos(.23,.62,soil+.19),pos(.73,.71,soil+.19),.19,.19)
    oval(pos(.225,.62,soil+.19),(.028,.14,.14),black)
    rock(pos(.26,.46,soil+.07),(.3,.25,.07))
    rock(pos(.30,.46,soil+.13),(.45,.32,.07))
    px,py,_=pos(.29,.20,soil)
    oval((px,py,soil+.02),(.33,.21,.014),water)
    for k in range(9):
        angle=2*M.pi*k/9
        rock((px+.36*M.cos(angle),py+.23*M.sin(angle),soil+.04),(.11,.09,.05))
    for u,v in [(.23,.80),(.78,.21),(.78,.8),(.25,.65)]:spray(*pos(u,v,soil),.50)
    for i in range(8):rock(pos(R.uniform(.16,.84),R.uniform(.17,.85),soil+.02),(.12,.12,.06))
    uv(T,170)
    lamp(*pos(.30,.46,.93+soil-.18),55)
    log(pos(.15,.75,soil),pos(.13,.5,1.5),.07,.05)
    groups[T]=set(s.objects)-before

cream=mat('Dry stalks',(.81,.72,.58))
bench_pad=mat('Sage upholstery',(.163,.218,.159),.8)
for rm in (MEERKATS,S):
    before=set(s.objects)
    a,_,u,v=bounds[rm]
    x=(a+u)/2
    for i in range(4):
        box((x,v-.48+.112*i,.45),(BENCH[0]/1000,.108,.058),woods[i])
        box((x-.825+i*.55,v-.29,.496),(.532,.394,.052),bench_pad,.023)
    for i in (-.9,.9):box((x+i,v-.3,.21),(.065,.39,.42),dark)
    area((x,2.45,2.08),140,1.25)
    if rm==MEERKATS:
        for j,count in enumerate((2,4,7,9)):
            y=1.55+.37*j
            bank(u-.32,y,.04,.14,count)
            rushes(u-.32,y,.2*count,.27)
        branch(.39,2.64,.04,1.54,.095)
        for j in range(2):log((.19,1.65,.12+j*.17),(.23,2.85,.2+j*.2),.08,.065)
        for y in (1.88,2.42,2.85):rushes(.39,y,.06,.43)
    else:
        for side,step in [(a+.34,1),(u-.37,-1)]:
            for j,count in enumerate((2,3,3,6)):
                y=1.61+.37*j
                bank(side,y,.04,.15,count)
                spray(side,y,.19*count,.31)
            branch(side+.32*step,2.08,.12,1.69,.096)
            for y in (1.8,2.3,2.8):spray(side+.12*step,y,1.69,.48)
        for j in range(9):spray(a+.36+(u-a-.72)*j/8,v-.36,1.8,.37)
        log((a+.2,v-.3,1.9),(u-.2,v-.3,2.02),.084,.065)
    groups[rm]=set(s.objects)-before
before=set(s.objects)
for y in (1.76,2.18,2.57,3.08):
    rock((end+.78,y,.065),(.095,.14,.08))
    spray(end+.75,y,.12,.29)
log((end+.82,1.58,.063),(end+.78,2.78,.068),.063,.08)
for x in (end+.21,end+.73):box((x,3.06,.19),(.045,.58,.38),woods[1])
for i in range(6):box((end+.47,2.81+i*.1,.4),(.59,.096,.04),woods[i%5])
for x in (end+.36,end+.61):spray(x,3.16,.42,.34)
groups[SR]=set(s.objects)-before
"""

GEO_TAIL = r'''
s.render.image_settings.quality=82
s.cycles.device='CPU';s.cycles.samples=SAMPLES;s.cycles.max_bounces=10;s.cycles.adaptive_threshold=.02
s.render.resolution_x=1800;s.render.resolution_y=1125
cam=obj('Review',data.cameras.new('Lens'),(0,0,0));s.camera=cam
shots=SHOTS
out=Path(OUTDIR);out.mkdir(parents=True,exist_ok=True)
for name,eye,target,lens,mode in shots:
    if mode=='door':
        fill=obj('Hatch fill',data.lights.new('Bounce','AREA'),(2.35,-1.45,1.25))
        fill.data.energy=38
        fill.data.size=1.4
        fill.data.color=(1,.88,.71)
        aim(fill,(1.9,0,.25))
    if mode=='lawn':
        # A soft tree line beyond the illustrative hedge, masking the edge
        # of the ground plane. Reuse the foliage meshes without a site model.
        backdrop=[]
        for a in list(s.objects):
            if not a.name.startswith('Boundary foliage'):continue
            for offset,scale in [((-3,3,-.3),(1.3,1.2,1.6)),((-4,5,-.6),(1.6,1.5,2.5))]:
                tree=a.copy();link(tree);tree.location=offset;tree.scale=scale;backdrop.append(tree)
    if mode=='roof-off':
        # Final frame only. Clip the axis-aligned shell boxes in world Z.
        # This cuts the front wall, doors, linings and mesh sides alike.
        # Diffuse daylight makes the narrow side run and feature edges legible.
        sun.location=(1,-2,9)
        aim(sun,(0,0,0))
        sun.data.energy=1.35
        sun.data.angle=.4
        for a in groups[MR]:a.hide_render=False
        bg.inputs[1].default_value=1.25
        for a in shell:
            a.hide_render=False
            if a.type!='MESH' or min(v.co.z+a.location.z for v in a.data.vertices)>=1:
                a.hide_render=True
            else:
                for v in a.data.vertices:v.co.z=min(v.co.z,1-a.location.z)
                a.data.update()
        for a in s.objects:
            if a.type=='LIGHT' and a.data.type=='AREA':a.hide_render=True
    if mode!='roof-off':
        for a in front:a.hide_render=mode in ('lobby-cut','rooms-in')
        for a in rfront:a.hide_render=mode=='rooms-in'
        for a in run_shell | groups[MR]:a.hide_render=mode in ('lobby-cut','rooms-in')
    for a in roof:a.hide_render=mode=='roof-off'
    cam.location=eye;aim(cam,target);cam.data.lens=lens
    folder=out.parent if mode=='door' else out
    s.render.filepath=str((folder/(name+'.jpg')).resolve())
    b.ops.render.render(write_still=True)
    if mode=='door':fill.hide_render=True
    if mode=='lawn':
        for a in backdrop:a.hide_render=True
    print('DONE',name,flush=True)
'''


def verify_scene(layout, scene, bpy, panel_material, door_material, furnishings):
    """Check the actual closed leaves and fixed panels before any camera cuts."""
    bpy.context.view_layer.update()
    meshes = [o for o in scene.objects if o.type == 'MESH']
    panels = [o for o in meshes if o.active_material == panel_material]
    doors = [o for o in meshes if o.active_material == door_material
             and abs(o.dimensions.z-DOOR[1]/1000)<.001
             and abs(max(o.dimensions.x,o.dimensions.y)-DOOR[0]/1000)<.001]
    hatch = scene.objects['D5 integral hatch']
    hw,hh,sill = HATCH
    assert all(abs(a-b)<.001 for a,b in zip(hatch.dimensions,(hw,.12,hh)))
    assert abs(hatch.location.x-layout['doors']['D5'][2])<.001
    assert abs(hatch.location.y-layout['doors']['D5'][1])<.001
    assert abs(hatch.location.z-(sill+hh/2))<.001
    assert hw<DOOR[0]/1000 and 0<sill<sill+hh<DOOR[1]/2000
    for ref,(axis,c,start,w) in layout['panels'].items():
        # visualise.py models the panel inside the nominal frame.
        h = layout['heights'][ref]
        matches = [o for o in panels if abs(o.location[axis]-c)<.001 and
                   abs(o.location[1-axis]-(start+w/2))<.001 and
                   abs(o.dimensions[1-axis]-(w-.104))<.001 and
                   abs(o.dimensions.z-(h-.104))<.001 and abs(o.location.z-(HEAD/1000-h/2))<.001]
        assert len(matches)==1, ref
        panels.remove(matches[0])
    for ref,(axis,c,u) in layout['doors'].items():
        matches = [o for o in doors if abs(o.location[axis]-c)<.001 and
                   abs(o.location[1-axis]-u)<.001 and abs(o.dimensions[1-axis]-DOOR[0]/1000)<.001]
        assert len(matches)==1, ref
        if ref=='D5':
            # A ray through the closed shutter must miss the leaf itself.
            leaf = matches[0]
            centre = leaf.matrix_world.inverted() @ hatch.location
            centre.y = -.2
            assert not leaf.ray_cast(centre,(0,1,0))[0]
            centre.z += hh
            assert leaf.ray_cast(centre,(0,1,0))[0]
        doors.remove(matches[0])
    assert not doors and not panels, 'Unexpected extra door or viewing panel'
    print('Checked solid doors and fixed acrylic panels against plan', flush=True)
    from mathutils import Vector
    for name, group in furnishings.items():
        x,y,u,v = layout['bounds'][name]
        margin = .045 if name in (MR,SR) else .075
        low = (x+margin,y+margin,-.11)
        high = (u-margin,v-margin,HEIGHTS['ceiling']/1000+.001)
        def inside(p):
            return all(l <= a <= h for l,a,h in zip(low,p,high))
        for obj in group:
            if obj.type!='MESH':
                continue
            mat = obj.matrix_world
            if all(inside(mat @ Vector(p)) for p in obj.bound_box):
                continue
            for vert in obj.data.vertices:
                p = mat @ vert.co
                assert inside(p),(name,obj.name,p[:])
        print('Checked furnishing bounds',name,flush=True)


def render(c03=False, c01=False):
    assert c03 != c01, 'Select c03 or c01'
    layout = C03 if c03 else C01
    # The roof-off cut changes the shell, so it must come last.
    views = {'05': DETAIL} if c03 else {}
    views.update({shot[0][:2]:shot for shot in (SHOTS_C03 if c03 else SHOTS_C01)})
    for arg in sys.argv:
        if arg.startswith('--only='):
            selected = arg[7:].split(',')
            assert set(selected) <= views.keys(), selected
            views = {k:v for k,v in views.items() if k in selected}
    shots = list(views.values())
    src = Path('visualise.py').read_text()
    def between(a,b):
        i,j=src.index(a),src.index(b)
        assert i<j
        return src[i:j]
    head = src[:src.index('; glass=mat(')] + '\n' + between('def obj(name,o,loc):','outside(0,0,0,.12')
    head = head.replace('height-.104,glass)', 'height-.104,acrylic)')
    head = head.replace("'/tmp/potg'+tex+'.jpg'", "('/tmp/potgash.jpg' if tex=='wood' else '/tmp/potg'+tex+'.jpg')")
    head = head.replace('(i,.61*i,.36*i)', '(i*.96,i*.93,i*.86)')
    head = head[:head.index('def door(')] + GEO_DOOR + head[head.index('    if signage:'):]
    opts = Path('options.py').read_text()
    outside_src = Path('outdoor.py').read_text()
    props = opts[opts.index('R.seed(727)'):opts.index('def habitat(style)')]
    props = props.replace('if x>6:', 'if x>right:')
    dry = outside_src[outside_src.index('R.seed(314)'):outside_src.index('# Skunk run')]
    parts = [head, between('earth=mat(', 'box((5,1.75,-.067)'), GEO_BODY,
             between('def grid(axis,c,l,r):','for x in (0,3.5):grid'), GEO_RUNS,
             between('import bmesh', 'for i in range(7):\n    x=3.81'), props,
             'before=set(s.objects)',
             between("bark=mat('Bark'", 'for x in [1.75,8.5]:\n    for i in range(18)'),
             between('for j in range(3):\n    y=-2.97','box((5,0,-.175)'), dry,
             'run_props=set(s.objects)-before',
             between('box((5,0,-.175)','import bmesh').replace('(60,60,.26)','(260,260,.26)').replace('5.25+i','entry+i'),
             GEO_DRESS, 'verify_scene(layout,s,b,acrylic,doorwood,groups)']
    parts = [q.replace("for j in range(12):\n    for i in [-1,1]:box((entry+i*.44,-.43-j*.85,-.039),(.867,.839,.065),floor,.006)\n", "") for q in parts]
    assert not any('entry+i*.44' in q for q in parts), 'path not removed'
    g = dict(globals(), MEERKATS=M, layout=layout, SHOTS=shots, SAMPLES=128,
             OUTDIR='renders/PotG-C03' if c03 else 'renders/PotG-C01')
    if '--check' not in sys.argv:
        parts.append(GEO_TAIL)
    for code in parts:
        exec(compile(code,'c02-render','exec'),g)


def plan(code):
    # Reuse the vector plan sheet, including all checked labels, for the standalone files.
    import pack
    pack.export_plan(code)


def plan_c03():
    plan('C03')


if __name__ == '__main__':
    if sys.argv[1:2]==['render']:
        render('c03' in sys.argv[2:], 'c01' in sys.argv[2:])
    else:
        for code in sys.argv[1:] or ['c03','c01']:
            plan(code.upper())
