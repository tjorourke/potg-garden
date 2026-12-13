"""C06. Render with bpy 4.5; use locally downloaded models only, not distributed."""
from visualise import *
from mathutils import Matrix
import contextlib,io
assets=Path('/tmp/potgvis')
out=Path('renders/options');out.mkdir(exist_ok=True)
def pose(file,seat):
    before=set(s.objects)
    with contextlib.redirect_stdout(io.StringIO()):
        b.ops.object.select_all(action='DESELECT')
        b.ops.import_scene.fbx(filepath=str(assets/(file+'.fbx')),use_anim=False)
    group=set(s.objects)-before;arm=next(x for x in group if x.type=='ARMATURE')
    visitor=seat<4
    def bone(key):return arm.pose.bones['Bip01 '+key if visitor else key.replace(' ','_')]
    def joint(key):return arm.matrix_world@bone(key).head
    def rotate(key,q):
        p=bone(key);m=arm.matrix_world@p.matrix
        p.matrix=arm.matrix_world.inverted()@Matrix.Translation(m.translation)@q.to_4x4()@Matrix.Translation(-m.translation)@m
        b.context.view_layer.update()
    def point(a,end,v):rotate(a,(joint(end)-joint(a)).rotation_difference(Vector(v)).to_matrix())
    for side,sg in [('L ',1),('R ',-1)]:
        if visitor:
            point(side+'Thigh',side+'Calf',(.065*sg,-1,-.09))
            point(side+'Calf',side+'Foot',(.03*sg,-.11,-1))
        point(side+'UpperArm',side+'Forearm',(.09*sg,-.24,-1))
        point(side+'Forearm',side+'Hand',(-.32*sg,-1,-.21 if visitor else .28))
    rotate('Neck',Matrix.Rotation(-.33 if visitor else -.27,3,'X'))
    for m in {m for o in group if o.type=='MESH' for m in o.data.materials}:
        fname=m.name.split('.')[0]+'_color.tga' if visitor else '30017_w_Vivian_D_8k.jpg'
        m.use_nodes=True;t=m.node_tree;t.nodes.clear();surf=t.nodes.new('ShaderNodeBsdfPrincipled');dest=t.nodes.new('ShaderNodeOutputMaterial');tex=t.nodes.new('ShaderNodeTexImage');tex.image=data.images.load(str(assets/fname),check_existing=True)
        t.links.new(tex.outputs['Color'],surf.inputs['Base Color']);t.links.new(surf.outputs[0],dest.inputs[0]);surf.inputs['Roughness'].default_value=.67
        if 'opacity' in fname:t.links.new(tex.outputs['Alpha'],surf.inputs['Alpha'])
    factor=[.97,1,.99,.94,.94][seat];angle=[.145,.03,-.07,-.16,1.16][seat]
    base=joint('Pelvis') if visitor else Vector((0,0,0))
    transform=Matrix.Rotation(angle,4,'Z')@Matrix.Scale(factor,4)@Matrix.Translation(-base)
    b.context.view_layer.update();g=b.context.evaluated_depsgraph_get();body=[]
    for o in group:
        if o.type!='MESH':continue
        e=o.evaluated_get(g);me=data.meshes.new_from_object(e,depsgraph=g);me.transform(transform@e.matrix_world);body.append(me)
    for o in group:data.objects.remove(o,do_unlink=True)
    low=min(v.co.z for me in body for v in me.vertices)
    for x in (1.75,8.5):
        loc=(x-.825+.55*seat,3.146,.617) if visitor else (x-(.91 if x<3 else .99),1.95,-low+.004)
        for me in body:session.add(obj(file,me,loc))
    print(file,low,flush=True)
for idx,file in enumerate(['Female_Adult_04','Male_Adult_06','Male_Adult_02','Female_Adult_09','30017_w_Vivian']):pose(file,idx)
R.seed(727)
def foliage(x,y,z,w):
    for i in range(5):spray(x+R.uniform(-.055,.055),y,z+R.uniform(-.06,.06),w*R.uniform(.56,1))
