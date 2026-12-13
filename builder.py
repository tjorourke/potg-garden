"""A3 concept pack. Run with reportlab from the project root."""
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from habitat import panes, limbs
c=Canvas('PotG-C08-P01.pdf',pagesize=(420*mm,297*mm))
c.setTitle('PotG C08  |  Garden animal house  |  Pricing review P01')
ink='#193B3C'; rust='#994524'; light='#EDF3EF'; sand='#F6EAD5'; blue='#187B96'; grey='#536967'; white='#FFFFFF'
def line(x,y,u,v,w=.35,col=ink):
    c.setStrokeColor(HexColor(col));c.setLineWidth(w);c.line(x,297-y,u,297-v)
def box(x,y,w,h,col,edge=None,lw=.5):
    c.setFillColor(HexColor(col));c.setStrokeColor(HexColor(edge or col));c.setLineWidth(lw)
    c.rect(x,297-y-h,w,h,fill=1,stroke=int(bool(edge)))
def t(x,y,msg,size=3.6,b=False,col=ink,mid=False):
    c.setFont('Helvetica-Bold' if b else 'Helvetica',size);c.setFillColor(HexColor(col))
    (c.drawCentredString if mid else c.drawString)(x,297-y,msg)
def label(x,y,msg):t(x,y,msg,3.4,True,ink,True)
def dim(x,y,end,msg,vertical=False):
    c.saveState();c.translate(x,297-y)
    if vertical:c.rotate(-90)
    d=end-(y if vertical else x)
    line(0,297,d,297,.22,grey)
    for a in (0,d):line(a-1,298,a+1,296,.4,grey)
    t(d/2,295.5,str(msg),3.5,True,grey,True);c.restoreState()
def page(n,title,scale):
    c.scale(mm,mm)
    t(14,14,'POTG    /    GARDEN ANIMAL HOUSE                                      C08    /    P01                                     13 DEC 2026',3.6,True,grey)
    t(14,27,title,8,True);t(320,26,scale,4,True,rust)
    line(14,32,406,32,.7);line(14,278,406,278)
    t(14,286,'CONCEPT  /  NOT FOR CONSTRUCTION',3.8,True,rust)
    t(119,286,'Pricing review only     /     All dimensions in mm     /     Use written sizes     /     Verify on site',3.5)
    t(387,286,f'0{n}  /  04',3.8,True)
def note(x,y,title,*rows):
    t(x,y,title,4.5,True,rust)
    for i,row in enumerate(rows):t(x,y+7+i*5.4,row,3.65)
def photo(name,x,y,w):
    c.drawImage('renders/outdoor/'+name+'.jpg',x,297-y-w*.625,w,w*.625)
def bar(x,y,s):
    for i in range(4):box(x+i*500/s,y,500/s,2,ink if i%2==0 else white,ink,.2)
    t(x,y+7,'0');t(x+1000/s-3,y+7,'1 m');t(x+2000/s-3,y+7,'2 m')
# Clear plan, origin at rear left, positive Y towards lawn.
rooms=[(0,0,3500,3500,'Meerkats'),(3500,0,3500,2000,'Storage'),(3500,2000,3500,1500,'Lobby'),(7000,0,3000,3500,'Skunk'),(10000,0,1000,3500,'Skunk run'),(0,3500,3500,4000,'Meerkat run')]
assert sum(w*h for x,y,w,h,n in rooms)==52500000
doors=[(1,3500,4800,'D1'),(0,3500,2500,'D2'),(0,7000,2500,'D3'),(1,2000,4800,'D4'),(1,3500,2050,'D5'),(0,10000,2150,'D6')]
page(1,'Clear floor plan  /  deep L','A3   ·   1:50 at 100%')
X=39;Y=69
for x,y,w,h,n in rooms:
    a=X+x/50;b=Y+y/50
    box(a,b,w/50,h/50,sand if 'run' in n else light,ink,.9)
    if n=='Skunk run':
        c.saveState();c.translate(a+10,297-b-30);c.rotate(90);label(0,297,n);label(0,303,'1000 x 3500');c.restoreState()
    else:
        label(a+w/100,b+h/100-1,n);t(a+w/100,b+h/100+5,f'{w} x {h}   /   {w*h/1e6:g} m²',3.15,False,grey,True)
for x in (52,187):box(x,71,44,9,'#DBC29F',rust);label(x+22,77,'2200 x 450')
def opening(axis,wall,start,w,k,col):
    x=X+(start if axis else wall)/50;y=Y+(wall if axis else start)/50
    line(x,y,x+axis*w/50,y+(1-axis)*w/50,1.65,col)
    label(x+(w/100 if axis else 5),y+(-2 if axis else w/100+1),k)
for axis,wall,start,k in doors:opening(axis,wall,start,900,k,rust)
for i,(ax,fix,p,w,h) in enumerate(panes):
    opening(ax,round((3.5-fix if ax else fix)*1000),round((p if ax else 3.5-p-w)*1000),w*1000,'W'+str(i+1),blue)
