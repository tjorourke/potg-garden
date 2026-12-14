"""Build PotG-builder-pack.pdf from the clear layouts and rendered JPEGs.

Run python3 pack.py from the repo root. For fresh photography, first run
/tmp/potg3d/bin/python c02.py render c03 and repeat with c01.
The PDF grid is in mm, measured right and down from the rear left corner.
"""
import sys
from io import BytesIO
from pathlib import Path
from itertools import combinations

sys.dont_write_bytecode = True
from c02 import C01, C03, SHOTS_C01, SHOTS_C03
from habitat import limbs

try:
    import reportlab
except ModuleNotFoundError:
    sys.path.append('/tmp/potgpdf')  # project-local dependency cache
from PIL import Image
from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas
from reportlab.pdfbase.pdfmetrics import stringWidth

OUT = Path('PotG-builder-pack.pdf')
TITLE = 'Pets on the Green garden animal house, builder pack, two options'
DATE = '14 Dec 2026'
CHANGES = [
    'C01 P08 retains all clear room sizes, runs and door positions.',
    'Removed W4, the 300 × 900 skunk lobby panel beside D3.',
    'Kept W1 to the meerkat run, W2 to the lawn, W3 beside D2 and W5 beside D4 in place as fixed acrylic.',
    'Specified solid D1–D6 with no vision panels. No inset window was present in P07.',
    'Kept the independently lockable low hatches in D5 and D6. Added trial swing arcs to the pack.',
    'Updated the SVG date, key and panel references. Rebuilt all views with both mammal interiors and a low cutaway.',
    'Kept the two older tracked JPEG names as copies of the updated lobby and Ronnie views.',
]
M, S, L, I, T, MR, SR = 'Meerkats', 'Skunk', 'Lobby', 'Ronnie (iguana)', 'Tegu', 'Meerkat run', 'Skunk run'
DOOR = (900, 2060)
HEAD = 1950
DIG = {MR:914.4, SR:304.8}
HEIGHTS = dict(overall=2400, ceiling=2232, mesh=2260, base=750)
BENCH = (2200, 450)
SOLID, FIXED = 'SOLID door', 'Fixed ACRYLIC panel'
INK, TEAL, RUST, BLUE = '#133A39', '#17645D', '#994328', '#096580'
MUTED, RULE, PALE, WARM, WHITE = '#425F5E', '#B6CCC5', '#EAF3EE', '#F9EDDC', '#FFFFFF'
BOLD, REG = 'Helvetica-Bold', 'Helvetica'
SERIF = 'Times-Roman'


def size(w, h):
    return f'{w} × {h}'


def area(n):
    return f'{n/1e6:.2f} m²'


