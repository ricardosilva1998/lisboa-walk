# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""python3 parts/ground/strew.py     The models strew.js fills with strips: pale square basalt worn asphalt kerb paint rail (.glb), each one small triangle with one material. No Blender."""
import json, pathlib, struct, sys
HERE = pathlib.Path(__file__).resolve().parent; P = HERE.parent
KINDS = dict(      # name of the material (lay() goes by it; paint and rail stay out), pictures, tint, rough, metal
    pale=('ground_floor_calcada_pale', P/'ground/tex/pale_c.webp', P/'ground/tex/pale_n.webp', (1, 1, 1), .85, 0),
    square=('ground_floor_calcada_square', P/'ground/tex/square_c.webp', P/'ground/tex/square_n.webp', (1, 1, 1), .85, 0),
    basalt=('ground_floor_sett_basalt', P/'ground/tex/basalt_b.webp', P/'ground/tex/basalt_n.webp', (1, 1, 1), .8, 0),
    worn=('ground_floor_sett_worn', P/'ground/tex/worn_c.webp', P/'ground/tex/worn_n.webp', (1, 1, 1), .85, 0),
    asphalt=('ground_floor_asphalt', P/'chiado/tex/asphalt_color.webp', P/'chiado/tex/asphalt_normal.webp', (1, 1, 1), .92, 0),
    kerb=('ground_floor_kerb', P/'calcada_square/tex/kerb_color.webp', P/'calcada_square/tex/kerb_normal.webp', (1, 1, 1), .8, 0),
    paint=('ground_paint', None, None, (.62, .61, .57), .75, 0),
    rail=('ground_rail', None, None, (.16, .13, .11), .45, .6))
def write(kind):
    name, colour, bumps, tint, rough, metal = KINDS[kind]; b = bytearray(); views = []
    def view(raw, **k): b.extend(b'\0'*(-len(b) % 4)); views.append(dict(buffer=0, byteOffset=len(b), byteLength=len(raw), **k)); b.extend(raw); return len(views) - 1
    pos, nor, uv, col = struct.pack('<9f', 0, 0, 0, 0, 0, 1, 1, 0, 0), struct.pack('<9f', *[0, 1, 0]*3), struct.pack('<6f', 0, 0, 0, 1, 1, 0), b'\xff'*12
    acc = [dict(bufferView=view(a, target=34962), componentType=c, count=3, type=t, **k) for a, c, t, k in ((pos, 5126, 'VEC3', dict(min=[0, 0, 0], max=[1, 0, 1])), (nor, 5126, 'VEC3', {}), (uv, 5126, 'VEC2', {}), (col, 5121, 'VEC4', dict(normalized=True)))]
    pbr = dict(baseColorFactor=[*tint, 1], roughnessFactor=rough, metallicFactor=metal); m = dict(name=name, pbrMetallicRoughness=pbr); j = dict(asset=dict(version='2.0'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=f'strew_{kind}', mesh=0)], meshes=[dict(name=kind, primitives=[dict(attributes=dict(POSITION=0, NORMAL=1, TEXCOORD_0=2, COLOR_0=3), material=0)])], materials=[m], accessors=acc)
    if colour:
        j |= dict(images=[dict(bufferView=view(f.read_bytes()), mimeType='image/webp') for f in (colour, bumps)], samplers=[dict(wrapS=10497, wrapT=10497, magFilter=9729, minFilter=9987)], textures=[dict(sampler=0, extensions=dict(EXT_texture_webp=dict(source=i))) for i in (0, 1)], extensionsUsed=['EXT_texture_webp'], extensionsRequired=['EXT_texture_webp']); pbr['baseColorTexture'] = dict(index=0); m['normalTexture'] = dict(index=1)
    b.extend(b'\0'*(-len(b) % 4)); j |= dict(bufferViews=views, buffers=[dict(byteLength=len(b))]); h = json.dumps(j, separators=(',', ':')).encode(); h += b' '*(-len(h) % 4); f = HERE/f'{kind}.glb'
    f.write_bytes(struct.pack('<4sIIII', b'glTF', 2, 28 + len(h) + len(b), len(h), 0x4E4F534A) + h + struct.pack('<II', len(b), 0x004E4942) + b); print(f.name, f'{f.stat().st_size/1e6:.2f} MB')
if __name__ == '__main__': [write(k) for k in sys.argv[1:] or KINDS]