def branch(x,y,z,h,w):
    log((x,y,z),(x+.09,y+.07,z+h*.62),w,w*.72)
    for i in (-1,1):
        end=(x+.23*i,y+.22*i,z+h*(1 if i==1 else .87));log((x+.09,y+.07,z+h*.59),end,w*.75,w*.23)
        if x>6:foliage(*end,.38)
def bank(x,y,z,width,n):
    for j in range(n):
        rock((x+R.uniform(-.04,.04),y,z+.122+j*.2),(width*R.uniform(.83,1.05),.22,.14))
def rushes(x,y,z,h):
    for i in range(65):
        a=R.uniform(0,6.28);r=R.uniform(.03,.21);dx=r*M.cos(a);dy=r*M.sin(a);ht=h*R.uniform(.48,1.16)
        mesh('Dry grass',[(x-.011,y,z),(x+.011,y,z),(x+dx*.46+.007,y+dy*.46,z+ht*.69),(x+dx,y+dy,z+ht),(x+dx*.46-.007,y+dy*.46,z+ht*.69)],[(0,1,2,4),(4,2,3)],R.choice([cream,woods[4],bronze]))
def habitat(style):
    for x,lo,hi in [(1.75,.1,3.4),(8.5,7.1,9.9)]:
        desert=x<3
        def plant(a,y,z,h):
            if desert:rushes(a,y,z,h)
            else:foliage(a,y,z,h)
        if style=='C':
            if not desert:continue
            # One stepped outcrop opposite the low timber border.
            for j,count in enumerate((2,4,7,9)):
                y=1.78+.434*j
                bank(hi-.155,y,0,.15,count)
                rushes(hi-.155,y,.2*count,.27)
            branch(lo+.21,2.85,0,1.54,.095)
            for j in range(2):
                log((lo+.08,1.65,.12+j*.17),(lo+.13,2.85,.2+j*.2),.08,.065)
            for y in (1.88,2.42,2.95):rushes(lo+.17,y,.02,.43)
        elif style=='A':
            for side in (lo+.16,hi-.16):
                for j in range(3):
                    bank(side,2.05+.445*j,0,.145,1+j)
                    plant(side,2.05+.445*j,.18+j*.2,.43)
            branch(hi-.28,2.78,0,1.69,.11)
            for i in range(5):plant(x-.86+i*.43,3.25,1.837,.23)
            for j in range(3):
                log((lo+.07,1.55+j*.055,.18+j*.22),(lo+.11,2.87,.37+j*.18),.075,.065)
        else:
            for side in (lo+.155,hi-.155):
                for j in range(4):
                    y=1.78+.434*j;count=([3,5,7,9] if desert else [2,3,3,6])[j]
                    bank(side,y,0,.15,count);plant(side,y,.19*count,.31)
                if not desert:
                    branch(side,2.08,.12,1.69,.096)
                    for y in (1.8,2.3,2.8):plant(side,y,1.69,.48)
            for j in range(11):
                u=lo+.16+(hi-lo-.32)*j/10
                if desert:rock((u,3.25,1.998),(.19,.097,.129))
                else:plant(u,3.23,1.8,.37)
            if not desert:
                log((7.18,3.3,1.9),(9.78,3.29,2.02),.084,.065)
        lamp=obj('Wall wash',data.lights.new('Glow','AREA'),(x,1.12,2.045));lamp.data.energy=92;lamp.data.color=(1,.84,.65);lamp.data.size=2;aim(lamp,(x,3.16,1.03))
groups={}
for style in 'ABC':
    before=set(s.objects);habitat(style);groups[style]=set(s.objects)-before
for style in ('C' if 'C' in sys.argv else 'ABC'):
    for o in meerkat_border:o.hide_render=style=='C'
    for key,group in groups.items():
        for o in group:o.hide_render=key!=style
    for name,eye,target,lens in shots:
        if not name.endswith(('room','session')):continue
        if style=='C' and not name.startswith('meerkats-'):continue
        for o in session:o.hide_render=not name.endswith('session')
        cam.location=eye;aim(cam,target);cam.data.lens=lens
        s.render.filepath=str((out/(style+'-'+name+'.jpg')).resolve());b.ops.render.render(write_still=True)