def register(src, number, code, title, shots):
    """Convert once. C03 run depth rounds from 1.1667 m per plan_c03()."""
    both = src is C03
    rooms = {}
    for x, y, right, rear, name, colour in src['rooms']:
        x, y, w, h = [round(v*1000) for v in (x, 3.5-rear, right-x, rear-y)]
        rooms[name] = dict(x=x, y=y, w=w, h=h, colour=colour, area=w*h)
    # Datum room, wall on plan, other side, trial swing into (+) or against (-)
    # increasing sheet coordinates, and use. Hinge at left or lawn end.
    links = {
        'D1':(L,'front','Lawn',1,'Main entrance. Close first.'),
        'D2':(L,'left',M,-1,'Secure inner door.'),
        'D3':(L,'right',S,1,'Secure inner door.'),
        'D4':(I,'front',L,1,'Lockable walk-in door.'),
        'D5':(M,'front',MR,1,'Keeper door with low hatch.'),
        'D6':(S,'front' if both else 'right',SR,1 if both else -1,'Keeper door with low hatch.'),
        'D7':(T,'front',L,1,'Lockable keeper door.'),
        'W1':(M,'front',MR,0,'Daylight through run.'),
        'W2':(S,'front',SR if both else 'Lawn',0,'Daylight through run.' if both else 'Direct lawn view.'),
        'W3':(L,'left',M,0,'Beside D2, towards rear.'),
        'W5':(I,'front',L,0,'To right of D4 from lobby.'),
        'W6':(T,'front',L,0,'To left of D7 from lobby.'),
    }
    openings = {}
    for ref, (axis, fixed, start, *width) in (src['doors'] | src['panels']).items():
        name, side, other, swing, note = links[ref]
        w, h = DOOR if swing else (round(width[0]*1000), round(src['heights'][ref]*1000))
        u = round(1000*start) - (w//2 if swing else 0)
        c = round(1000*(3.5-fixed if axis else fixed))
        if not axis:
            u = 3500-u-w
        r = rooms[name]
        low = u-r['x' if axis else 'y']
        high = r['w' if axis else 'h']-low-w
        corner = ('left' if axis else 'rear') if low <= high else ('right' if axis else 'front')
        openings[ref] = dict(axis=axis, c=c, u=u, w=w, h=h, room=name, side=side,
                             other=other, swing=swing, note=note, kind=SOLID if swing else FIXED,
                             corner=corner, offset=min(low,high))
    indoor = sum(r['area'] for n,r in rooms.items() if n not in DIG)
    runs = sum(rooms[n]['area'] for n in DIG)
    return dict(number=number, code=code, title=title, both=both, rooms=rooms, ops=openings,
                width=max(r['x']+r['w'] for r in rooms.values()),
                depth=max(r['y']+r['h'] for r in rooms.values()), indoor=indoor, runs=runs,
                photos=[Path('renders')/('PotG-'+code)/(shot[0]+'.jpg') for shot in shots],
                plan={}, schedule={})


OPTIONS = [register(C03,1,'C03','Tegu and iguana',SHOTS_C03),
           register(C01,2,'C01','Iguana only',SHOTS_C01)]


def check(d):
    rooms, ops = d['rooms'], d['ops']
    assert (d['width'],d['depth']) == (10000 if d['both'] else 11000,7500)
    for name,r in rooms.items():
        assert r['w']>0 and r['h']>0 and r['area']==r['w']*r['h'],name
        assert 0<=r['x']<=d['width']-r['w'] and 0<=r['y']<=d['depth']-r['h'],name
    for a,b in combinations(rooms.values(),2):
        assert any(a[c]+a[k] <= b[c] or b[c]+b[k] <= a[c] for c,k in [('x','w'),('y','h')])
    # Independent clear rectangle and run checks, including the 1 mm rounding convention.
    assert sum(r['area'] for r in rooms.values()) == d['indoor']+d['runs']
    assert d['indoor'] == 10000*3500
    assert d['runs'] == 3500*4000 + (3000*1167 if d['both'] else 1000*3500)
    assert sum(round(r['area']/10000) for r in rooms.values()) == 5250
    assert set(ops) == set('D1 D2 D3 D4 D5 D6 W1 W2 W5'.split()) | ({'D7','W6'} if d['both'] else {'W3'})
    for k,o in ops.items():
        axis,c,u,w = (o[i] for i in ('axis','c','u','w'))
        assert o['offset'] >= 0 and 0 < o['h'] <= HEIGHTS['ceiling']
        if o['swing']:
            assert (w,o['h']) == DOOR
        else:
            assert 0 <= HEAD-o['h'] < HEAD <= HEIGHTS['ceiling']
        assert (k.startswith('D') and o['kind']==SOLID and o['swing']) or (
            k.startswith('W') and o['kind']==FIXED and not o['swing'])
        for name in (o['room'],o['other']):
            if name == 'Lawn':
                assert c == 3500
                continue
            r = rooms[name]
            x,y,span,depth = (r[i] for i in (('x','y','w','h') if axis else ('y','x','h','w')))
            assert c in (y,y+depth) and x <= u < u+w <= x+span, (k,name)
            if name == o['room']:
                low,high = u-x,x+span-u-w
                assert o['corner']==(('left' if axis else 'rear') if low<=high else ('right' if axis else 'front'))
                assert o['side']==('front' if axis else 'right' if c>y else 'left')
                assert o['offset']==min(u-x,x+span-u-w)
        for r in rooms.values():
            if o['other']=='Lawn' and r['y']==c:
                assert r['x']+r['w']<=u or r['x']>=u+w
    for (ka,a),(kb,b) in combinations(ops.items(),2):
        if (a['axis'],a['c']) == (b['axis'],b['c']):
            assert a['u']+a['w'] <= b['u'] or b['u']+b['w'] <= a['u'], (ka,kb)


def label(d, sheet, key):
    """Record the exact text sent to the plan and both schedule tables."""
    if key in d['ops']:
        o = d['ops'][key]
        fields = key,size(o['w'],o['h']),f"{o['offset']} {o['corner']}"
    else:
        r = d['rooms'][key]
        fields = key,size(r['w'],r['h']),area(r['area'])
    assert key not in d[sheet]
    d[sheet][key] = fields
    return fields


def check_labels(d):
    assert d['plan'].keys() == d['rooms'].keys() | d['ops'].keys()
    assert d['plan'] == d['schedule']
    assert d['symbols']==set(d['ops'])
    assert d['front']=={k for k,o in d['ops'].items() if o['axis'] and o['c']==3500}
    for k,(key,dims,value) in d['plan'].items():
        assert k==key
        r = (d['ops'] | d['rooms'])[k]
        assert tuple(map(int,dims.split(' × '))) == (r['w'],r['h'])
        if k in d['ops']:
            assert value.split() == [str(r['offset']),r['corner']]
        else:
            assert round(float(value.split()[0])*100) == round(r['area']/10000)


# Sheet graphics. All positions in paper millimetres, all text sizes in points.
def box(x,y,w,h,fill,edge=None,lw=.3):
    if fill:
        pdf.setFillColor(HexColor(fill))
    if edge:
        pdf.setStrokeColor(HexColor(edge))
    pdf.setLineWidth(lw)
    pdf.rect(x,297-y-h,w,h,fill=bool(fill),stroke=bool(edge))


def line(x,y,u,v,lw=.32,col=RULE,dash=None):
    pdf.setStrokeColor(HexColor(col))
    pdf.setLineWidth(lw)
    pdf.setDash(dash or [])
    pdf.line(x,297-y,u,297-v)
    pdf.setDash([])


def txt(x,y,s,pt=12,font=REG,col=INK,align='left',angle=0):
    assert pt>=9
    pdf.saveState()
    pdf.translate(x,297-y)
    pdf.rotate(angle)
    pdf.setFont(font,pt/mm)
    pdf.setFillColor(HexColor(col))
    {'left':pdf.drawString,'mid':pdf.drawCentredString,'end':pdf.drawRightString}[align](0,0,s)
    pdf.restoreState()


def para(x,y,w,s,pt=13,leading=6.1,col=INK,font=REG):
    row = ''
    for word in s.split():
        test = (row+' '+word).strip()
        if row and stringWidth(test,font,pt)>w*mm:
            txt(x,y,row,pt,font,col)
            row = word
            y += leading
        else:
            row = test
    txt(x,y,row,pt,font,col)
    return y+leading


def note(x,y,w,heading,s):
    txt(x,y,heading,14,BOLD,RUST)
    return para(x,y+8,w,s)


def dim(x,y,length,value,vertical=False):
    pdf.saveState()
    pdf.translate(x,297-y)
    if vertical:
        pdf.rotate(-90)
    line(0,297,length,297,.26,MUTED)
    for u in [0,length]:
        line(u-1.2,298.2,u+1.2,295.8,.45,INK)
    txt(length/2,295.3,str(value),11,BOLD,INK,'mid')
    pdf.restoreState()


def scale_bar(x,y,scale):
    for i in range(4):
        box(x+i*500/scale,y,500/scale,2.1,INK if i%2==0 else WHITE,INK,.22)
    for i in range(3):
        txt(x+1000*i/scale,y+7,'0' if not i else f'{i} m',10,BOLD,MUTED,'mid')


def link(x,y,w,h,page):
    pdf.linkRect('',str(page),(x,297-y-h,x+w,297-y),relative=1,thickness=0)


def option_name(d):
    return f"Option {d['number']}   /   {d['code']}   /   {d['title']}"


def extent(d):
    return size(d['width'],d['depth'])


def frame(n,d,name,subtitle):
    pdf.scale(mm,mm)
    pdf.bookmarkPage(str(n))
    opt = option_name(d) if d else 'Both options'
    pdf.addOutlineEntry(f'{n:02}   {opt}   /   {name}',str(n))
    box(0,0,420,4,TEAL if not d or d['both'] else RUST)
    txt(14,15,'PETS ON THE GREEN    /    GARDEN ANIMAL HOUSE',12,BOLD)
    txt(210,15,opt,13,BOLD,TEAL,'mid')
    txt(406,15,DATE+'     /     P01',12,BOLD,MUTED,'end')
    line(14,20,406,20)
    if n>1:
        txt(14,34,name,27,BOLD)
        txt(406,33,subtitle,13,BOLD,RUST,'end')
    line(14,275,406,275,.55,INK)
    txt(14,285,'Concept, not for construction',13,BOLD,RUST)
    txt(112,285,'All dimensions mm, clear internal unless stated',12)
    txt(302,285,'CONTENTS    /    02',11,BOLD,TEAL)
    link(299,277,51,12,2)
    txt(406,285,f'SHEET   {n:02}  /  {len(PAGES):02}',13,BOLD,INK,'end')


images = {}
def photo(path,x,y,w):
    if path not in images:
        with Image.open(path) as im:
            assert im.size==(1800,1125) and im.format=='JPEG'
            buf = BytesIO()
            im.convert('RGB').save(buf,format='JPEG',quality=81,optimize=True)
            images[path] = ImageReader(buf)
    pdf.drawImage(images[path],x,297-y-w*.625,w,w*.625)


def cover():
    txt(14,47,'Pets on the Green garden animal house,',43,SERIF)
    txt(14,66,'builder pack, two options',43,SERIF,TEAL)
    txt(406,48,'WARLINGHAM   /   SURREY',14,BOLD,TEAL,'end')
    txt(406,61,'Concept, not for construction',15,BOLD,RUST,'end')
    for i,d in enumerate(OPTIONS):
        x = 14+i*200
        photo(d['photos'][0],x,79,192)
        box(x,199,192,18,TEAL if not i else RUST)
        txt(x+6,211,option_name(d),17,BOLD,WHITE)
        txt(x,231,extent(d)+' clear',19,BOLD)
        txt(x+192,231,'PLAN    /    %02d'%d['start'],12,BOLD,TEAL,'end')
        para(x,242,189,('The skunk run sits at the front. A solid partition separates the two reptile rooms.' if not i else
                      'The skunk run sits at the right end. Use the rear centre room for storage until Ronnie’s fit-out.'),14,6.5)
        link(x,79,192,180,d['start'])
    txt(14,266,'For comparable quotations only. Verify the site and all proposed sizes before detailed design.',13,BOLD,MUTED)


def contents():
    txt(14,50,'Select a sheet number to open it. Use the footer to return here.',14)
    box(14,60,392,17,INK)
    for x,s in [(20,'DRAWINGS AND VIEWS'),(215,'01    /    TEGU AND IGUANA'),(319,'02    /    IGUANA ONLY')]:
        txt(x,71,s,13,BOLD,WHITE)
    for j in range(len(DETAIL)):
        y = 77+j*14
        if not j%2:
            box(14,y,392,14,PALE)
        txt(20,y+9,DETAIL[j][0],14,BOLD if j<4 else REG)
        for x,d in zip([215,319],OPTIONS):
            num = d['start']+j
            txt(x,y+9,f"{num:02}     /     {d['code']}",14,BOLD,TEAL)
            link(x-4,y,80,14,num)
    line(14,189,406,189)
    txt(14,202,'01    Cover',14,BOLD,TEAL)
    link(14,194,48,13,1)
    txt(82,202,'02    Contents',14,BOLD,TEAL)
    txt(155,202,'03    Quotation scope and design checks',14,BOLD,TEAL)
    link(152,194,135,13,3)
    line(14,211,406,211)
    note(14,224,121,'Compare like for like',
         'Both options give 35.00 m² indoors and about 17.50 m² in runs. Price the L shape. The full rectangle includes open lawn.')
    note(149,224,120,'Read the drawings',
         'Print at actual size on A3. Use written dimensions and check the scale bar. The images show finishes and layout only.')
    note(283,224,121,'Owner decisions  /  13 Dec',
         'All doors are solid. Every viewing window is a fixed acrylic (plastic) panel. No glass, door vision panels or entrance sidelight.')


def notes():
    cols = [
        ('01    Quote each option', [
            ('Base and enclosure','Allow for a removable base on paving or ground screws, an insulated timber shell, partitions, roof, fascia, gutters and all openings. No permanent concrete blockwork.'),
            ('Runs and groundwork','Include frames, secure mesh sides and roofs, timber bases, excavation, soil retention, digging barriers, drainage, substrate and reinstatement.'),
            ('Services and finishes','Allow for power, water, handwashing, drainage, ventilation, heating, lighting, washable finishes and removable features. No food preparation area.'),
            ('Separate allowances','Include the storage shell and power for future heat and UVB. Separate later iguana fit-out and identify any tegu provision. Itemise labour, VAT, exclusions and provisional sums.')]),
        ('02    Survey and detail', [
            ('Site and access','Measure boundaries, fence angle, levels, falls, shade, roots, setbacks, paths and trampoline clearance. Check hand delivery through the side access. Protect the lawn, keep the pool cover closed and work around sessions.'),
            ('Envelope and structure','Confirm foundations, wall and partition thickness, post sizes, eaves, external fit, roof build-up, loading, waterproofing and finished headroom. Match timber and fascia on site.'),
            ('Water and power','Power and water are available. Check routes, capacity, drainage outfall and wash-down provision. Agree handwash location, safe penetrations, controls, monitoring and backup on equipment failure.'),
            ('Openings','Check clear passage, frames, swings, locks, thresholds and pinch protection. Confirm acrylic thickness, support, fixings, movement, scratch resistance and cold bridging.')]),
        ('03    Review before issue', [
            ('Operation and consent','Confirm business use, planning, building control and licensing with Tandridge. Check accessible entry, emergency exit and changeovers. Test concurrent sessions with the operator.'),
            ('Separation','Close the outer door before opening any inner door. Review keeper routes, escape prevention, child safety, predator exclusion, cleaning, isolation, retreat and separate temporary holding.'),
            ('Species and climate','An exotics specialist should review adult sizes, social groups, usable space, shade, temperature gradients, UVB, humidity, ventilation and access to suitable outdoor space.'),
            ('Materials and digging','Check animal contact safety, durability, corrosion, substrate depth and drainage. Review mesh, climb resistance, buried barriers, planting, falls, rock and log support, tunnel stability and rescue access.')])]
    for x,(heading,items) in zip([14,147,280],cols):
        box(x,44,126,15,INK)
        txt(x+4,54,heading,16,BOLD,WHITE)
        for j,(head,s) in enumerate(items):
            y=73+j*51
            txt(x,y,head,15,BOLD,RUST)
            end=para(x,y+8,124,s,13.5,6.1)
            assert end<y+49,(heading,end)
            if j<3:
                line(x,y+41,x+126,y+41)


def swing(x,y,w,axis,sign):
    # Start at the hinge. Use a cubic quarter circle on the leaf radius.
    dx,dy = (w,0) if axis else (0,-w)
    ux,uy = (0,sign*w) if axis else (sign*w,0)
    line(x,y,x+ux,y+uy,.72,RUST)
    a=.55228475
    pdf.setLineWidth(.3)
    pdf.bezier(x+dx,297-y-dy, x+dx+a*ux,297-y-dy-a*uy,
               x+ux+a*dx,297-y-uy-a*dy, x+ux,297-y-uy)


def plan(d):
    scale=40
    both=d['both']
    rooms=d['rooms']
    X=lambda v: 35+v/scale
    Y=lambda v: 66+v/scale
    end=X(d['width'])
    # Clear dimension chains.
    ticks=sorted({r['x'] for r in rooms.values() if r['y']==0}|{d['width']})
    for u in ticks:
        line(X(u),44 if u in (0,d['width']) else 56,X(u),64,.22)
    for a,b in zip(ticks,ticks[1:]):
        dim(X(a),56,(b-a)/scale,b-a)
    dim(X(0),44,d['width']/scale,d['width'])
    for y in (0,3500,d['depth']):
        line(14 if y!=3500 else 25,Y(y),33,Y(y),.22)
    dim(14,Y(0),d['depth']/scale,d['depth'],True)
    for a,h in [(0,3500),(3500,rooms[MR]['h'])]:
        dim(25,Y(a),h/scale,h,True)
    for r in (rooms[I],rooms[L]):
        dim(end+6,Y(r['y']),r['h']/scale,r['h'],True)
        line(end+1,Y(r['y']),end+7,Y(r['y']),.22)
    line(end+1,Y(3500),end+7,Y(3500),.22)
    if both:
        dim(end+6,Y(3500),rooms[SR]['h']/scale,rooms[SR]['h'],True)
    for name,r in rooms.items():
        x,y,w,h=X(r['x']),Y(r['y']),r['w']/scale,r['h']/scale
        box(x,y,w,h,r['colour'])
        if name in (M,S):
            bw,bh=BENCH
            box(x+(w-bw/scale)/2,y+1.4,bw/scale,bh/scale,'#E6CDAC')
            txt(x+w/2,y+8.5,'Bench  /  '+size(*BENCH),10,BOLD,INK,'mid')
    for name,r in rooms.items():
        x,y,w,h=X(r['x']),Y(r['y']),r['w']/scale,r['h']/scale
        if name in DIG:
            for a,b,u,v in [(x,y,x+w,y),(x+w,y,x+w,y+h),(x+w,y+h,x,y+h),(x,y+h,x,y)]:
                line(a,b,u,v,.78,MUTED,[2,1])
    for name,r in rooms.items():
        if name not in DIG:
            box(X(r['x']),Y(r['y']),r['w']/scale,r['h']/scale,None,INK,1.05)
    # Centre-bay depth chain projects past the continuous right-hand room.
    line(X(rooms[S]['x'])+1,Y(rooms[L]['y']),end+1,Y(rooms[L]['y']),.22,MUTED,[1.5,1.5])
    # Indicative features on the C07 grid.
    for y in (1530,2250,2970):
        box(X(480-330),Y(3500+y-349),660/scale,698/scale,'#D2E1D8',MUTED)
    for a,b,ra,rb in limbs:
        line(X(a[0]*1000),Y(3500-a[1]*1000),X(b[0]*1000),Y(3500-b[1]*1000),
             (ra+rb)*1000/scale,'#AB794E')
    txt(X(480),Y(5750),'Lift-up lids',10,BOLD,INK,'mid',90)
    txt(X(2690),Y(5450),'Log lookout',10,BOLD,RUST,'mid')
    # Name, dimensions and area are printed from the same records as the tables.
    for name,r in rooms.items():
        x,y=X(r['x']+r['w']/2),Y(r['y']+r['h']/2)
        if name==L:
            x=X(r['x']+650)
        if name==MR:
            y=Y(7090)
        if name==SR:
            if both:
                x=X(7900)
            else:
                y=Y(1330)
        if name in (M,S):
            y-=2
        pdf.saveState()
        pdf.translate(x,297-y)
        if name==SR and not both:
            pdf.rotate(90)
        for j,value in enumerate(label(d,'plan',name)):
            txt(0,297+1.4+(j-1)*5.6,value,12 if not j else 11,BOLD if not j else REG,INK,'mid')
        pdf.restoreState()
    for k,o in d['ops'].items():
        a,c,u,w,sign = (o[key] for key in ('axis','c','u','w','swing'))
        x,y=X(u if a else c),Y(c if a else u)
        dx,dy=(w/scale,0) if a else (0,w/scale)
        col=RUST if sign else BLUE
        line(x,y,x+dx,y+dy,1.65,WHITE)
        if sign:
            swing(x,y+dy,w/scale,a,sign)
            line(x,y,x+dx,y+dy,.32,RUST,[1.2,.9])
        else:
            line(x,y,x+dx,y+dy,1.45,BLUE)
        mx,my=x+dx/2,y+dy/2
        if a:
            my+=5.2 if k in ('D1','D5','D6') else -4.3
        else:
            mx+=6 if k in ('D3','W3','D6') else -6
        box(mx-4.6,my-2.7,9.2,5.4,col)
        txt(mx,my+1.3,k,10,BOLD,WHITE,'mid')
        d['symbols'].add(k)
    o=d['ops']['D1']
    x=X(o['u']+o['w']/2)
    y=Y(o['c'])+27
    line(x,y,x,y+10,.6,TEAL)
    for i in (-1,1):
        line(x,y,x+i*2,y+3,.6,TEAL)
    txt(x,y+16,'Lawn entrance',12,BOLD,TEAL,'mid')
    txt(137,215,'Rear fence at top   /   Lawn below',14,BOLD)
    txt(137,223,'North unverified. Swings are indicative. Right-hand chain shows centre bay depths.',11)
    scale_bar(137,234,scale)
    txt(197,238,'1:40 at A3   /   Print at 100%',11,BOLD)
    txt(137,252,'External size = '+extent(d)+' + wall build-up (TBC)',13,BOLD,RUST)
    txt(137,261,'Allow for partitions, run posts, roof edges and site clearances.',11)
    # Keyed setting-out dimensions on the same sheet as the opening symbols.
    x=324
    box(x,41,82,14,INK)
    txt(x+3,50,'Trial openings   /   mm',14,BOLD,WHITE)
    for dx,s in [(3,'Ref'),(17,'W × H'),(49,'Offset')]:
        txt(x+dx,63,s,11,BOLD,MUTED)
    for j,(key,o) in enumerate(d['ops'].items()):
        y=66+10*j
        if not j%2:
            box(x,y,82,10,PALE)
        ref,dims,offset=label(d,'plan',key)
        txt(x+3,y+6.7,ref,11,BOLD,RUST if o['swing'] else BLUE)
        txt(x+17,y+6.7,dims,11)
        txt(x+49,y+6.7,offset,11)
    line(x,177,406,177)
    txt(x,185,'SOLID door',11,BOLD,RUST)
    txt(x+34,185,'Fixed ACRYLIC panel',11,BOLD,BLUE)
    line(x,192,x+10,192,.8,MUTED,[2,1])
    txt(x+13,193.4,'Mesh over timber base',11)
    para(x,204,81,'Measure from the named end of the room wall to the nearest opening edge. Front means lawn. Left and right follow this plan.',11.5,5.5)
    txt(x,236,f"Wall names and notes   /   {d['start']+1:02}",12,BOLD,TEAL)
    link(x,229,82,11,d['start']+1)
    txt(x,250,area(d['indoor']+d['runs'])+' clear',17,BOLD)
    txt(x,259,'Rooms and runs only',11,REG,MUTED)


def table(y,widths,heads,rows,rh,pt=12):
    assert sum(widths)==392
    box(14,y,392,13,INK)
    x=14
    for w,h in zip(widths,heads):
        txt(x+3,y+8.6,h,12,BOLD,WHITE)
        x+=w
    y+=13
    for j,row in enumerate(rows):
        assert len(row)==len(widths)
        if not j%2:
            box(14,y,392,rh,PALE)
        x=14
        for i,(w,value) in enumerate(zip(widths,row)):
            col=INK
            if row[0][0] in 'DW' and i in (0,4):
                col=RUST if row[0][0]=='D' else BLUE
            font=BOLD if i==0 else REG
            lines=value.split('\n')
            for k,s in enumerate(lines):
                assert stringWidth(s,font,pt)/mm < w-5,(s,w)
                txt(x+3,y+rh/2+pt*.12+(k-(len(lines)-1)/2)*5.4,s,pt,font,col)
            x+=w
        y+=rh
    line(14,y,406,y)
    return y


def openings(d):
    rows=[]
    for k,o in d['ops'].items():
        ref,dims,offset=label(d,'schedule',k)
        wall=f"{o['room']} {o['side']}  /  {o['other']}"
        use=o['note']
        if not o['swing']:
            use+=f" Sill +{HEAD-o['h']}."
        rows.append([ref,wall,dims,offset,o['kind'],use])
    table(47,[18,92,43,43,57,139],['Ref','Datum room wall  /  other side','W × H','Edge offset','Type','Use and trial sill level'],rows,13 if d['both'] else 14.3,12.5)
    both=d['both']
    note(14,216,122,'How to set out',
         'Measure to the near edge from the indicated end of the first room wall. Front faces the lawn. Use plan left and right. Sizes are nominal. Confirm clear widths, frames, hinges and rough openings.')
    note(148,216,124,'D5 and D6  /  keeper access',
         'Lockable solid leaves with independent, night-lockable low hatches. Trial D5 hatch 320 × 380 and D6 hatch 350 × 400. The model uses 350 × 383 on both. Confirm passage and leaf strength. No lobby hatches.')
    note(283,216,123,'Check before ordering',
         ('Trial panel heads +1950. W2 to D6 leaves 100. Resolve the narrow framing at both reptile doors. Check D4 and D7 swings in the 1100 lobby. W3 and W4 are absent.' if both else
          'Trial panel heads +1950. W5 leaves only 30 at right and W1 to D5 leaves 130. W3 is fixed beside D2. W4 at D3 is omitted. Check frame margins and swing space.'))


def room_sheet(d):
    specs={
        M:('Timber lining, sandy earth-tone floor.\nDesert outcrop, logs and trial bench.',
           'Allow for three or four meerkats. Test for four.\nCheck refuge, sightlines and separate holding.'),
        S:('Timber lining, sandy earth-tone floor.\nWoodland den and trial bench.',
           'One adult striped skunk. Provide a quiet retreat.\nConfirm cleaning, air change and isolation.'),
        L:('Secure lobby. Confirm non-slip floor,\ncleanable lining and handwash point.',
           'Manage visitors through two doors. Check exit,\nturning space and separation during changeover.'),
        I:('Timber-lined storage shell first.\nAllow power for future heat and UVB.',
           'One green iguana. Review adult climbing space,\nbasking, humidity and future outdoor needs.'),
        T:('Timber lining. Trial substrate, logs,\nhide, rock slab and shallow pool.',
           'Dedicated tegu room. Confirm substrate, heat,\nUVB, ventilation, humidity and secure servicing.'),
        MR:('Timber base, mesh above and over.\nDigging substrate above drainage.',
            'Dedicated run. Allow lift-up tunnel lids and a log\nlookout with independent supports. Check rescue.'),
        SR:('Timber base, mesh above and over.\nDigging substrate above drainage.',
            'Dedicated run. Keep the keeper route clear.\nCheck shade, cover and space for movement.')}
    rows=[]
    for k in [M,MR,S,SR,L,T,I]:
        if k in d['rooms']:
            rows.append([*label(d,'schedule',k),*specs[k]])
    y=table(45,[49,41,33,115,154],['Room or run','W × depth','Area','Proposed finishes and features','Care and operation to review'],rows,18 if d['both'] else 21,12.5)
    txt(14,y+10,f"Indoor    {area(d['indoor'])}          /          Runs    {area(d['runs'])}          /          Total clear    {area(d['indoor']+d['runs'])}",14,BOLD,TEAL)
    if d['both']:
        txt(406,y+10,'Run depth rounded to 1167. Areas shown to two decimals.',11,REG,MUTED,'end')
    line(14,201,406,201)
    note(14,213,122,'Ronnie  /  adult space',
         ('The 2250 room length falls below the project’s adult comparisons of 10 ft (3048) and 12 ft. Even the 2400 depth falls short. Seek specialist review before accepting this layout.' if d['both'] else
          'The 3500 length exceeds the project’s 10 ft (3048) comparison but falls short of its 12 ft benchmark. Check usable climbing height and the full habitat with an exotics specialist before changing use.'))
    note(147,213,123,'Tegu  /  usable space' if d['both'] else 'C01  /  opening changes',
         ('The owner’s test is 2400 × 1200 × 1200. The depth matches the long side. Confirm the usable volume after substrate, heat lamps and fittings. Keep both reptiles separate.' if d['both'] else
          'All six doors are solid. Retain W1, W2, W3 and W5 as fixed acrylic. Remove the 300 × 900 panel beside the skunk door. Keep the lockable hatch in each run door. The clear layout stays unchanged.'))
    note(281,213,124,'Mammal sessions',
         'Test four visitors plus a keeper per room, with accessible seating and escape routes. '+('Check the rotated meerkat minimum and the shorter skunk run for pacing.' if d['both'] else 'Check keeper access in the narrow skunk run and confirm the trial centre split.')+' Neither run serves a reptile.')


def elevation(d):
    # Project the garden face. Mesh is a symbol, with openings shown behind it.
    s=40
    x,y=30,118
    roof,ceiling,mesh,base=[HEIGHTS[k] for k in ('overall','ceiling','mesh','base')]
    txt(14,49,'A    /    Garden elevation',16,BOLD)
    def house(a,b,w):
        box(a,b-roof/s,w,roof/s,'#EBD1AC',INK,.45)
        for j in range(1,int(w/3)):
            line(a+3*j,b-ceiling/s,a+3*j,b,.14,'#AB865D')
        box(a,b-roof/s,w,(roof-ceiling)/s,INK)
    def run(a,b,w):
        for j in range(1,int(w/3)):
            line(a+3*j,b-mesh/s,a+3*j,b-base/s,.16,MUTED)
        for j in range(1,int((mesh-base)/120)):
            line(a,b-base/s-j*3,a+w,b-base/s-j*3,.15,MUTED)
        box(a,b-base/s,w,base/s,'#D9AB77',INK,.4)
        box(a,b-mesh/s,w,mesh/s,None,INK,.65)
        line(a,b-mesh/s,a+w,b-mesh/s,.9,INK)
    house(x,y,(d['rooms'][S]['x']+d['rooms'][S]['w'])/s)
    for k in ('W1','D5','D1','W2','D6'):
        o=d['ops'][k]
        if not o['axis']:
            continue
        a,w=x+o['u']/s,o['w']/s
        h=o['h']/s
        if o['swing']:
            box(a,y-h,w,h,'#365452',INK)
            box(a+w-4,y-h/2,3,.9,WARM)
        else:
            box(a,y-HEAD/s,w,h,'#D0EBF1',BLUE,.8)
        txt(a+w/2,y+6,k,10,BOLD,RUST if o['swing'] else BLUE,'mid')
        d['front'].add(k)
    for k in DIG:
        r=d['rooms'][k]
        run(x+r['x']/s,y,r['w']/s)
    dim(x-7,y-roof/s,roof/s,roof,True)
    width=d['width']/s
    line(x-2,y,x+width+2,y,.36,INK)
    dim(x,133,width,d['width'])
    txt(14,144,'W1 and D5 behind the left mesh. '+('W2 and D6 behind the right mesh.' if d['both'] else 'W2 faces the lawn. D6 is on the end wall.'),12)
    txt(14,159,'B    /    Run and centre bay sections',16,BOLD)
    for a,k,b,section in [(26,MR,232,'Meerkats'),(158,SR,232,'Skunk')]:
        r=d['rooms'][k]
        length=r['h'] if k==MR or d['both'] else r['w']
        w=length/s
        soil=DIG[k]
        txt(a,169,section,12,BOLD,TEAL)
        box(a,b-mesh/s,w,mesh/s,PALE)
        run(a,b,w)
        house(a+w,b,20)
        line(a+w,b-ceiling/s,a+w+20,b-ceiling/s,.6,WHITE)
        box(a+w+1,b-ceiling/s+.3,18,ceiling/s-.6,WHITE)
        txt(a+w+10,b-30,'Room',10,BOLD,MUTED,'mid',90)
        box(a,b,w,soil/s,WARM,MUTED)
        line(a,b+soil/s,a+w,b+soil/s,.9,RUST)
        line(a-2,b,a+w+23,b,.55,INK)
        dim(a-8,b-mesh/s,mesh/s,mesh,True)
        dim(a+w+5,b-base/s,base/s,base,True)
        line(a+w,b-base/s,a+w+6,b-base/s,.22,MUTED)
        dim(a,264,w,length)
        txt(a if k==SR else a+3,b+soil/s+5.7 if k==SR else b+13,f'{soil} min. usable soil',11,BOLD,RUST)
    # Cut through the lobby and Ronnie at W5, looking along the building.
    a=216
    b=232
    r=d['rooms'][L]
    split=a+r['h']/s
    rear=split+d['rooms'][I]['h']/s
    txt(a,169,'Centre bay through W5',12,BOLD,TEAL)
    box(a,b-roof/s,rear-a,roof/s,None,INK,.6)
    box(a,b-roof/s,rear-a,(roof-ceiling)/s,INK)
    line(a,b,rear,b,.9,INK)
    lo=HEAD-d['ops']['W5']['h']
    line(split,b,split,b-lo/s,1.1,INK)
    line(split,b-lo/s,split,b-HEAD/s,1.2,BLUE)
    line(split,b-HEAD/s,split,b-ceiling/s,1.1,INK)
    txt((a+split)/2,b-24,'Lobby',11,BOLD,INK,'mid')
    txt((split+rear)/2,b-24,'Ronnie',11,BOLD,INK,'mid')
    txt(split+3,b-36,'W5',10,BOLD,BLUE)
    dim(rear+6,b-ceiling/s,ceiling/s,ceiling,True)
    dim(a,244,split-a,r['h'])
    dim(split,244,rear-split,d['rooms'][I]['h'])
    txt(a,255,'Ceiling underside shown at trial level.',11)
    txt(a,262,'Usable headroom to be confirmed by builder.',11)
    x=316
    box(x,43,90,86,PALE)
    txt(x+5,54,'Trial levels',16,BOLD)
    for j,(name,h) in enumerate([('House overall',roof),('Run mesh roof',mesh),('Ceiling underside',ceiling),('Solid leaf height',DOOR[1]),('Timber base',base),('Floor / soil datum',0)]):
        txt(x+5,66+j*10,name,12)
        txt(400,66+j*10,str(h),12,BOLD,TEAL,'end')
    note(x,141,89,'To be confirmed by builder',
         'Usable internal height, finished levels, foundations, thresholds, wall build-up and thickness, roof build-up, falls, drainage and external sizes.')
    note(x,198,89,'Below the soil line',
         'Add drainage and a secure digging barrier below usable substrate. Confirm excavation depth and ground conditions. Mesh spacing is schematic.')
    scale_bar(x,254,s)


def view(d,j):
    both=d['both']
    labels=[
        ('Garden approach','The single solid entrance D1 leads to the shared lobby. The left run projects towards the lawn.',
         'Skunk end','D6 and W2 face the front run. Check clearance to the path and keep loose rocks and plants clear of the door swing.' if both else
         'W2 looks onto the lawn. The narrow run wraps the right end, with D6 in the side wall.'),
        ('From the lawn','The entrance wall is cut away. D2 is on the left and D3 on the right. There is no skunk lobby panel.',
         'Viewing panels','W6 and W5 flank the solid doors to the tegu and Ronnie. Check both swings in the shallow lobby.' if both else
         'W5 sits right of Ronnie’s solid door. The narrow W3 is fixed beside D2 on the left.'),
        ('Fronts removed','The tegu room is on the left. A full divider separates it from Ronnie’s climbing space on the right.' if both else
         'Ronnie’s room occupies the full rear centre bay. The lobby partition is hidden to show the proposed rockwork and climbing logs.',
         'Future fit-out','Price the storage shell and power now. Specialist review is needed before fixing branches, lighting, heat sources or platforms.'),
        ('Cutaway','The roof and mesh tops are removed. Walls are cut low to expose the lobby and the separate keeper routes.',
         'Habitat features','Desert outcrop on the left, woodland den on the right. Support the outdoor log separately from the tunnel.')]
    h1,p1,h2,p2=labels[j]
    photo(d['photos'][j],14,43,320)
    txt(14,256,'Illustrative view only. Use the dimensioned sheets for pricing.',13,BOLD,MUTED)
    txt(334,256,f"PLAN    /    {d['start']:02}",12,BOLD,TEAL,'end')
    link(295,247,39,13,d['start'])
    # Small locator on the same grid, rear at top.
    focus=[{MR,SR},{L},{I,T},set(d['rooms'])][j]
    a=344
    k=61/d['width']
    txt(a,48,'VIEW LOCATION',11,BOLD,TEAL)
    for name,r in d['rooms'].items():
        box(a+k*r['x'],55+k*r['y'],k*r['w'],k*r['h'],('#D4AC76' if name in DIG else TEAL) if name in focus else PALE,INK)
    line(a,109,406,109)
    y=note(a,121,62,h1,p1)
    y=note(a,y+11,62,h2,p2)
    assert y<272,(j,y)


DETAIL=[
    ('Clear floor plan','1:40 at A3   /   Trial set-out',plan),
    ('Door and window schedule','Proposed openings   /   Width × height',openings),
    ('Room and run schedule','Clear floor areas   /   Care review',room_sheet),
    ('Garden elevation and sections','1:40 at A3   /   Trial heights',elevation),
    ('View from the lawn','Exterior   /   NTS',0),
    ('Inside the lobby','Entrance wall removed   /   NTS',1),
    ('Reptile accommodation','Trial furnishings   /   NTS',2),
    ('Roof-off layout','High cutaway   /   NTS',3),
]
PAGES=[(None,'Cover','',cover),(None,'Contents','Sheet index',contents),
       (None,'Quotation scope and design checks','For both options   /   Site verification required',notes)]
for option in OPTIONS:
    option['start']=len(PAGES)+1
    PAGES.extend((option,*p) for p in DETAIL)


def build():
    global pdf
    images.clear()
    rl_config.useA85 = False  # Keep JPEG data in binary form.
    for d in OPTIONS:
        check(d)
        d['plan'].clear()
        d['schedule'].clear()
        d['symbols']=set()
        d['front']=set()
    output=BytesIO()
    pdf=Canvas(output,pagesize=(420*mm,297*mm),pageCompression=1)
    pdf.setTitle(TITLE)
    pdf.setAuthor('Pets on the Green')
    for n,(d,name,subtitle,draw) in enumerate(PAGES,1):
        print(f"{n:02}   {d['code'] if d else 'All'}   {name}")
        frame(n,d,name,subtitle)
        if isinstance(draw,int):
            view(d,draw)
        elif d:
            draw(d)
        else:
            draw()
        pdf.showPage()
    for d in OPTIONS:
        check_labels(d)
    pdf.save()
    data=output.getvalue()
    assert len(data)<20_000_000
    OUT.write_bytes(data)
    print(f'{OUT}   {len(data):,} bytes')
    print('C01 changes',*CHANGES,sep='\n  ')
    print('Resolve D5 and D6 hatch sizes (trial 320 × 380 and 350 × 400, model 350 × 383 on both).')
    print('C03 skunk run depth rounds to 1167. Check D6 clearance, the 1100 lobby and C01 W5 framing.')
    print('Review Ronnie’s adult space, site fit, construction build-ups, framed openings, swings,')
    print('usable height, services, digging and drainage, welfare, access and approvals.')


if __name__=='__main__':
    build()