dim(X,45,259,11000)
for a,d in [(39,70),(109,70),(179,60),(239,20)]:dim(a,59,a+d,d*50);line(a,60,a,67,.18)
line(259,60,259,67,.18)
for a,d in [(69,70),(139,80)]:dim(29,a,a+d,d*50,True);line(17,a,37,a,.18)
line(17,219,37,219,.18);dim(17,69,219,7500,True)
for a,d in [(69,40),(109,30)]:dim(266,a,a+d,d*50,True)
label(144,148,'Main entrance');line(144,166,144,152);line(142,155,144,152);line(146,155,144,152)
note(124,187,'Garden approach','Rear boundary towards the top of this sheet.','Diagram orientation only. North is unverified.','Door marks show positions only. See sheet 03.')
line(124,213,134,213,1.7,rust);t(137,214,'Door');line(158,213,168,213,1.7,blue);t(171,214,'Fixed glazing')
bar(39,241,50);t(39,259,'Print at actual size. The full bar should measure 40 mm.')
box(278,40,128,228,light)
note(285,52,'01    /    Pricing basis','35.00 m² indoors   +   17.50 m² outdoors','52.50 m² total clear area within the L.','11,000 x 7,500 is the bounding rectangle,','before construction and site clearances.','Do not price the whole rectangle as floor.')
note(285,98,'02    /    Owner brief','Meerkat room minimum 3500 x 2500.','The plan tests an extra 1000 depth.','Skunk room and both runs are at the requested','minimum sizes. Preserve usable space.','Centre split and both benches are proposals.','Storage shell with future power provision only.')
note(285,151,'03    /    Survey before fixing the footprint','Measure both boundaries, fence angle, levels,','roots, service routes, drainage and delivery access.','Add wall and partition build-ups, posts, eaves,','paths and setbacks to the clear dimensions.','External size and site fit are still unknown.')
note(285,198,'04    /    Quote separately','Removable base, insulated shell, roof, openings,','run frames, mesh, excavation, barriers, drainage,','services, interior finishes and removable features.','Show VAT, labour, exclusions and allowances.','No permanent concrete blockwork.')
c.showPage()
page(2,'Outdoor runs  /  proposed positions','A3   ·   1:25 at 100%')
for x,w,h,k in [(32,140,160,'Meerkats'),(211,40,140,'Skunk')]:
    label(x+w/2,44,k+' room')
    box(x,65,w,h,sand,ink,.8)
    dim(x,56,x+w,w*25);dim(x-10,65,65+h,h*25,True)
    label(x+w/2,65+h+7,'Lawn')
line(36.8,65,108.8,65,2,blue);line(114,65,150,65,2,rust)
label(73,71,'W1');label(132,71,'D5')
line(211,151,211,187,2,rust);label(217,170,'D6')
for i in range(3):
    y=65+40*(1.53+i*.72)
    box(38,y-13.96,26.4,27.92,'#D0DFDA',ink)
    label(51.2,y+1,'L'+str(i+1))
for d in (1.49,2.95):box(63.4,65+40*d-7.6,8.4,15.2,ink)
for a,b,r,q in limbs:
    line(32+a[0]*40,65-a[1]*40,32+b[0]*40,65-b[1]*40,(r+q)*40,'#986342')
label(100,99,'Forked log')
for x,y in [(.36,.49),(.59,.64),(.28,3.68),(1.22,3.72),(2.1,3.72)]:
    c.setFillColor(HexColor('#99886A'));c.circle(32+x*40,297-65-y*40,5,stroke=0,fill=1)
line(54,81.8,89.2,87.4,6,'#986342')
box(219,70.6,23.6,23.8,'#D8B884',rust);label(231,84,'Cover')
line(242.2,93.8,245,141.8,5,'#986342')
for y in (1.76,2.18,2.57,3.08):
    c.setFillColor(HexColor('#648466'));c.circle(244.2,297-205+y*40,4,stroke=0,fill=1)
bar(32,248,25);t(32,266,'Separate details. See sheet 01 for the relative position of the runs.')
note(269,46,'Meerkats    /    14 m²','Measure from the left wall and room face.','L1 to L3 are lift-up inspection lids, nominally','660 x 698 each. Centres 480 from left and','1530, 2250, 2970 from room. Pitch 720.','Two side portals face the open digging area.','Dark blocks show portal positions only.','Tunnel section and retrieval reach unresolved.')
note(269,103,'Lookout and digging area','Log base centre 1730 from left, 2060 from room.','Highest branch centre about 1310 above soil.','Design supports independently of the tunnel.','Keep the door side clear of fixed features.','Minimum usable substrate depth 914.4 (3 ft).')
note(269,149,'Skunk    /    3.5 m²','Measure from the lawn end towards the rear.','D6 centre 900 from lawn end. Low edge log','runs from 1580 to 2780 along the mesh side.','Proposed open-ended cover about 590 x 600,','420 high, centred 470 from the room wall','and 3060 from the lawn end. Trial only.','Minimum usable substrate depth 304.8 (1 ft).')
note(269,207,'Both runs    /    design still required','Three exposed faces and mesh roof per run.','Check frame, mesh, fixings, perimeter barrier,','drainage, soil retention, load and shade provision.','Specialist to review feature stability, plants,','tunnel access and species suitability.','Do not infer mesh sizes from the images.')
c.showPage()
page(3,'Elevations, depths and openings','A3   ·   1:50 elevations')
t(16,43,'Garden face   /   projected elevation',4.6,True)
def run(x,y,w):
    box(x,y-45.2,w,45.2,light,ink)
    box(x,y-15,w,15,'#DDB784',ink)
    for j in range(1,int(w/3)):line(x+j*3,y-45,x+j*3,y-15,.13,grey)
    for j in range(1,10):line(x,y-15-j*3,x+w,y-15-j*3,.13,grey)
    line(x,y-45.2,x+w,y-45.2,1)
