"""Cross-check this fixture against the two KiCad Gerber releases and print meshes.

Expects KiCad 10 X2, 4.6 mm coordinates and region-only watch masks.
Run with build123d, shapely and trimesh installed.
"""
import math
import re
from zipfile import ZipFile

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union
import trimesh

from build import OUT, TOP, REAR, POSTS, HOLD, BOSSES, PIEZO


def gerber(package, suffix):
    name, = [name for name in package.namelist() if name.endswith(suffix)]
    data = package.read(name).decode()
    if suffix.endswith('.drl'):
        assert 'METRIC' in data
    else:
        assert '%FSLAX46Y46*%' in data and '%MOMM*%' in data
    return data


def flash(layer, ref, pin, net):
    pad = f'%TO.P,{ref},{pin}*%\n%TO.N,{net}*%\n'
    assert pad in layer, pad
    xy = re.match(r'X(\d+)Y(\d+)D03', layer.split(pad)[1])
    return tuple(int(k)/1e6 for k in xy.groups())


def drill(data):
    tools = {}
    for line in data.splitlines():
        if line.startswith("T") and "C" in line:
            key, width = line.split('C')
            tools[key] = float(width)
        elif line.startswith("T"):
            diameter = tools[line]
        elif line.startswith("X"):
            yield diameter, tuple(map(float,line[1:].split("Y")))


def mask(layer):
    assert not any(token in layer for token in ('D03*','G02*','G03*','%LPC*%'))
    regions = re.findall(r'G36\*(.*?)G37\*',layer,re.S)
    return unary_union([Polygon([(int(x)/1e6,int(y)/1e6)
                                 for x,y in re.findall(r'X(-?\d+)Y(-?\d+)',r)])
                        for r in regions])


def relative(xy, origin):
    return tuple(round(p-o,6) for p,o in zip(xy,origin))


def main():
    # Coordinates on the two drawings corresponding to the holder origin.
    a,b = (13,13),(40,34)
    with ZipFile(OUT.parents[1]/'output.zip') as watch, ZipFile(OUT.parent/'production/pluto-jig.zip') as jig:
        assert watch.testzip() is None and jig.testzip() is None
        top = gerber(watch,'.gtl')
        bottom = gerber(watch,'.gbl')
        cover = gerber(jig,'.gtl')
        front = mask(gerber(watch,'.gts'))
        rear = mask(gerber(watch,'.gbs'))
        pth = list(drill(gerber(watch,'-PTH.drl')))
        vias = [(d,Point(xy)) for d,xy in pth if d < .5]
        assert len(vias) == 51
        for face,side in [('front',front),('rear',rear)]:
            clearance = min(side.distance(point)-diam/2 for diam,point in vias)
            assert clearance >= .35, f'{face} mask too close for ink plugging'
            print(f'Watch via drill to {face} mask opening, minimum {clearance:.3f} mm')
        holes = drill(gerber(watch,'-NPTH.drl'))
        assert {relative(p,a) for d,p in holes} == set(BOSSES)
        holes = drill(gerber(jig,'-NPTH.drl'))
        assert {(d,relative(p,b)) for d,p in holes} == (
            {(5.1,p) for p in POSTS} | {(3.2,p) for p in HOLD})
        holes = drill(gerber(jig,'-PTH.drl'))
        assert {relative(p,b) for d,p in holes if d == .8} == set(TOP)
        for i,(ref,net,signal) in enumerate([('P3','/SBWTCK','/SBWTCK'),
                ('P4','/SBWTDIO','/SBWTDIO'),('P13','GND','/GND'),('P14','VCC','/V_TARGET')]):
            target = flash(top,ref,1,net)
            probe = flash(cover,f'TP{i+1}',1,signal)
            assert relative(target,a) == relative(probe,b) == TOP[i]
            assert front.covers(Point(target).buffer(.56))
        for ref,nets in {'J1':{1:'/SBWTDIO',2:'/FET_3V',7:'/SBWTCK',9:'/GND'},
                         'J2':{1:'/SBWTDIO',2:'/SBWTCK',3:'/GND',4:'/AUX_3V'},
                         'JP1':{1:'/AUX_3V',2:'/V_TARGET',3:'/FET_3V'}}.items():
            for pin,net in nets.items():
                flash(cover,ref,pin,net)
        for i,key in enumerate(('LIGHT','MODE','ALARM')):
            landing = Point(REAR[i][0]+a[0],REAR[i][1]+a[1])
            pad = flash(bottom,f'P{5+i}',1,'/B_'+key)
            hole, = [xy for d,xy in pth if d==1.45 and math.dist(pad,xy)<.001]
            assert .84 < landing.distance(Point(hole)) < .88
            assert rear.covers(landing)
            assert (rear - Point(pad).buffer(1.02)).distance(landing) > .85
            flash(cover,'J3',i+1,'/'+key+'_OUT')
            flash(cover,f'SW{i+1}',1,'/V_TARGET')
            flash(cover,f'SW{i+1}',2,'/KEY_'+key)
        # P12 has both a castellated hole and a larger same-number spring pad.
        # Allow a 0.9 mm flat tip plus 0.15 mm alignment margin on the latter.
        spring_pad = re.search(r'%TO.P,P12,1\*%\n%TO.N,/BUZ\*%\n'
                               r'X\d+Y\d+D03\*\nD\d+\*\nX(\d+)Y(\d+)D03', bottom)
        anchor = Point(*(int(k)/1e6 for k in spring_pad.groups()))
        landing = Point(PIEZO[0]+a[0], PIEZO[1]+a[1])
        land, = [region for region in rear.geoms if region.covers(anchor)]
        assert land.covers(landing.buffer(.60))
        assert all(landing.distance(Point(p)) > d/2+.60 for d,p in pth)
        flash(cover,'J3',4,'/BUZ')
        for ref, first, second in [('D1','/V_TARGET','/BUZ'), ('R4','/V_TARGET','/BUZ'),
                                   ('C3','/BUZ','/PIEZO_AC'), ('R5','/V_TARGET','/PIEZO_AC'),
                                   ('BZ1','/V_TARGET','/PIEZO_AC')]:
            pin1 = flash(cover,ref,1,first)
            pin2 = flash(cover,ref,2,second)
            if ref == 'D1':
                assert pin1[0] > pin2[0]  # Stripe toward the buzzer
            if ref == 'BZ1':
                assert math.isclose(math.dist(pin1,pin2), 5.0)
        print('Four top and four rear contacts, sounder, headers and mounting holes match.')
    for part in ('deck','jaw','spacer','foot','gauge','sleeve'):
        mesh = trimesh.load(OUT/f'{part}.stl')
        assert mesh.is_volume and mesh.body_count == 1, part
    print('Six single-body watertight print meshes.')
    plate = trimesh.load_scene(OUT/'print-set.3mf')
    objects = plate.dump()
    assert len(objects) == 15
    for i, body in enumerate(objects):
        assert body.is_volume and abs(body.bounds[0, 2]) < .001
        # Parts on this plate have disjoint XY bounding boxes.
        for other in objects[:i]:
            assert any((body.bounds[0, :2] > other.bounds[1, :2]) |
                       (other.bounds[0, :2] > body.bounds[1, :2]))
    print('All 15 parts in the 3MF sit separately on the print bed.')


if __name__ == '__main__':
    main()
