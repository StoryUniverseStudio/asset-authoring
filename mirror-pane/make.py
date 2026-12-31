"""Builds the Mirror pane node group: a flat sheet of mirror glass, with a plain or bevelled edge."""
import shapes
from shapes import Nodes, group

NAME = 'Mirror pane'
MATERIALS = {'Mirror': ((.8, .82, .82), 1, .05), 'Edge': ((.15, .35, .28), 0, .2), 'Back': ((.2, .2, .2), 0, .6)}   # socket: (base colour, metallic, roughness), plain placeholders only


def new(name, g, col, Detail, **k): return shapes.new(name, g, col, **k)   # so simple that it has no detail levels


def build():
    g, I, S = group(NAME); d = 'DISTANCE'
    S(None, 'Width', 'Float', .305, .02, 5., d); S(None, 'Height', 'Float', 1.22, .02, 5., d); S(None, 'Thickness', 'Float', .003, .0015, .02, d)
    S(None, 'Bevel', 'Float', 0., 0., .06, d, 'How wide the slope round the front is. 0 only takes off the sharp corner')
    for m in MATERIALS: S(None, m, 'Material')
    q = Nodes(g); gi = q.gi; add, mul, sub, gt = q.add, q.mul, q.sub, q.gt; T = gi['Thickness']; hw, hh = mul(gi['Width'], .5), mul(gi['Height'], .5)
    b = q.mx(q.mn(gi['Bevel'], mul(q.mn(hw, hh), .45)), .0006); deep = q.mn(add(mul(b, .055), .00035), mul(T, .5))   # a bevel is shallow, a few degrees
    c = q.N('GeometryNodeMeshCube'); [setattr(c.inputs[n], 'default_value', v) for n, v in (('Vertices X', 4), ('Vertices Y', 4), ('Vertices Z', 2))]; X, Y, Z = q.sep(q.here())
    # sixteen points on the front become the flat middle and the four corners. The spare ones land on each other and are merged
    top = gt(Z, 0.); ring = q.mx(gt(q.ab(X), .4), gt(q.ab(Y), .4)); inner = mul(top, sub(1., ring)); side = lambda v: sub(mul(gt(v, 0.), 2.), 1.); pull = mul(inner, b)
    geo = q.move(c.outputs[0], q.xyz(mul(side(X), sub(hw, pull)), mul(side(Y), sub(hh, pull)), mul(top, sub(T, mul(ring, deep)))))
    m = q.N('GeometryNodeMergeByDistance'); q.L(geo, m.inputs['Geometry']); m.inputs['Distance'].default_value = .00005; geo = m.outputs[0]
    X, Y, Z = q.sep(q.here()); nz = q.sep(q.normal())[2]; flat = q.on_face(q.ab(nz)); side_ = q.lt(flat, .3)
    geo = q.store(geo, 'UVMap', q.xyz(add(X, mul(side_, Z)), add(Y, mul(side_, Z)), 0.), 'FLOAT2', 'CORNER'); geo = q.store(geo, 'half size', q.xyz(hw, hh, 0.), 'FLOAT_VECTOR')
    geo = q.paint(geo, 'Mirror'); geo = q.paint(geo, 'Edge', side_); geo = q.paint(geo, 'Back', q.on_face(q.lt(nz, -.5)))
    q.L(geo, q.N('NodeGroupOutput').inputs[0]); return g