def house(x,y,w):
    box(x,y-48,w,48,'#EAD1AD',ink)
    for i in range(1,int(w/3)):line(x+i*3,y-45,x+i*3,y,.15,'#A58261')
    box(x,y-48,w,3,ink)
house(33,109,200);run(33,109,70);run(233,109,20)
box(129,67.8,18,41.2,ink);box(185,70,36,20,'#D7EBEF',blue)
dim(23,61,109,2400,True)
for a,d in [(33,70),(103,70),(173,60),(233,20)]:dim(a,118,a+d,d*50)
t(17,129,'Left run projects 4000 towards lawn. W1 and D5 sit behind this mesh face.')
t(17,143,'Indicative sections   /   through each run towards its room',4.6,True)
for x,w,d,k in [(32,80,914.4,'Meerkats'),(154,70,304.8,'Skunk')]:
    run(x,204,w);house(x+w,204,15)
    box(x,204,w,d/50,sand,ink);dim(x-8,158.8,204,2260,True)
    label(x+w/2,154,k);dim(x,238,x+w,w*50)
    t(x,230,f'{d} min. usable soil',3.5,True,rust)
    line(x,204+d/50,x+w,204+d/50,1,rust)
t(16,249,'Trial levels from common floor / soil datum 0. Timber base +750, mesh roof +2260, house +2400.')
t(16,256,'Brown line marks bottom of usable soil only. Add drainage and barrier below. Excavation depth unknown.')
t(16,263,'Confirm finished levels, roof falls, internal headroom, thresholds, foundations and outfall on site.')
box(262,39,144,232,light)
note(268,49,'Opening register   /   proposed only','C03 nominal sizes, width x height. Not rough openings.','Door leaves 900 x 2060. Positions below are centres.','Measure horizontal walls from left edge of named room.','Measure side walls from garden face towards rear.')
for i,row in enumerate(['D1   Main entrance        1750 across lobby','D2   Meerkat room          550 along left lobby wall','D3   Skunk room              550 along right lobby wall','D4   Storage                   1750 across lobby','D5   Meerkat run           2500 across meerkat room','D6   Skunk run                900 along skunk room side']):
    t(268,84+i*6,row,3.6,True)
note(268,126,'Fixed windows   /   offsets to first edge','W1   1800 x 1000     120 from left of meerkat room','W2   1800 x 1000     600 from left of skunk room','W3 / W4   300 x 900     1100 along each lobby side','W5   1200 x 1000     2270 from left of storage wall','Trial head +1950 throughout. Sills +950 or +1050.','W5 leaves only 30 at right. W1 to D5 gap is 130.','Check framing, tolerances and glazing before ordering.')
note(268,186,'Integrated hatches   /   unresolved','D5 and D6 each include an independently lockable','low hatch. C03 shows 320 x 380 and 350 x 400.','C04 depicts a 350 x 383 panel on both doors.','Confirm required clear passage and reinforced leaves.','No hatch in any lobby door.')
note(268,233,'Hold for design','Confirm all frames, clear widths, handing, swings,','locks and threshold levels. Check storage glazing and','door together. Drawings omit wall thicknesses.')
c.showPage()
page(4,'Outdoor views  /  material character','C07   ·   P01   ·   NTS')
photo('meerkats',14,41,190);photo('skunk',216,41,190)
note(14,169,'01    /    Meerkat run looking towards D5','Forked log in the centre, inspection lids on the left and W1 behind.','The tunnel is below the lids. Internal geometry is still to be designed.')
note(216,169,'02    /    Skunk run looking towards the rear','D6 on the left. Low cover at the far end with a short woodland edge.','The one-metre width limits the space for fixed features.')
photo('tunnel',14,191,128)
note(151,203,'03    /    From W1 looking towards the lawn','The three inspection lids appear on the right from this direction.','The dark portal faces indicate intended connections only.','Compare sheet 02 for the position of each lid and the central log.')
note(151,240,'Visual scope','Illustrative lighting, foliage and finishes. These views show design intent only.','No mesh gauge, species of plant or structural detail is specified.','Coordinate with the dimensioned sheets before pricing.')
c.showPage();c.save()
