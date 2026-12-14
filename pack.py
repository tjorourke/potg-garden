"""Build PotG-builder-pack.pdf from the clear layouts and rendered JPEGs.

Run python3 pack.py from the repo root. The plan grid is in millimetres,
measured right and down from the rear left corner.
"""
import sys
from io import BytesIO
from pathlib import Path
from itertools import combinations

sys.dont_write_bytecode = True
from c02 import (C01, C03, SHOTS_C01, SHOTS_C03, M, S, L, I, T, MR, SR,
                 DOOR, HEAD, HEIGHTS, BENCH, GUIDE, SOIL)
from habitat import limbs

# Prefer this interpreter's Pillow to the older binary in the PDF cache.
cache = '/tmp/potgpdf'
if cache in sys.path:
    sys.path.remove(cache)
sys.path.append(cache)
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
REVISION = {'C03':'Rev A', 'C01':'Rev A'}
DIG = {MR:914.4, SR:304.8}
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
    both = T in src['bounds']
    rear_edge = max(r[3] for r in src['rooms'])
    rooms = {}
    for x,y,right,rear,name,colour in src['rooms']:
        x,y,w,h = [round(v*1000) for v in (x,rear_edge-rear,right-x,rear-y)]
        rooms[name] = dict(x=x, y=y, w=w, h=h, colour=colour, area=w*h)
    # Datum room, adjacent space and trial swing sign on the sheet.
    links = {'D1':(L,'Lawn',1), 'D2':(L,M,-1), 'D3':(L,S,1), 'D4':(I,L,1),
             'D5':(M,MR,1), 'D6':(S,SR,1), 'D7':(T,L,1),
             'W1':(M,MR,0), 'W2':(S,SR,0), 'W5':(I,L,0), 'W6':(T,L,0)}
    openings = {}
    for ref, (axis, fixed, start, *width) in (src['doors'] | src['panels']).items():
        name, other, swing = links[ref]
        w, h = DOOR if swing else (round(width[0]*1000), round(src['heights'][ref]*1000))
        u = round(1000*start) - (w//2 if swing else 0)
        c = round(1000*(rear_edge-fixed if axis else fixed))
        if not axis:
            u = round(rear_edge*1000)-u-w
        r = rooms[name]
        low = u-r['x' if axis else 'y']
        high = r['w' if axis else 'h']-low-w
        corner = ('left' if axis else 'rear') if low < high else ('right' if axis else 'front')
        openings[ref] = dict(axis=axis, c=c, u=u, w=w, h=h, room=name,
                             other=other, swing=swing, kind=SOLID if swing else FIXED,
                             corner=corner, offset=min(low,high))
    indoor = sum(r['area'] for n,r in rooms.items() if n not in DIG)
    runs = sum(rooms[n]['area'] for n in DIG)
    return dict(number=number, code=code, title=title, both=both, rooms=rooms, ops=openings,
                width=max(r['x']+r['w'] for r in rooms.values()),
                depth=max(r['y']+r['h'] for r in rooms.values()), indoor=indoor, runs=runs,
                photos=[Path('renders')/('PotG-'+code)/(shot[0]+'.jpg') for shot in shots],
                plan={}, front=set(), symbols=set())


OPTIONS = [register(C03,1,'C03','Tegu and iguana',SHOTS_C03),
           register(C01,2,'C01','Iguana only',SHOTS_C01)]


def check(d):
    rooms, ops = d['rooms'], d['ops']
    assert (d['width'],d['depth']) == (10500 if d['both'] else 9000,7500)
    for name,r in rooms.items():
        assert r['w']>0 and r['h']>0 and r['area']==r['w']*r['h'],name
        assert 0<=r['x']<=d['width']-r['w'] and 0<=r['y']<=d['depth']-r['h'],name
    for a,b in combinations(rooms.values(),2):
        assert any(a[c]+a[k] <= b[c] or b[c]+b[k] <= a[c] for c,k in [('x','w'),('y','h')])

    assert d['indoor']==rooms[SR]['x']*rooms[S]['h']
    assert d['runs']==3500*4000 + 1000*3500
    assert d['indoor']+d['runs']==sum(r['area'] for r in rooms.values())==d['width']*3500+3500*4000
    assert rooms[SR]['x']==rooms[S]['x']+rooms[S]['w'] and rooms[SR]['y']==0
    assert rooms[MR]['y']==rooms[M]['h'] and rooms[SR]['h']==rooms[S]['h']
    assert entry_gap(d)>=100
    assert set(ops)==set('D1 D2 D3 D4 D5 D6 W1 W2 W5'.split()) | ({'D7','W6'} if d['both'] else set())
    for rm in GUIDE.keys() & rooms.keys():
        assert sorted(o['kind'] for o in ops.values() if o['room']==rm)==[FIXED,SOLID]
    for k,o in ops.items():
        axis,c,u,w = (o[i] for i in ('axis','c','u','w'))
        assert o['offset'] >= 100 and 0 < o['h'] <= HEIGHTS['ceiling']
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
            assert c in (y,y+depth) and x+100 <= u < u+w <= x+span-100, (k,name)
            if name == o['room']:
                low,high = u-x,x+span-u-w
                assert o['corner']==(('left' if axis else 'rear') if low<high else ('right' if axis else 'front'))
                assert o['offset']==min(u-x,x+span-u-w)
        for r in rooms.values():
            if o['other']=='Lawn' and r['y']==c:
                assert r['x']+r['w']<=u or r['x']>=u+w
    for (ka,a),(kb,b) in combinations(ops.items(),2):
        if (a['axis'],a['c']) == (b['axis'],b['c']):
            assert a['u']+a['w']+100 <= b['u'] or b['u']+b['w']+100 <= a['u'], (ka,kb)


def label(d, key):
    """Record the text used by each on-plan label."""
    if key in d['ops']:
        o = d['ops'][key]
        fields = key,size(o['w'],o['h']),f"{o['offset']} {o['corner']}"
    else:
        r = d['rooms'][key]
        fields = key,size(r['w'],r['h']),area(r['area'])
    assert key not in d['plan']
    d['plan'][key] = fields
    return fields


def check_labels(d):
    assert d['plan'].keys() == d['rooms'].keys() | d['ops'].keys()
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


def check_printed_plan(page,d):
    """Check the finished drawing, including the tags, against the register."""
    text=' '.join(page.get_text().split())
    for name,r in d['rooms'].items():
        assert f"{name} {size(r['w'],r['h'])} {area(r['area'])}" in text,name
    for ref,o in d['ops'].items():
        tag='SOLID' if ref.startswith('D') else 'ACRYLIC'
        expected=f"{ref} {tag} {size(o['w'],o['h'])} {o['offset']} {o['corner']}"
        assert text.count(expected)==1,ref
    assert extent(d) in text


# Sheet graphics. All positions in paper millimetres, all text sizes in points.
def box(x,y,w,h,fill,edge=None,lw=.3):
    if fill:
        pdf.setFillColor(HexColor(fill))
    if edge:
        pdf.setStrokeColor(HexColor(edge))
    pdf.setLineWidth(lw)
    pdf.rect(x,297-y-h,w,h,fill=bool(fill),stroke=bool(edge))


def line(x,y,u,v,lw=.32,col=RULE,dash=None):
    if dash:
        # Some SVG readers ignore the stroke dash array.
        length=((u-x)**2+(v-y)**2)**.5
        offset=0
        while offset<length:
            a,b=offset/length,min(1,(offset+dash[0])/length)
            line(x+a*(u-x),y+a*(v-y),x+b*(u-x),y+b*(v-y),lw,col)
            offset+=sum(dash)
        return
    pdf.setStrokeColor(HexColor(col))
    pdf.setLineWidth(lw)
    pdf.line(x,297-y,u,297-v)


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


def frame(n,d,name,draw):
    pdf.scale(mm,mm)
    pdf.bookmarkPage(str(n))
    opt = option_name(d) if d else 'Both options'
    pdf.addOutlineEntry(f'{n:02}   {opt}   /   {name}',str(n))
    box(0,0,420,4,TEAL if not d or d['both'] else RUST)
    txt(14,15,'PETS ON THE GREEN    /    GARDEN ANIMAL HOUSE',12,BOLD)
    txt(210,15,opt,15,BOLD,TEAL,'mid')
    revision=REVISION[d['code']] if d else 'Rev A'
    txt(406,15,DATE+'     /     '+revision,12,BOLD,MUTED,'end')
    line(14,20,406,20)
    if draw is plan:
        subtitle=f"{extent(d)} clear   /   {area(d['indoor']+d['runs'])}   /   Plan 1:40 at A3"
        txt(14,34,name,25,BOLD)
        txt(406,33,subtitle,14,BOLD,RUST,'end')
    line(14,275,406,275,.55,INK)
    txt(14,285,'Concept, not for construction',13,BOLD,RUST)
    txt(112,285,'Illustrative views only   /   Do not scale' if draw is views else
        'Clear internal dimensions in mm   /   Verify on site',12)
    if d:
        for x,target,title in [(242,cover,'COVER'),(282,plan,'PLAN'),(318,views,'VIEWS')]:
            index=page_of(None if target is cover else d,target)
            if index and index!=n:
                txt(x,285,f'{title}   {index:02}',11,BOLD,TEAL)
                link(x-2,277,32,12,index)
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


def page_of(d,draw):
    return next((i for i,(option,_,fn) in enumerate(PAGES,1) if d is option and fn is draw),None)


def entry_gap(d):
    run = d['rooms'][MR]
    return d['ops']['D1']['u'] - (run['x'] + run['w'])


def comparison(d,k):
    room = d['rooms'][k]
    depth,length = sorted((room['w'],room['h']))
    minimum,ideal = GUIDE[k]
    meets = all(a>=b for a,b in zip((length,depth,HEIGHTS['ceiling']),minimum))
    return (d['code']+'   /   '+k, size(room['w'],room['h']),
            'Yes' if meets else 'No', str(max(0,ideal[0]-length)))


def guide_text(k):
    (l,d,h),(goal,(lo,hi),(z,top))=GUIDE[k]
    depth=str(lo) if lo==hi else f'{lo} to {hi}'
    height=f'{z} to {top}' if top else f'{z} or more'
    yield f'Minimum {size(l,d)} floor, at least {h} tall.'
    yield f'Ideal {goal} × {depth} floor, {height} tall.'
    if k==T:
        yield f'Allow {SOIL[0]} to {SOIL[1]} of soil.'


def cover(n,d):
    txt(14,40,'Garden animal house',41,SERIF)
    txt(406,38,'Builder quotation pack   /   Warlingham, Surrey',18,BOLD,TEAL,'end')
    for i,option in enumerate(OPTIONS):
        y=50+113*i
        photo(option['photos'][3],14,y,140)
        box(14,y+87.5,140,14,TEAL if not i else RUST)
        txt(19,y+96.5,option_name(option),15,BOLD,WHITE)
        if (index:=page_of(option,plan)):
            txt(149,y+96.5,f'PLAN   {index:02}',12,BOLD,WHITE,'end')
            link(14,y,140,101.5,index)

    for x,title,items in [
        (166,'Quote each option separately',[
            'Removable foundations, insulated timber shell, partitions, roof and rainwater goods.',
            'Doors, acrylic panels, secure runs, washable finishes and habitat fittings.',
            'Water, handwashing, drainage, ventilation, power, heat and UVB. Itemise labour and VAT.']),
        (290,'Confirm before pricing',[
            'Survey boundaries, access, levels and drainage. Allow for wall and roof thickness.',
            'Check door swings, keeper access, escape routes, mesh and independent hatch locks.',
            'Confirm services, planning, licensing and building control. Seek specialist review.'])]:
        txt(x,56,title,17,BOLD,TEAL)
        y=66
        for item in items:
            box(x,y-2.8,1.9,1.9,TEAL)
            y=para(x+5,y,111,item,13,6.6)+3
        assert y<=119,(title,y)

    skunk=OPTIONS[0]['rooms'][S]
    box(166,119,240,28,WARM)
    txt(171,127,'Skunk room   /   Both options',13,BOLD,RUST)
    txt(171,134,f"Owner-approved {size(skunk['w'],skunk['h'])}, below the",13)
    txt(171,141,'earlier 3000 × 3500 minimum. Review with keeper.',13)
    txt(290,127,'C01   /   Entrance clearance',13,BOLD,RUST)
    txt(290,134,f'{entry_gap(OPTIONS[1])} from the meerkat run to the edge of D1.',13)
    txt(290,141,'Check the frame and approach on site.',13)

    txt(166,161,'Owner’s enclosure guide',20,BOLD)
    txt(406,161,'One adult per room   /   mm',13,BOLD,TEAL,'end')
    for x,k,title in [(166,I,'Green iguana'),(290,T,'Argentine black and white tegu')]:
        txt(x,172,title,14,BOLD,TEAL)
        for j,value in enumerate(guide_text(k)):
            assert stringWidth(value,REG,13)<=116*mm
            txt(x,181+j*7,value,13)
    columns=[166,238,307,356]
    for x,title in zip(columns,['Room','Clear floor (W × D)','Meets minimum?','Length shortfall']):
        txt(x,211,title,12.5,BOLD,MUTED)
    y=215
    for option in OPTIONS:
        for k in (T,I):
            if k in option['rooms']:
                line(166,y,406,y)
                for x,value in zip(columns,comparison(option,k)):
                    txt(x,y+8,value,14,BOLD,TEAL if x==307 else INK)
                y+=11.5
    line(166,y,406,y)
    end=para(166,257,240,"Use the longer side for length. The shortfall is the gap to the ideal length. "
             f"The minimum check assumes a {HEIGHTS['ceiling']} ceiling. Verify usable height after soil and fittings.",12.5,6.3,MUTED)
    assert end<275


def swing(x,y,w,axis,sign):
    # Start at the hinge. Use a cubic quarter circle on the leaf radius.
    dx,dy = (w,0) if axis else (0,-w)
    ux,uy = (0,sign*w) if axis else (sign*w,0)
    line(x,y,x+ux,y+uy,.72,RUST)
    a=.55228475
    pdf.setLineWidth(.3)
    pdf.bezier(x+dx,297-y-dy, x+dx+a*ux,297-y-dy-a*uy,
               x+ux+a*dx,297-y-uy-a*dy, x+ux,297-y-uy)


def plan(n,d):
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
    # Indicative features on the C07 grid.
    for y in (1530,2250,2970):
        box(X(480-330),Y(3500+y-349),660/scale,698/scale,'#D2E1D8',MUTED)
    for a,b,ra,rb in limbs:
        line(X(a[0]*1000),Y(3500-a[1]*1000),X(b[0]*1000),Y(3500-b[1]*1000),
             (ra+rb)*1000/scale,'#AB794E')
    txt(X(480),Y(5750),'Lift-up lids',10,BOLD,INK,'mid',90)
    txt(X(2690),Y(5450),'Log lookout',10,BOLD,RUST,'mid')
    for name,r in rooms.items():
        x,y=X(r['x']+r['w']/2),Y(r['y']+r['h']/2)
        if name==L:x+=-39 if both else 16
        if name==MR:y=244
        if name==SR:y=93
        if name==M:y=95
        if name==S:x,y=x-13,95
        if name in (I,T):y=83
        pdf.saveState()
        pdf.translate(x,297-y)
        if name==SR:pdf.rotate(90)
        for j,value in enumerate(label(d,name)):
            txt(0,297+1.4+(j-1)*5.6,value,12 if not j else 11,BOLD if not j else REG,INK,'mid')
        pdf.restoreState()
    # Each tag is attached to its actual opening, with the datum on the third line.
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
        if k in ('D2','D3'):
            tx,ty=mx+sign*16,my-25
            line(mx,y,tx,ty+8,.34,col)
        elif not a:
            tx,ty=mx-16,my
            line(tx+13,my,mx,my,.34,col)
        elif k in ('D1','D5'):
            tx,ty=mx+(13 if k=='D5' else 0),my+32
            if k=='D5':
                line(x+dx,my,tx,ty-8,.32,col)
        else:
            tx,ty=mx,my-12
            line(mx,my,mx,ty+8,.32,col)
        ref,dims,offset=label(d,k)
        tag=ref+('  SOLID' if sign else '  ACRYLIC')
        for j,value in enumerate((tag,dims,offset)):
            txt(tx,ty+1.2+(j-1)*4.7,value,10 if j else 10.5,BOLD if not j else REG,col,'mid')
        d['symbols'].add(k)
    entry=d['ops']['D1']
    txt(X(entry['u']+entry['w']/2),200,'Lawn entrance',11.5,BOLD,TEAL,'mid')
    dim(X(0),262,rooms[MR]['w']/scale,rooms[MR]['w'])
    elevation_and_sections(d)

    x=319
    box(x,42,87,13,INK)
    txt(x+4,51,'Plan key   /   1:40',15,BOLD,WHITE)
    for j,(col,text) in enumerate([(RUST,SOLID),(BLUE,FIXED),(MUTED,'Mesh over timber base')]):
        y=64+j*8
        line(x+1,y-1.5,x+12,y-1.5,1 if j!=2 else .7,col,[2,1] if j==2 else None)
        txt(x+16,y,text,12,BOLD,col)
    swing(x+3,83,7,1,1)
    txt(x+16,89,'Trial swing',12,BOLD,RUST)
    y=para(x,99,87,'Read width × height, then the offset from the named corner to the near edge. Front faces the lawn.',12,5.4)
    y=para(x,y+2,87,'Measure D1–D3 from lobby corners and other openings from their animal room. The right depth chain is for the centre bay.',12,5.4)
    y=para(x,y+2,87,'D5 and D6 each include a low, independently lockable hatch. Confirm sizes.',12,5.4)
    assert y<150,y
    txt(x,152,f"Meerkat run to D1   /   {entry_gap(d)} clear",12,BOLD,TEAL)
    txt(x,159,'Close D1 before opening inner doors.',12,BOLD,TEAL)
    line(x,166,406,166)
    txt(x,175,'Trial levels above floor',15,BOLD)
    txt(x,183,f"House {HEIGHTS['overall']}   /   Ceiling {HEIGHTS['ceiling']}",12,BOLD)
    txt(x,190,f"Mesh roof {HEIGHTS['mesh']}   /   Timber base {HEIGHTS['base']}",12,BOLD)
    txt(x,197,f"Door head {DOOR[1]}   /   Panel head {HEAD}",12,BOLD)
    y=204
    sills=sorted({HEAD-o['h'] for o in d['ops'].values() if not o['swing']})
    for sill in sills:
        refs=', '.join(k for k,o in d['ops'].items() if not o['swing'] and HEAD-o['h']==sill)
        txt(x,y,f'{refs}   /   sill {sill}',12,BOLD,BLUE)
        y+=7
    line(x,219,406,219)
    para(x,227,87,'Allow for drainage and a digging barrier below the usable soil. Mesh is schematic.',12,5.4)
    scale_bar(x,250,scale)
    txt(x,266,'Floor plan only   /   Print A3 at 100%',11,BOLD)


def elevation_and_sections(d):
    # Small projections in the unbuilt part of the L. Both use half the plan scale.
    s=80
    x,y=178,198
    roof,ceiling,mesh,base=[HEIGHTS[k] for k in ('overall','ceiling','mesh','base')]
    txt(x,163,'Garden elevation',14,BOLD,TEAL)
    txt(309,163,'1:80',12,BOLD,MUTED,'end')
    def house(a,b,w):
        box(a,b-roof/s,w,roof/s,'#EBD1AC',INK,.45)
        for j in range(1,int(w/2)):
            line(a+2*j,b-ceiling/s,a+2*j,b,.14,'#AB865D')
        box(a,b-roof/s,w,(roof-ceiling)/s,INK)
    def run(a,b,w):
        for j in range(1,int(w/2)):
            line(a+2*j,b-mesh/s,a+2*j,b-base/s,.16,MUTED)
        for j in range(1,int((mesh-base)/(2*s))):
            line(a,b-base/s-j*2,a+w,b-base/s-j*2,.15,MUTED)
        box(a,b-base/s,w,base/s,'#D9AB77',INK,.4)
        box(a,b-mesh/s,w,mesh/s,None,INK,.65)
        line(a,b-mesh/s,a+w,b-mesh/s,.9,INK)
    house(x,y,(d['rooms'][S]['x']+d['rooms'][S]['w'])/s)
    for k,o in d['ops'].items():
        if not o['axis'] or o['c']!=d['rooms'][M]['h']:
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
    txt(309,204,'W1 and D5 behind mesh',10,REG,MUTED,'end')

    # Lengthwise cut through the projecting run and cross cut through the side run.
    b=251
    for a,k,section in [(144,MR,'Meerkat run'),(222,SR,'Skunk run')]:
        r=d['rooms'][k]
        length=r['h'] if k==MR else r['w']
        w=length/s
        soil=DIG[k]
        txt(a-6,216,section+'   /   1:80',11.5,BOLD,TEAL)
        box(a,b-mesh/s,w,mesh/s,PALE)
        run(a,b,w)
        house(a+w,b,10)
        box(a+w+.4,b-ceiling/s,9.2,ceiling/s-.4,WHITE)
        txt(a+w+6,b-14,'Room',10,BOLD,MUTED,'mid',90)
        box(a,b,w,soil/s,WARM,MUTED)
        line(a,b+soil/s,a+w,b+soil/s,.7,RUST)
        line(a-2,b,a+w+11,b,.55,INK)
        dim(a-7,b-mesh/s,mesh/s,mesh,True)
        dim(a,269,w,length)
        txt(a+2 if k==MR else a-4,b+7 if k==MR else b+10,
            f'{soil} min. soil',10.5,BOLD,RUST)
    # Cut through the lobby and Ronnie at W5, looking along the building.
    a=260
    r=d['rooms'][L]
    split=a+r['h']/s
    rear=split+d['rooms'][I]['h']/s
    txt(a,216,'Section at W5   /   1:80',11.5,BOLD,TEAL)
    box(a,b-roof/s,rear-a,roof/s,None,INK,.6)
    box(a,b-roof/s,rear-a,(roof-ceiling)/s,INK)
    line(a,b,rear,b,.9,INK)
    lo=HEAD-d['ops']['W5']['h']
    line(split,b,split,b-lo/s,1.1,INK)
    line(split,b-lo/s,split,b-HEAD/s,1.2,BLUE)
    line(split,b-HEAD/s,split,b-ceiling/s,1.1,INK)
    txt((a+split)/2,b-12,'Lobby',10,BOLD,INK,'mid')
    txt((split+rear)/2,b-12,'Ronnie',10,BOLD,INK,'mid')
    txt(split+3,b-20,'W5',10,BOLD,BLUE)
    dim(rear+6,b-ceiling/s,ceiling/s,ceiling,True)
    dim(a,260,split-a,r['h'])
    dim(split,260,rear-split,d['rooms'][I]['h'])
    txt(a,269,'Lawn to rear wall',10.5,REG,MUTED)


def views(n,d):
    captions=[
        ('From the lawn','The meerkat run projects towards the garden.'),
        ('Inside the lobby','Meerkats to the left, skunk to the right.'),
        ('Reptile rooms','Tegu on the left, Ronnie on the right.') if d['both'] else
        ('Ronnie’s room','Climbing and basking features are indicative.'),
        ('Roof off','Each mammal room opens into its own run.')]
    for j,(title,caption) in enumerate(captions):
        x,y=23+190*(j%2),24+126*(j//2)
        photo(d['photos'][j],x,y,184)
        txt(x,y+122,title,15,BOLD,TEAL)
        txt(x+184,y+122,caption,13,REG,INK,'end')


PAGES=[(None,'Cover',cover)]
for option in OPTIONS:
    PAGES.extend([
        (option,'Floor plan, garden elevation and sections',plan),
        (option,'Illustrative views',views),
    ])


def prepare(d):
    check(d)
    d['plan'].clear()
    d['symbols'].clear()
    d['front'].clear()


def new_canvas(stream):
    global pdf
    pdf=Canvas(stream,pagesize=(420*mm,297*mm),pageCompression=1)
    pdf.setTitle(TITLE)
    pdf.setAuthor('Pets on the Green')


def build():
    import pymupdf
    images.clear()
    rl_config.useA85=False
    for d in OPTIONS:
        prepare(d)
    output=BytesIO()
    new_canvas(output)
    for n,(d,name,draw) in enumerate(PAGES,1):
        print(f"{n:02}   {d['code'] if d else 'All'}   {name}")
        frame(n,d,name,draw)
        draw(n,d)
        pdf.showPage()
    for d in OPTIONS:
        if page_of(d,plan):
            check_labels(d)
    pdf.save()
    data=output.getvalue()
    assert len(data)<10_000_000
    with pymupdf.open(stream=data,filetype='pdf') as doc:
        assert len(doc)==len(PAGES)
        for i,(d,_,draw) in enumerate(PAGES):
            page=doc[i]
            assert f'SHEET {i+1:02} / {len(PAGES):02}' in ' '.join(page.get_text().split())
            if draw is plan:
                check_printed_plan(page,d)
            if draw is cover:
                targets={page_of(o,plan)-1 for o in OPTIONS if page_of(o,plan)}
                assert {link['page'] for link in page.get_links()}==targets
    OUT.write_bytes(data)
    print(f'{OUT}   {len(PAGES)} pages   {len(data):,} bytes')


def export_plan(code):
    """Use one vector drawing for both the A3 sheet and its standalone SVG."""
    import re
    import pymupdf
    d=next(o for o in OPTIONS if o['code']==code)
    prepare(d)
    stream=BytesIO()
    new_canvas(stream)
    pdf.scale(mm,mm)
    box(0,0,420,297,WHITE)
    box(0,0,420,4,TEAL if d['both'] else RUST)
    txt(14,16,'PETS ON THE GREEN    /    GARDEN ANIMAL HOUSE',12,BOLD,TEAL)
    txt(14,32,f"PotG-{code}    /    {d['title']}",28,BOLD)
    txt(406,16,DATE+'    /    '+REVISION[code],12,BOLD,MUTED,'end')
    txt(406,32,'Option '+str(d['number'])+'   /   '+extent(d)+' clear',15,BOLD,RUST,'end')
    line(14,275,406,275,.55,INK)
    txt(14,285,'Concept, not for construction',13,BOLD,RUST)
    txt(406,285,'Clear internal dimensions in mm   /   Verify on site',12,BOLD,MUTED,'end')
    plan(None,d)
    check_labels(d)
    pdf.showPage()
    pdf.save()
    path=Path(f'PotG-{code}.svg')
    with pymupdf.open(stream=stream.getvalue(),filetype='pdf') as doc:
        check_printed_plan(doc[0],d)
        svg=doc[0].get_svg_image(text_as_path=False)
    svg=re.sub('width="[^"]*" height="[^"]*"','width="420mm" height="297mm"',svg,count=1)
    svg=svg.replace('>',f"><title>PotG-{code} / {d['title']} / {extent(d)} mm clear</title>",1)
    # The SVG importer loses positioning on nested tspans. Each PDF line is
    # a single run of Helvetica, so keep its first origin on the text itself.
    svg=re.sub(r'><tspan y="0" x="([^ "]+)[^"]*">',r' x="\1" y="0">',svg)
    svg=svg.replace('</tspan>', '').replace('Nimbus Sans','Helvetica')
    path.write_text(svg,encoding='utf-8')
    with pymupdf.open(path) as doc:
        doc[0].get_pixmap(matrix=pymupdf.Matrix(1.5,1.5)).save(path.with_suffix('.png'))
    print('Wrote',path,'and PNG')


if __name__=='__main__':
    build()
