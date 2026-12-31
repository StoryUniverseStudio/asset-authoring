"""Builds the Ink cartridge node group: a small printer cartridge with its label, contacts and print head."""
from shapes import boxer, common, end, group, join, new, ready, rubbed

NAME = 'Ink cartridge'
MATERIALS = {'Body': ((.02, .02, .02), 0, .5), 'Label': ((.8, .8, .78), 0, .5), 'Marker': ((.05, .05, .05), 0, .5), 'Film': ((.45, .22, .05), 0, .4), 'Contacts': ((.75, .55, .25), 1, .3), 'Head': ((.6, .6, .6), 1, .3)}   # socket: (base colour, metallic, roughness), plain placeholders only


def build():
    g, I, S = group(NAME); d = 'DISTANCE'; S(None, 'Width', 'Float', .034, .010, .06, d); S(None, 'Depth', 'Float', .046, .02, .09, d, 'Front to back'); S(None, 'Height', 'Float', .042, .02, .09, d)
    menu = common(I, S, MATERIALS); q, gi, add, mul, sub, div, sw, fine, mid = ready(g, menu); box = boxer(q); hw, hd, H = mul(gi['Width'], .5), mul(gi['Depth'], .5), gi['Height']; neg = lambda v: mul(v, -1.)
    body = box((neg(hw), hw), (neg(hd), hd), (.0085, sub(H, .0030)), .0016, 'Body'); lid = box((neg(add(hw, -.0004)), sub(hw, .0004)), (add(neg(hd), .0004), sub(hd, .0004)), (sub(H, .0036), H), .0012, 'Body'); nose = box((mul(hw, -.62), mul(hw, .62)), (sub(hd, .0190), sub(hd, .0015)), (.0006, .0100), .0012, 'Body'); head = box((mul(hw, -.40), mul(hw, .40)), (sub(hd, .0165), sub(hd, .0045)), (0., .0012), .0002, 'Head'); grip = [box((mul(hw, -.55), mul(hw, .55)), (add(neg(hd), -.0006), add(neg(hd), .001)), (sub(H, .0085 + .0022 * k), sub(H, .0073 + .0022 * k)), .0005, 'Body') for k in range(3)]
    label = box((neg(sub(hw, .0025)), sub(hw, .0025)), (add(neg(hd), .0035), sub(hd, .0100)), (sub(H, .0004), add(H, .00012)), .0001, 'Label'); dot = box((neg(sub(hw, .0040)), sub(hw, .0040)), (add(neg(hd), .0050), add(neg(hd), .0110)), (H, add(H, .00020)), .00005, 'Marker')
    pads = [box((add(mul(hw, -.52), mul(hw, .26, float(i)), -.0010), add(mul(hw, -.52), mul(hw, .26, float(i)), .0010)), (sub(hd, .001), add(hd, .00015)), (z, z + .0022), .0001, 'Contacts') for i in range(5) for z in (.0110, .0142, .0174, .0206)]; film = box((mul(hw, -.70), mul(hw, .70)), (sub(hd, .001), add(hd, .00007)), (.0092, .0240), .00005, 'Film'); end(q, rubbed(q, join(q, body, lid, nose, head, *grip, label, dot, film, *pads), gi['Edge wear'])); return g
