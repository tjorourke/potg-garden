"""PotG-C02 P01 and PotG-C03 P01, tegu and iguana designs. 13 Dec 2026. Concept, not for construction.

  python3 c02.py                          writes PotG-C02.svg (clear plan, metres)
  python3 c02.py c03                      writes PotG-C03.svg, the narrower top
  /tmp/potg3d/bin/python c02.py render    Cycles pictures into renders/PotG-C02/
  /tmp/potg3d/bin/python c02.py render c01    builder views for PotG-C01/
  /tmp/potg3d/bin/python c02.py render c03    builder views for PotG-C03/
  Add --check to validate the scene without rendering, or --only=01,04 for selected shots.

Doors are solid. Viewing panels are acrylic, not glass.

The render path reuses the materials, helpers and habitat dressing in
visualise.py, so keep the markers below intact. Clear grid, garden wall at y=0,
rear wall y=3.5, walls modelled as thin slabs. PotG-C01 stays the iguana-only
design. Use render c01 or render c03 for the builder pack (128 samples).
The older visualise.py standalone scene predates these openings.
"""
import sys
from habitat import panes as legacy_panes
from pathlib import Path

# ---- clear layout, metres ----
LEFT, SPLIT, RIGHT, FRONT, REAR = 2.5, 4.75, 7.0, 1.1, 3.5
ROOMS = [(0,0,LEFT,REAR,'Meerkats','#EDF3EF'), (LEFT,0,RIGHT,FRONT,'Lobby','#EDF3EF'),
         (LEFT,FRONT,SPLIT,REAR,'Tegu','#F4DFCE'), (SPLIT,FRONT,RIGHT,REAR,'Ronnie (iguana)','#D4E9E6'),
         (RIGHT,0,10,REAR,'Skunk','#EDF3EF'), (10,0,11,REAR,'Skunk run','#F6EAD5'),
         (0,-4,3.5,0,'Meerkat run','#F6EAD5')]
# axis 1 = wall along x at y=c, axis 0 = wall along y at x=c; (axis, c, from, to)
WALLS = [(1,0,0,LEFT),(1,0,LEFT,RIGHT),(1,0,RIGHT,10),(1,REAR,0,10),(0,0,0,REAR),(0,10,0,REAR),
         (0,LEFT,0,REAR),(0,RIGHT,0,REAR),(0,SPLIT,FRONT,REAR),(1,FRONT,LEFT,RIGHT)]
DOORS = {'D1':(1,0,5.25),'D2':(0,LEFT,.55),'D3':(0,RIGHT,.55),'D4':(1,FRONT,5.3),'D7':(1,FRONT,4.2),
         'D5':(1,0,1.9),'D6':(0,10,.9)}                          # 900 leaves, centres
GLASS = {'W1':(1,0,.12,1.2),'W2':(1,0,7.6,1.8),     # fixed panes, start, width
         'W5':(1,FRONT,5.85,1.05),'W6':(1,FRONT,2.6,1.05)}
BENCHES = [(.15,3.0),(7.4,3.0)]


