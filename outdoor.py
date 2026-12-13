"""C07 outdoor studies. Run with the same bpy environment and textures as visualise.py."""
from visualise import *

R.seed(314)
# Dry edge, leaving lids, portals and the door side open.
for x,y in [(.36,-.49),(.59,-.64),(.28,-3.68),(1.22,-3.72),(2.1,-3.72)]:
    rock((x,y,.09),(.19,.15,.12))
    spray(x,y,.15,.35)
log((.55,-.42,.09),(1.43,-.56,.07),.105,.067)
# Skunk run: short woodland margin beyond door, low cover at far end.
for y in (1.76,2.18,2.57,3.08):
    rock((10.83,y,.065),(.095,.14,.08))
    spray(10.83,y,.12,.29)
log((10.85,1.58,.063),(10.78,2.78,.068),.063,.08)
for x in (10.21,10.73):
    box((x,3.06,.19),(.045,.58,.38),woods[1])
for i in range(6):
    box((10.47,2.81+i*.1,.4),(.59,.096,.04),woods[i%5])
for x in (10.31,10.61):spray(x,3.28,.42,.4)
area((10.5,2,2.12),115,.75)
area((1.2,-2.4,2.12),145,1.7)
area((2.7,-1.15,2.12),105,1.1)
s.view_settings.exposure=.55
out=Path('renders/outdoor');out.mkdir(exist_ok=True)
for key,eye,target,lens in [
    ('meerkats',(3.27,-3.82,1.64),(1.41,-1.71,.57),20),
    ('skunk',(10.52,.13,1.22),(10.48,2.04,.53),21),
    ('tunnel',(.32,-.17,1.53),(1.2,-2.48,.44),20)]:
    cam.location=eye;aim(cam,target);cam.data.lens=lens
    s.render.filepath=str((out/(key+'.jpg')).resolve())
    b.ops.render.render(write_still=True)