def plan():
    S, X0, Y0 = 56, 70, 160
    X = lambda v: X0 + S*v
    Y = lambda v: Y0 + S*(REAR - v)
    o = []
    add = o.append
    add('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="760" viewBox="0 0 1280 760" font-family="Arial,sans-serif" fill="#193B3C">')
    add('<title>PotG-C02 P01 | Tegu and iguana, clear plan</title><desc>Concept, not for construction</desc>')
    add('<rect width="1280" height="760" fill="#fff"/>')
    add('<text x="40" y="44" font-size="14" font-weight="bold" fill="#536967">POTG  /  GARDEN ANIMAL HOUSE  /  C02  /  P01  /  13 DEC 2026</text>')
    add('<text x="40" y="82" font-size="30" font-weight="bold">Tegu and iguana   /   equal split, one solid door and one acrylic panel per reptile</text>')
    add('<line x1="40" y1="96" x2="1240" y2="96" stroke="#193B3C" stroke-width="2"/>')
    for l,b,r,t,name,col in ROOMS:
        add(f'<rect x="{X(l):.1f}" y="{Y(t):.1f}" width="{S*(r-l):.1f}" height="{S*(t-b):.1f}" fill="{col}"/>')
    for x0,y0 in BENCHES:
        add(f'<rect x="{X(x0):.1f}" y="{Y(y0+.45):.1f}" width="{S*2.2:.1f}" height="{S*.45:.1f}" fill="#DBC29F"/>')
    for l,b,r,t,name,col in ROOMS:
        cx, cy = X((l+r)/2), Y((b+t)/2)
        if name == 'Lobby': cx, cy = X(4.75), cy-6
        if name == 'Meerkat run': cy = Y(-.6)
        wide = (r-l) > .9 and (t-b) > .9
        if name == 'Skunk run':
            add(f'<text x="{cx:.1f}" y="{cy:.1f}" font-size="12" font-weight="bold" text-anchor="middle" transform="rotate(-90 {cx:.1f} {cy:.1f})">Skunk run  1000 × 3500</text>')
            continue
        if name == 'Lobby':
            add(f'<text x="{X(3.6):.1f}" y="{Y(0)-9:.1f}" font-size="13" font-weight="bold" text-anchor="middle">Lobby  4500 × 1100</text>')
            continue
        add(f'<text x="{cx:.1f}" y="{cy-3:.1f}" font-size="15" font-weight="bold" text-anchor="middle">{name}</text>')
        add(f'<text x="{cx:.1f}" y="{cy+15:.1f}" font-size="13" text-anchor="middle" fill="#536967">{round((r-l)*1000)} × {round((t-b)*1000)}</text>')
    for a,c,l,r in WALLS:
        if a: add(f'<line x1="{X(l):.1f}" y1="{Y(c):.1f}" x2="{X(r):.1f}" y2="{Y(c):.1f}" stroke="#193B3C" stroke-width="3.5"/>')
        else: add(f'<line x1="{X(c):.1f}" y1="{Y(l):.1f}" x2="{X(c):.1f}" y2="{Y(r):.1f}" stroke="#193B3C" stroke-width="3.5"/>')
    for x0,y0,x1,y1 in [(0,-4,3.5,0),(10,0,11,3.5)]:
        add(f'<rect x="{X(x0):.1f}" y="{Y(y1):.1f}" width="{S*(x1-x0):.1f}" height="{S*(y1-y0):.1f}" fill="none" stroke="#193B3C" stroke-width="2.5" stroke-dasharray="7 4"/>')
    def seg(a,c,u,w,col,label,dy=-6):
        if a: x1,y1,x2,y2 = X(u),Y(c),X(u+w),Y(c); lx,ly = (x1+x2)/2, y1+dy
        else: x1,y1,x2,y2 = X(c),Y(u),X(c),Y(u+w); lx,ly = x1+(-16 if label=='W3' else 12), (y1+y2)/2+4
        add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="7"/>')
        add(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="12" font-weight="bold" fill="{col}" text-anchor="middle">{label}</text>')
    for k,(a,c,u) in DOORS.items(): seg(a,c,u-.45,.9,'#994524',k, 17 if k in ('D1','D4') else -7)
    for k,(a,c,u,w) in GLASS.items(): seg(a,c,u,w,'#187B96',k, 15 if c==FRONT else -7)
    def dim(x1,y1,x2,y2,txt):
        add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#536967" stroke-width="1"/>')
        tx,ty = (x1+x2)/2, (y1+y2)/2
        if x1 == x2: add(f'<text x="{tx-6:.1f}" y="{ty:.1f}" font-size="12" fill="#536967" text-anchor="middle" transform="rotate(-90 {tx-6:.1f} {ty:.1f})">{txt}</text>')
        else: add(f'<text x="{tx:.1f}" y="{ty-5:.1f}" font-size="12" fill="#536967" text-anchor="middle">{txt}</text>')
    dim(X(0),Y(REAR)-34,X(11),Y(REAR)-34,'11 000')
    for a,b in zip([0,LEFT,SPLIT,RIGHT,10],[LEFT,SPLIT,RIGHT,10,11]): dim(X(a),Y(REAR)-12,X(b),Y(REAR)-12,str(round((b-a)*1000)))
    dim(X(0)-22,Y(REAR),X(0)-22,Y(-4),'7500')
    add(f'<text x="{X(5.25):.1f}" y="{Y(0)+44:.1f}" font-size="13" text-anchor="middle" fill="#536967">Lawn entrance</text>')
    add(f'<text x="{X(0):.1f}" y="{Y(-4)+24:.1f}" font-size="12" fill="#536967">1:50 at A3.  Run features indicative.  Rear boundary at top, north unverified.</text>')
    notes = [('Sizes (clear, mm)', ['Meerkats 2500 × 3500 (owner minimum turned through 90°)','Lobby 4500 × 1100, one straight front for both reptiles','Tegu 2250 × 2400 · Ronnie 2250 × 2400, solid divider centred','Skunk 3000 × 3500 · skunk run 1000 × 3500 · meerkat run 3500 × 4000','Deep L unchanged: 11 × 7.5 m, 52.5 m² clear']),
             ('Access and viewing', ['Close D1 before opening any inner door','Ronnie: walk-in D4 (900) plus acrylic panel W5, 1050 × 1500','Tegu: solid lockable keeper door D7 (900) plus acrylic','panel W6, 1050 × 1500, mirroring Ronnie across the divider','Skunk lobby pane removed. No glass and no door vision panels']),
             ('Welfare flags', ['Ronnie 2250 long is BELOW the 10 ft (3048) adult iguana','guidance, and well below BSAVA 12 ft. It was 3500 × 2000.','Tegu 2250 × 2400 meets the owner test 2400 × 1200 × 1200','only by length. Ceiling underside 2232, usable height unknown.','Exotics specialist review needed before this is accepted']),
             ('Check before building', ['Acrylic panel fixing, locks, scratch resistance and cold bridging','Door swings and keeper movement in the 1100 deep lobby','Rotated meerkat minimum, sessions, external fit and approvals','Concept, not for construction.'])]
    y = 150
    for title, rows in notes:
        add(f'<text x="770" y="{y}" font-size="15" font-weight="bold" fill="#994524">{title}</text>')
        for i,row in enumerate(rows): add(f'<text x="770" y="{y+20+17*i}" font-size="13">{row}</text>')
        y += 20 + 17*len(rows) + 22
    add('<line x1="770" y1="705" x2="800" y2="705" stroke="#994524" stroke-width="7"/><text x="808" y="709" font-size="12">Keeper / entrance door</text>')
    add('<line x1="960" y1="705" x2="990" y2="705" stroke="#187B96" stroke-width="7"/><text x="998" y="709" font-size="12">Acrylic viewing panel</text>')
    add('<text x="40" y="740" font-size="14" font-weight="bold" fill="#994524">Concept — not for construction</text>')
    add('</svg>')
    Path('PotG-C02.svg').write_text('\n'.join(o), encoding='utf-8')
    print('wrote PotG-C02.svg')


GEO_HELPERS = r'''
acrylic=mat('Acrylic viewing panel',(.9,.95,.93),.03)
ap=acrylic.node_tree.nodes['Principled BSDF'];ap.inputs['Transmission Weight'].default_value=.97;ap.inputs['Base Color'].default_value=(.86,.92,.88,1)
def plaque(axis,c,u,sign,text,z=1.55):
    bar(axis,c+sign*.069,u,z,.53,.022,.137,woods[4])
    f=data.curves.new('Plaque','FONT');f.body=text;f.align_x='CENTER';f.align_y='CENTER';f.size=.057;f.extrude=.001;f.materials.append(black)
    a=obj('Room name',f,(c+sign*.082,u,z) if axis else (u,c+sign*.082,z));a.rotation_euler=(M.pi/2,0,sign*M.pi/2 if axis else 0)
def side_wall(c,u,sign,name):
    facade(1,c,0,u-.49,0,2.27,wall);facade(1,c,u-.49,u+.49,2.08,2.27,wall);facade(1,c,u+.49,3.5,0,2.27,wall)
    door(1,c,u,sign,False,name)
'''
GEO_FRONT_C02 = r'''
outside(0,0,0,.12,None,-1,False);glazed(1,0,.12,1.2,1);outside(0,0,1.32,2.5,1.9,-1,True)
before=set(s.objects);outside(0,0,2.5,7,5.25,-1,False);front=set(s.objects)-before
outside(0,0,7,7.6,None,-1,False);glazed(1,0,7.6,1.8,1);outside(0,0,9.4,10,None,-1,False)
outside(0,3.5,0,10,None,1,False);outside(1,0,0,3.5,None,-1,False);outside(1,10,0,3.5,.9,1,True)
'''
GEO_BODY = r'''
side_wall(2.5,.55,1,'MEERKATS');side_wall(7,.55,-1,'SKUNK')
facade(1,4.75,1.1,3.5,0,2.27,wall)
before=set(s.objects)
for a,bx in [(2.5,2.6),(3.65,3.75),(4.65,4.75),(4.75,4.85),(5.75,5.85),(6.9,7.0)]:facade(0,1.1,a,bx,0,2.27,wall)
glazed(1,1.1,2.6,1.05,1.5);glazed(1,1.1,5.85,1.05,1.5)
facade(0,1.1,4.85,5.75,2.08,2.27,wall);door(0,1.1,5.3,-1,False,'RONNIE')
facade(0,1.1,3.75,4.65,2.08,2.27,wall);door(0,1.1,4.2,-1,False,'TEGU')
rfront=set(s.objects)-before
boards(0,3.444,0,2.5,2.23);boards(0,3.444,7,10,2.23);boards(1,.056,0,3.5,2.22);boards(1,9.944,0,3.5,2.22)
boards(1,2.556,1.1,3.5,2.22);boards(1,4.694,1.1,3.5,2.22);boards(1,4.806,1.1,3.5,2.22);boards(1,6.944,1.1,3.5,2.22);boards(0,3.444,2.5,7,2.23)
box((3.625,2.3,.045),(2.2,2.38,.09),sand);box((5.875,2.3,.045),(2.2,2.38,.09),sand)
box((1.25,1.75,.03),(2.4,3.4,.06),mat('Meerkat floor',(.5,.34,.19),.9));box((8.5,1.75,.03),(2.9,3.4,.06),mat('Skunk floor',(.3,.22,.13),.9))
box((4.75,.55,.018),(4.4,1.04,.036),floor,.004)
before=set(s.objects)
box((5,1.75,2.33),(10.31,3.92,.15),dark,.012);box((5,1.75,2.247),(10,3.5,.03),wall)
for x,y,wd,wl in [(4.2,.55,1.7,.13),(6.0,.55,.7,.13)]:
    box((x,y,2.21),(wd,wl,.047),dark);box((x,y,2.18),(wd-.06,wl-.025,.021),glow)
area((4.2,.55,2.12),150,1.6);area((6.0,.55,2.12),90,1.1)
roof=set(s.objects)-before
'''
GEO_DRESS_C02 = r'''
rock((3.95,3.12,.2),(.44,.3,.17));rock((4.1,3.2,.36),(.3,.22,.13));spray(3.15,3.28,.1,.5);spray(4.4,3.3,.12,.46)
log((3.0,1.95,.17),(4.25,2.25,.2),.16,.14)
rock((4.15,1.62,.1),(.2,.14,.07));box((4.25,1.5,.07),(.34,.24,.05),dark)
box((3.625,2.35,2.205),(.12,1.7,.03),glow);area((3.625,2.4,2.12),170,.9)
for i in range(5):
    x=4.98+.44*i;z=0
    while z<1.62+.36*M.cos(i):
        h=R.uniform(.14,.31);rock((x,3.24,z+h),(.28,R.uniform(.18,.34),h+.04));z+=2*h
    spray(x,3.02,min(z,1.86),.47)
for x,z in [(5.1,.41),(5.45,.78),(5.9,1.12),(6.5,1.36)]:
    rock((x,2.88,z),(.44,.34,.118));spray(x-.3,2.84,z+.09,.42)
for i in range(18):rock((R.uniform(4.9,6.85),R.uniform(1.6,3.1),.09),(.19,.21,.12))
for a,end,r1,r2 in [((5.0,2.15,.08),(5.9,2.4,1.15),.155,.128),((5.9,2.4,1.15),(6.75,2.7,1.49),.13,.109),((5.45,2.33,.87),(5.0,2.64,1.49),.09,.056),((6.8,2.22,.1),(6.3,2.57,1.33),.13,.1)]:log(a,end,r1,r2)
for x,y in [(4.95,2.15),(6.8,2.14),(5.7,2.91),(5.0,2.77),(6.6,2.79)]:spray(x,y,.1,.72)
box((5.875,2.4,2.205),(.12,1.9,.03),glow);area((6.2,2.45,2.09),90,.54);area((5.2,2.45,2.09),50,.54)
'''
GEO_LIGHTS = r'''
area((1.25,2.0,2.13),80,1.2);area((8.5,1.75,2.13),90,1.2)
'''
GEO_TAIL = r'''
s.cycles.device='CPU';s.cycles.samples=SAMPLES;s.cycles.max_bounces=10;s.cycles.adaptive_threshold=.02
s.render.resolution_x=1800;s.render.resolution_y=1125
cam=obj('Review',data.cameras.new('Lens'),(0,0,0));s.camera=cam
shots=SHOTS or [('01-lawn',(14.5,-12,4.2),(5.4,-.4,1.0),32,'lawn'),
       ('02-lobby',(4.75,-1.45,1.32),(4.75,1.1,1.2),15,'lobby-cut'),
       ('03-reptile-rooms',(4.75,.35,1.45),(4.75,3.2,.9),16,'rooms-in')]
out=Path(OUTDIR);out.mkdir(parents=True,exist_ok=True)
for name,eye,target,lens,mode in shots:
    if mode=='lawn' and SHOTS:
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
        sun.data.energy=1.35
        bg.inputs[1].default_value=1.25
        for a in shell:
            a.hide_render=False
            if a.type!='MESH' or min(v.co.z+a.location.z for v in a.data.vertices)>=1:
                a.hide_render=True
            else:
                for v in a.data.vertices:v.co.z=min(v.co.z,1-a.location.z)
                a.data.update()
        for a in s.objects:
            if a.name.startswith('Opal') or a.type=='LIGHT' and a.data.type=='AREA':a.hide_render=True
    if mode!='roof-off':
        for a in front:a.hide_render=mode=='lobby-cut'
        for a in rfront:a.hide_render=mode=='rooms-in'
        for a in run_shell:a.hide_render=mode=='lobby-cut'
    for a in roof:a.hide_render=mode=='roof-off' and a.type!='LIGHT'
    cam.location=eye;aim(cam,target);cam.data.lens=lens
    s.render.filepath=str((out/(name+'.jpg')).resolve());b.ops.render.render(write_still=True)
    if mode=='lawn' and SHOTS:
        for a in backdrop:a.hide_render=True
    print('DONE',name,flush=True)
'''
GEOMETRY = GEO_HELPERS + GEO_FRONT_C02 + GEO_BODY + GEO_DRESS_C02 + GEO_LIGHTS + GEO_TAIL


def verify_scene(layout, scene, bpy, panel_material, door_material):
    """Check the actual closed leaves and fixed panels before any camera cuts."""
    bpy.context.view_layer.update()
    meshes = [o for o in scene.objects if o.type == 'MESH']
    panels = [o for o in meshes if o.active_material == panel_material]
    doors = [o for o in meshes if o.active_material == door_material and abs(o.dimensions.z-2.045)<.001]
    for ref,(axis,c,start,w) in layout['panels'].items():
        # visualise.py models the panel inside the nominal frame.
        h = layout['heights'][ref]
        matches = [o for o in panels if abs(o.location[axis]-c)<.001 and
                   abs(o.location[1-axis]-(start+w/2))<.001 and
                   abs(o.dimensions[1-axis]-(w-.104))<.001 and
                   abs(o.dimensions.z-(h-.104))<.001 and abs(o.location.z-(1.95-h/2))<.001]
        assert len(matches)==1, ref
        panels.remove(matches[0])
    for ref,(axis,c,u) in layout['doors'].items():
        matches = [o for o in doors if abs(o.location[axis]-c)<.001 and
                   abs(o.location[1-axis]-u)<.001 and abs(o.dimensions[1-axis]-.903)<.001]
        assert len(matches)==1, ref
        doors.remove(matches[0])
    assert not doors and not panels, 'Unexpected extra door or viewing panel'
    print('Checked solid doors and fixed acrylic panels against plan', flush=True)


def render(c03=False, c01=False):
    """C02 by default; c03=True builds the 10 m layout with the skunk run in front of the skunk room."""
    argv = [x for x in sys.argv[2:] if x not in ('c03','c01','--check') and not x.startswith('--only=')]
    SAMPLES = int(argv[0]) if argv else 128
    src = Path('visualise.py').read_text()
    def between(a, b):
        assert src.count(a) == 1 and src.count(b) == 1, (a, b)
        i, j = src.index(a), src.index(b)
        assert i < j, (a, b)
        return src[i:j]
    # Retain the visualise.py frame helper, replacing its old pane material.
    head = src[:src.index('; glass=mat(')] + '\n' + between('def obj(name,o,loc):', 'outside(0,0,0,.12')
    head = head.replace('height-.104,glass)', 'height-.104,acrylic)')
    runs = between('def grid(axis,c,l,r):', "bark=mat('Bark'")
    if c03:    # same grid helper and run floors, but explicit run fronts: meerkat 3500 x 4000, skunk 3000 x 1167 in front of its room
        i, j = runs.index('for x in (0,3.5):grid'), runs.index('for x,y,w,h in')
        runs = (runs[:i] + 'for x in (0,3.5):grid(1,x,-4,0)\ngrid(0,-4,0,3.5)\n'
                'grid(1,7,-1.1667,0);grid(1,10,-1.1667,0);grid(0,-1.1667,7,10)\n'
                + runs[j:].replace('[(0,-4,3.5,4),(10,0,1,3.5)]', '[(0,-4,3.5,4),(7,-1.1667,3,1.1667)]'))
    parts = [head,
             between('earth=mat(', 'for x in [.12,1.92,7.6,9.4]'),
             between('for y in [0,3.5]:bar(0,y,5,2.23', '# Vertical wall linings'),
             'shell=set(s.objects)\n'+runs+'\nrun_shell=set(s.objects)-shell; shell.update(run_shell)',
             between("bark=mat('Bark'", 'for x in [1.75,8.5]:\n    for i in range(18)'),
             between('for j in range(3):\n    y=-2.97', 'import bmesh'),
             between('import bmesh', 'for i in range(7):\n    x=3.81')]
    g = globals()
    g['SAMPLES'] = SAMPLES
    g['SHOTS'] = SHOTS_C03 if c03 else SHOTS_C01 if c01 else None
    for arg in sys.argv[2:]:
        if arg.startswith('--only=') and g['SHOTS']:
            g['SHOTS'] = [shot for shot in g['SHOTS'] if shot[0][:2] in arg[7:].split(',')]
            assert g['SHOTS']
    g['OUTDIR'] = 'renders/PotG-C03' if c03 else 'renders/PotG-C01' if c01 else 'renders/PotG-C02'
    geo = GEOMETRY
    if c01 or c03:
        parts[-2] = parts[-2].replace('(60,60,.26),grass','(260,260,.26),grass')
        # Share the C06 C/B dressing and C07 dry edge, without importing figures.
        opts = Path('options.py').read_text()
        outside_src = Path('outdoor.py').read_text()
        g['layout'] = C03 if c03 else C01
        g['LEFT_EDGE'] = g['layout']['doors']['D2'][1]
        props = opts[opts.index('R.seed(727)'):opts.index('def habitat(style)')]
        props += outside_src[outside_src.index('R.seed(314)'):outside_src.index('# Skunk run' if c03 else 'area((10.5')]
        body = GEO_FRONT_C03 + GEO_BODY if c03 else GEO_BODY_C01
        dress = (GEO_DRESS_C03 + GEO_CHECK_C03 if c03 else
                 between('for i in range(7):\n    x=3.81', '# Shallow perimeter habitat dressing'))
        geo = (GEO_HELPERS + 'before_shell=set(s.objects)\n' + body +
               '\nshell.update(set(s.objects)-before_shell-roof)\n' +
               dress + props + GEO_MAMMALS + GEO_LIGHTS +
               '\nverify_scene(layout, s, b, acrylic, dark)\n')
        if '--check' not in sys.argv:
            geo += GEO_TAIL
    for code in parts + [geo]:
        exec(compile(code, 'c02-render', 'exec'), g)


# ---- PotG-C03 P01: top narrowed to 10 000. Clear grid, metres, rear wall y = 3.5.
# Same rooms as C02. The skunk run leaves the right end and sits in front of the
# skunk room, turned to 3000 x 1167 (same 3.5 m2).
C03 = dict(
    rooms=[(0,0,2.5,3.5,'Meerkats','#EDF3EF'), (2.5,0,7.0,1.1,'Lobby','#EDF3EF'),
           (2.5,1.1,4.75,3.5,'Tegu','#F4DFCE'), (4.75,1.1,7.0,3.5,'Ronnie (iguana)','#D4E9E6'),
           (7.0,0,10,3.5,'Skunk','#EDF3EF'), (7.0,-1.1667,10,0,'Skunk run','#F6EAD5'),
           (0,-4,3.5,0,'Meerkat run','#F6EAD5')],
    walls=[(1,0,0,2.5),(1,0,2.5,7.0),(1,0,7.0,10),(1,3.5,0,10),(0,0,0,3.5),(0,10,0,3.5),
           (0,2.5,0,3.5),(0,7.0,0,3.5),(0,4.75,1.1,3.5),(1,1.1,2.5,7.0)],
    runs=[(0,-4,3.5,0),(7.0,-1.1667,10,0)],
    doors={'D1':(1,0,5.25),'D2':(0,2.5,.55),'D3':(0,7.0,.55),'D4':(1,1.1,5.3),
           'D5':(1,0,1.9),'D6':(1,0,9.3),'D7':(1,1.1,4.2)},
    panels={'W1':(1,0,.12,1.2),'W2':(1,0,7.55,1.2),
            'W5':(1,1.1,5.85,1.05),'W6':(1,1.1,2.6,1.05)},
    heights={'W1':1, 'W2':1, 'W5':1.5, 'W6':1.5},
    benches=[(.15,3.0)],
)


def plan_c03():
    c = C03
    S, X0, Y0 = 56, 80, 150
    X = lambda v: X0 + S*v
    Y = lambda v: Y0 + S*(3.5 - v)
    o = []; add = o.append
    add('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="800" viewBox="0 0 1280 800" font-family="Arial,sans-serif" fill="#193B3C">')
    add('<title>PotG-C03 P01 | Tegu and iguana, 10 m top</title><desc>Concept, not for construction</desc>')
    add('<rect width="1280" height="800" fill="#fff"/>')
    add('<text x="40" y="44" font-size="14" font-weight="bold" fill="#536967">POTG  /  GARDEN ANIMAL HOUSE  /  C03  /  P01  /  13 DEC 2026</text>')
    add('<text x="40" y="82" font-size="30" font-weight="bold">Tegu and iguana   /   top narrowed to 10 m</text>')
    add('<line x1="40" y1="96" x2="1240" y2="96" stroke="#193B3C" stroke-width="2"/>')
    for l,b,r,t,name,col in c['rooms']:
        add(f'<rect x="{X(l):.1f}" y="{Y(t):.1f}" width="{S*(r-l):.1f}" height="{S*(t-b):.1f}" fill="{col}"/>')
    for x0,y0 in c['benches']:
        add(f'<rect x="{X(x0):.1f}" y="{Y(y0+.45):.1f}" width="{S*2.2:.1f}" height="{S*.45:.1f}" fill="#DBC29F"/>')
    for l,b,r,t,name,col in c['rooms']:
        cx, cy = X((l+r)/2), Y((b+t)/2)
        if name == 'Meerkat run': cy = Y(-.6)
        if name == 'Lobby':
            add(f'<text x="{X(3.6):.1f}" y="{Y(0)-9:.1f}" font-size="13" font-weight="bold" text-anchor="middle">Lobby  4500 × 1100</text>'); continue
        if name == 'Skunk run':
            add(f'<text x="{cx:.1f}" y="{cy-2:.1f}" font-size="13" font-weight="bold" text-anchor="middle">Skunk run</text>')
            add(f'<text x="{cx:.1f}" y="{cy+14:.1f}" font-size="12" text-anchor="middle" fill="#536967">3000 × 1167</text>'); continue
        add(f'<text x="{cx:.1f}" y="{cy-3:.1f}" font-size="15" font-weight="bold" text-anchor="middle">{name}</text>')
        add(f'<text x="{cx:.1f}" y="{cy+15:.1f}" font-size="13" text-anchor="middle" fill="#536967">{round((r-l)*1000)} × {round((t-b)*1000)}</text>')
    for a,cc,l,r in c['walls']:
        if a: add(f'<line x1="{X(l):.1f}" y1="{Y(cc):.1f}" x2="{X(r):.1f}" y2="{Y(cc):.1f}" stroke="#193B3C" stroke-width="3.5"/>')
        else: add(f'<line x1="{X(cc):.1f}" y1="{Y(l):.1f}" x2="{X(cc):.1f}" y2="{Y(r):.1f}" stroke="#193B3C" stroke-width="3.5"/>')
    for x0,y0,x1,y1 in c['runs']:
        left, right, top, bottom = X(x0), X(x1), Y(y1), Y(y0)
        # Draw the dashes explicitly so they also appear in the PyMuPDF PNG.
        dashes = []
        for offset in range(0, round(bottom - top), 11):
            y = top + offset
            for x in (left, right):
                dashes.append(f'M {x:.1f} {y:.1f} V {min(y + 7, bottom):.1f}')
        for offset in range(0, round(right - left), 11):
            x = left + offset
            dashes.append(f'M {x:.1f} {bottom:.1f} H {min(x + 7, right):.1f}')
        add(f'<path d="{" ".join(dashes)}" fill="none" stroke="#193B3C" stroke-width="2.5"/>')
    def seg(a,cc,u,w,col,label,dy):
        if a: x1,y1,x2,y2 = X(u),Y(cc),X(u+w),Y(cc); lx,ly = (x1+x2)/2, y1+dy
        else: x1,y1,x2,y2 = X(cc),Y(u),X(cc),Y(u+w); lx,ly = x1+(-16 if label=='W3' else 12), (y1+y2)/2+4
        add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="7"/>')
        add(f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="12" font-weight="bold" fill="{col}" text-anchor="middle">{label}</text>')
    for k,(a,cc,u) in c['doors'].items():
        seg(a,cc,u-.45,.9,'#994524',k, 17 if k in ('D1','D4','D6') else -7)
    for k,(a,cc,u,w) in c['panels'].items(): seg(a,cc,u,w,'#187B96',k,-7)
    def dim(x1,y1,x2,y2,txt):
        add(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#536967" stroke-width="1"/>')
        tx,ty = (x1+x2)/2, (y1+y2)/2
        if x1 == x2: add(f'<text x="{tx-6:.1f}" y="{ty:.1f}" font-size="12" fill="#536967" text-anchor="middle" transform="rotate(-90 {tx-6:.1f} {ty:.1f})">{txt}</text>')
        else: add(f'<text x="{tx:.1f}" y="{ty-5:.1f}" font-size="12" fill="#536967" text-anchor="middle">{txt}</text>')
    dim(X(0),Y(3.5)-34,X(10),Y(3.5)-34,'10 000')
    for a,b in zip([0,2.5,4.75,7,10],[2.5,4.75,7,10,10]):
        if b > a: dim(X(a),Y(3.5)-12,X(b),Y(3.5)-12,str(round((b-a)*1000)))
    dim(X(0)-26,Y(3.5),X(0)-26,Y(-4),'7500')
    dim(X(10)+18,Y(0),X(10)+18,Y(-1.1667),'1167')
    add(f'<text x="{X(5.25):.1f}" y="{Y(0)+44:.1f}" font-size="13" text-anchor="middle" fill="#536967">Lawn entrance</text>')
    add(f'<text x="{X(0):.1f}" y="{Y(-4)+24:.1f}" font-size="12" fill="#536967">Not to scale. Dashed lines mark mesh run edges. Rear boundary at top, north unverified.</text>')
    notes = [('What changed from C02', ['Skunk run moved off the right end to the front of','the skunk room, turned to 3000 × 1167. Same 3.5 m².','Top row now 10 000 wide instead of 11 000.','Overall clear size 10 000 × 7500. Depth unchanged.','All animal rooms keep their C02 sizes.']),
             ('Rooms (clear, mm)', ['Meerkats 2500 × 3500 · Lobby 4500 × 1100','Tegu 2250 × 2400 · Ronnie 2250 × 2400','Skunk 3000 × 3500 · meerkat run 3500 × 4000','Skunk run 3000 × 1167, was 1000 × 3500']),
             ('Access and viewing', ['Close D1 before opening any inner door','Ronnie: solid walk-in D4 (900) plus acrylic panel','W5, 1050 × 1500','Tegu: solid lockable keeper door D7 (900) plus','acrylic panel W6, 1050 × 1500, mirroring Ronnie','Skunk lobby pane removed. No glass anywhere']),
             ('Compromises to check', ['Skunk run is now 1167 deep, so less length to','pace than the 3500 long run. D6 moves to the','garden wall and W2 looks into the skunk run.','Skunk run front is close to the lawn path.','Ronnie 2250 long is below 10 ft iguana guidance.']),
             ('Why not 9 m', ['With these room sizes the top row needs','2500 + 2250 + 2250 + 3000 = 10 000. Reaching','9000 means narrowing rooms or moving the skunk','room into the L leg, which lengthens the leg and','puts the skunk behind its run or the meerkat run.'])]
    y = 140
    for title, rows in notes:
        add(f'<text x="760" y="{y}" font-size="15" font-weight="bold" fill="#994524">{title}</text>')
        for i,row in enumerate(rows): add(f'<text x="760" y="{y+20+17*i}" font-size="13">{row}</text>')
        y += 20 + 17*len(rows) + 18
    add('<line x1="760" y1="745" x2="790" y2="745" stroke="#994524" stroke-width="7"/><text x="798" y="749" font-size="12">Solid door</text>')
    add('<line x1="900" y1="745" x2="930" y2="745" stroke="#187B96" stroke-width="7"/><text x="938" y="749" font-size="12">Acrylic viewing panel</text>')
    add('<text x="40" y="782" font-size="14" font-weight="bold" fill="#994524">Concept — not for construction</text>')
    add('</svg>')
    Path('PotG-C03.svg').write_text(chr(10).join(o), encoding='utf-8')
    print('wrote PotG-C03.svg')

# ---- C03 render: shell fronts, furnishings and shots. Walls, doors, boards, roof and lights come from the
# shared GEO_* blocks above, so the C03 rooms are the C02 rooms. Only the garden face changes.
GEO_FRONT_C03 = r'''
acrylic.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value=.03
outside(0,0,0,.12,None,-1,False);glazed(1,0,.12,1.2,1);outside(0,0,1.32,2.5,1.9,-1,True)
before=set(s.objects);outside(0,0,2.5,7,5.25,-1,False);front=set(s.objects)-before
outside(0,0,7,7.55,None,-1,False);glazed(1,0,7.55,1.2,1);outside(0,0,8.75,10,9.3,-1,True)
outside(0,3.5,0,10,None,1,False);outside(1,0,0,3.5,None,-1,False);outside(1,10,0,3.5,None,1,False)
'''
# Furnishings inside the clear interiors: Tegu x 2.58..4.67, Ronnie x 4.83..6.92, both y 1.2..3.42, ceiling 2.23.
GEO_DRESS_C03 = r'''
RM={'T':(2.58,4.67,1.2,3.42),'R':(4.83,6.92,1.2,3.42)}
def rk(rm,x,y,z,rx,ry,rz):
    x0,x1,y0,y1=RM[rm];rx=min(rx,(x1-x0)/2.8);ry=min(ry,(y1-y0)/2.8)
    rock((min(max(x,x0+1.35*rx),x1-1.35*rx),min(max(y,y0+1.35*ry),y1-1.35*ry),z),(rx,ry,rz))
def stack(rm,x,y,top,rx,ry,z0=0):
    z=z0
    while True:
        h=R.uniform(.13,.24)
        if z+2*h>top:break
        rk(rm,x,y,z+h,rx,ry,h+.03);z+=2*h
    if top-z>.06:rk(rm,x,y,(z+top)/2,rx,ry,(top-z)/2+.03)
def lamp(x,y,zdome,watts):
    a=set(s.objects)
    box((x,y,(2.232+zdome)/2+.03),(.016,.016,2.232-zdome-.06),dark);oval((x,y,zdome),(.11,.11,.07),dark)
    oval((x,y,zdome-.05),(.055,.055,.04),bulb);area((x,y,zdome-.09),watts,.3)
    return set(s.objects)-a
water=mat('Water',(.04,.1,.11),.03);bulb=mat('Heat bulb',(1,.5,.2),light=30)
ceil=set()
# Ronnie, green iguana: rock-faced back wall, climbing branches to the ceiling, high basking shelf under a heat lamp
before=set(s.objects)
for i,top in enumerate([1.9,1.75,1.6,1.45,1.4]):
    x=5.2+.34*i;stack('R',x,3.22,top,.26,.19);spray(x,3.0,top,.4)
box((6.61,2.85,1.6),(.62,1.0,.05),woods[2])
for a,end,r1,r2 in [((6.05,1.85,.1),(5.9,2.1,2.0),.12,.07),((5.93,2.07,1.1),(6.5,2.6,1.58),.08,.06),((5.15,2.45,.1),(5.6,2.9,1.85),.1,.06),
                    ((5.6,2.88,1.5),(6.32,2.88,1.58),.055,.055),((5.05,1.75,.12),(5.85,1.55,.17),.1,.09),((6.78,1.95,.1),(6.55,2.4,1.57),.09,.065)]:log(a,end,r1,r2)
for x,y in [(5.3,1.6),(6.5,1.55),(5.4,2.05),(6.55,3.0)]:spray(x,y,.09,.5)
rk('R',6.15,1.5,.1,.2,.2,.05);oval((6.15,1.5,.15),(.17,.17,.014),water)
for i in range(9):rk('R',R.uniform(5.0,6.8),R.uniform(1.4,3.0),.09,.12,.12,.06)
box((5.875,2.4,2.205),(.12,1.9,.03),glow);area((6.2,2.45,2.09),90,.54);area((5.2,2.45,2.09),50,.54)
ceil|=lamp(6.6,2.85,2.0,70)
log((6.75,1.7,.1),(6.7,1.95,1.9),.1,.06);log((6.78,2.05,1.0),(6.35,1.7,1.4),.05,.04);spray(6.45,2.2,.09,.55)
dR=set(s.objects)-before
# Tegu: deep substrate, hide log, basking slab under a heat lamp, shallow pool, plants and rocks
before=set(s.objects)
box((3.625,2.32,.09),(2.08,2.2,.18),sand,.01)
for i,top in enumerate([.55,.7,.45]):stack('T',3.9+.3*i,3.27,top+.18,.17,.13,.18)
log((3.05,2.75,.38),(4.15,2.6,.38),.19,.19);oval((3.04,2.752,.38),(.02,.14,.14),black)
rk('T',3.0,2.2,.25,.3,.25,.07);rk('T',3.15,2.2,.31,.45,.32,.07)
oval((3.15,1.55,.2),(.33,.21,.014),water)
for k in range(9):a=2*M.pi*k/9;rk('T',3.15+.36*M.cos(a),1.55+.23*M.sin(a),.22,.11,.09,.05)
for x,y in [(3.0,3.12),(4.3,1.55),(4.3,3.1)]:spray(x,y,.17,.5)
for i in range(8):rk('T',R.uniform(2.8,4.5),R.uniform(1.4,3.0),.2,.12,.12,.06)
box((3.625,2.35,2.205),(.12,1.7,.03),glow);area((3.625,2.4,2.12),170,.9)
ceil|=lamp(3.15,2.2,.93,55)
log((2.8,2.9,.18),(2.75,2.3,1.5),.07,.05);spray(3.0,2.75,.18,.55);rk('T',2.95,1.95,.25,.14,.14,.07)
dT=set(s.objects)-before
roof|=ceil
# Skunk run: sand floor and mesh come from the shared run code; this is the woodland margin only
for p in [(7.5,-.85,.1),(9.75,-.9,.09),(7.35,-.3,.08)]:rock(p,(.22,.17,.1))
log((7.45,-.55,.11),(8.45,-.9,.13),.1,.09)
for x,y in [(7.35,-.8),(9.6,-.83),(8.9,-.88)]:spray(x,y,0,.34)
'''
GEO_CHECK_C03 = r'''
b.context.view_layer.update();bad=0
for nm,grp,(x0,x1,y0,y1) in [('Tegu',dT,RM['T']),('Ronnie',dR,RM['R'])]:
    for o in grp:
        if o.type!='MESH':continue
        pts=[o.matrix_world@Vector(c) for c in o.bound_box]
        lo=[min(p[i] for p in pts) for i in range(3)];hi=[max(p[i] for p in pts) for i in range(3)]
        top=2.235 if o in ceil or o.name.startswith('Opal') else 2.2
        if lo[0]<x0-.004 or hi[0]>x1+.004 or lo[1]<y0-.004 or hi[1]>y1+.004 or hi[2]>top or lo[2]<-.1:
            bad+=1;print('OUTSIDE',nm,o.name,[round(v,3) for v in lo],[round(v,3) for v in hi])
print('Furnishing bounds check:',bad,'outside')
'''
SHOTS_C03 = [('01-lawn',(8.8,-13.5,6.0),(5.0,-.8,.7),32,'lawn'),
             ('02-lobby',(4.75,-1.86,1.28),(4.75,1.1,1.12),16,'lobby-cut'),
             ('03-reptile-rooms',(4.75,.1,1.45),(4.75,3.2,.9),15,'rooms-in'),
             ('04-roof-off',(5,-2.6,17),(5,-.25,.25),43,'roof-off')]


# C01 on the same metre grid as C03. W3 remains beside D2. Retire W4.
C01 = dict(
    rooms=[(0,0,3.5,3.5,'Meerkats','#EDF3EF'),(3.5,0,7,1.5,'Lobby','#EDF3EF'),
           (3.5,1.5,7,3.5,'Ronnie (iguana)','#D4E9E6'),(7,0,10,3.5,'Skunk','#EDF3EF'),
           (10,0,11,3.5,'Skunk run','#F6EAD5'),(0,-4,3.5,0,'Meerkat run','#F6EAD5')],
    doors={'D1':(1,0,5.25),'D2':(0,3.5,.55),'D3':(0,7,.55),'D4':(1,1.5,5.25),
           'D5':(1,0,2.5),'D6':(0,10,.9)},
    panels={f'W{i}':pane[:4] for i,pane in enumerate(legacy_panes,1) if i!=4},
    heights={f'W{i}':pane[4] for i,pane in enumerate(legacy_panes,1) if i!=4},
    benches=[(.65,3),(7.4,3)])

GEO_BODY_C01 = r'''
def panel(k):
    return (*C01['panels'][k],C01['heights'][k])
def centre(k):
    return C01['doors'][k][2]
for a,bx,w,d in [(0,3.5,'W1','D5'),(7,10,'W2',None)]:
    _,_,start,width,h=panel(w)
    outside(0,0,a,start,None,-1,False);glazed(*panel(w))
    outside(0,0,start+width,bx,centre(d) if d else None,-1,bool(d))
before=set(s.objects)
outside(0,0,3.5,7,centre('D1'),-1,False);front=set(s.objects)-before
outside(0,3.5,0,10,None,1,False);outside(1,0,0,3.5,None,-1,False)
outside(1,10,0,3.5,centre('D6'),1,True)
partition(1,3.5,0,3.5,centre('D2'),1,'MEERKATS',panel('W3'))
side_wall(7,centre('D3'),-1,'SKUNK')
before=set(s.objects)
partition(0,1.5,3.5,7,centre('D4'),-1,'RONNIE',panel('W5'))
rfront=set(s.objects)-before
boards(0,3.444,0,10,2.23)
for x,lo,hi in [(.056,0,3.5),(3.556,1.5,3.5),(6.944,1.5,3.5),(9.944,1.4,3.5),(9.944,0,.4)]:
    boards(1,x,lo,hi,2.22)
box((5.25,.75,.018),(3.4,1.44,.036),floor,.004)
before=set(s.objects)
box((5,1.75,2.33),(10.31,3.92,.15),dark,.012);box((5,1.75,2.247),(10,3.5,.03),wall)
for y in [.75,2.5]:
    box((5.25,y,2.21),(1.25,.135,.047),dark);box((5.25,y,2.18),(1.19,.11,.021),glow)
    area((5.25,y,2.13),100,1.26)
roof=set(s.objects)-before
'''

GEO_MAMMALS = r'''
cream=mat('Dry stalks',(.81,.72,.58))
bench_pad=mat('Sage upholstery',(.163,.218,.159),.8)
for x in [LEFT_EDGE/2,8.5]:
    for i in range(4):
        box((x,3.02+.112*i,.45),(2.2,.108,.058),woods[i])
        box((x-.825+i*.55,3.21,.496),(.532,.394,.052),bench_pad,.023)
    for i in [-.9,.9]:box((x+i,3.2,.21),(.065,.39,.42),dark)
    area((x,2.45,2.08),75,1.25)
before_lining=set(s.objects)
boards(1,LEFT_EDGE-.056,1.425,3.5,2.22);boards(1,7.056,1.425,3.5,2.22)
shell.update(set(s.objects)-before_lining)
# C06 desert outcrop and forked logs. Stop short of the bench in C03.
for j,count in enumerate((2,4,7,9)):
    y=1.55+.39*j
    bank(LEFT_EDGE-.27,y,.04,.14,count)
    rushes(LEFT_EDGE-.27,y,.2*count,.27)
branch(.35,2.64,.04,1.54,.095)
for j in range(2):log((.18,1.65,.12+j*.17),(.23,2.85,.2+j*.2),.08,.065)
for y in (1.88,2.42,2.95):rushes(.27,y,.06,.43)
# B woodland den
for side in (7.32,9.68):
    for j,count in enumerate((2,3,3,6)):
        y=1.78+.434*j
        bank(side,y,.04,.15,count);spray(side,y,.19*count,.31)
    branch(side+(.2 if side<8 else -.2),2.08,.12,1.69,.096)
    for y in (1.8,2.3,2.8):spray(side,y,1.69,.48)
for j in range(11):spray(7.26+.248*j,3.23,1.8,.37)
log((7.18,3.3,1.9),(9.78,3.29,2.02),.084,.065)
'''

SHOTS_C01 = [('01-lawn',(12,-13,5.4),(5.35,-.65,.9),32,'lawn'),
             ('02-lobby',(5.25,-1.3,1.28),(5.25,1.5,1.15),16,'lobby-cut'),
             ('03-ronnie',(5.25,.42,1.25),(5.25,2.75,1.05),19,'rooms-in'),
             ('04-roof-off',(5.5,-2.6,17),(5.5,-.25,.25),43,'roof-off')]


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'render': render('c03' in sys.argv[2:], 'c01' in sys.argv[2:])
    elif len(sys.argv) > 1 and sys.argv[1] == 'c03': plan_c03()
    else: plan()
