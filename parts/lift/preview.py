# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test pictures of the lift, from the solved cameras of real photos (cameras.json) or from any place. Light of tools/render.py.
python3 tools/slot.py blender -b --factory-startup -P parts/lift/preview.py -- --out /path/x.png (--photo 112 | --pos=x,y,z --look=x,y,z --mm 35) [--blend far.blend] [--w 960] [--h 0] [--samples 48] [--sun=x,y,z]
--sun: other direction to the sun, only to compare with a photo taken at another hour.
Several pictures in one job (one wait in the queue): a + between the sets (never /: slot.py takes it for a path outside the project), each with its own --out. --build or --build-far as the first word builds that version before."""
import argparse, json, math, pathlib, subprocess, sys
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
PLACE = Matrix.Translation((-58.4, -177.5, 0)) @ Matrix.Rotation(math.radians(-1.7), 4, 'Z')             # as in build.py
a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--photo'); a.add_argument('--pos'); a.add_argument('--look'); a.add_argument('--mm', type=float, default=35); a.add_argument('--sun')
a.add_argument('--w', type=int, default=960); a.add_argument('--h', type=int, default=0); a.add_argument('--samples', type=int, default=48); a.add_argument('--blend', default='part.blend'); a.add_argument('--ev', type=float, default=0)
def weather():
    """Old paint as near.js lays it over the pictures in the walk: patches, runs below the ledges, darker foot."""
    for m in bpy.data.materials:
        if not m.name.startswith(('lift_iron', 'lift_cast', 'lift_post', 'lift_plate', 'lift_flange', 'lift_deck', 'lift_orn', 'lift_lace')): continue
        t = m.node_tree; N, K = t.nodes.new, t.links.new; p = t.nodes['Principled BSDF']; g = N('ShaderNodeNewGeometry').outputs['Position']; s = N('ShaderNodeSeparateXYZ'); K(g, s.inputs[0])
        def calc(op, *a):
            n = N('ShaderNodeMath'); n.operation = op
            for i, v in enumerate(a): K(v, n.inputs[i]) if hasattr(v, 'node') else setattr(n.inputs[i], 'default_value', v)
            return n.outputs[0]
        def ramp(v, a, b, c, d): n = N('ShaderNodeMapRange'); n.interpolation_type = 'SMOOTHSTEP'; K(v, n.inputs[0]); [setattr(n.inputs[i + 1], 'default_value', q) for i, q in enumerate((a, b, c, d))]; return n.outputs[0]
        def noise(v, k): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = k; n.inputs['Detail'].default_value = 2; K(v, n.inputs['Vector']); return n.outputs[0]
        def mix(a, col, f): n = N('ShaderNodeMix'); n.data_type = 'RGBA'; n.blend_type = 'MIX'; c = [q for q in n.inputs if q.type == 'RGBA']; K(f, n.inputs[0]); K(a, c[0]) if hasattr(a, 'node') else setattr(c[0], 'default_value', a); c[1].default_value = (*col, 1); return next(q for q in n.outputs if q.type == 'RGBA')
        b = p.inputs['Base Color']; base = b.links[0].from_socket if b.links else tuple(b.default_value); big = noise(g, .7)
        flat = N('ShaderNodeCombineXYZ'); K(calc('MULTIPLY', s.outputs[0], 9.), flat.inputs[0]); K(calc('MULTIPLY', s.outputs[1], 9.), flat.inputs[1]); run = ramp(noise(flat.outputs[0], 1.4), .52, .72, 0, 1); under = 99.
        for h in (3.79, 8.42, 13.11, 17.71, 22.27, 26.82): d = calc('SUBTRACT', h, s.outputs[2]); under = calc('MINIMUM', under, calc('ADD', d, calc('MULTIPLY', calc('LESS_THAN', d, 0.), 99.)))
        c = mix(base, (.13, .105, .080), ramp(calc('ADD', calc('MULTIPLY', big, .6), calc('MULTIPLY', noise(g, 2.8), .4)), .50, .70, 0, .24)); c = mix(c, (.075, .066, .055), ramp(calc('ADD', s.outputs[2], calc('MULTIPLY', big, 2.4)), 2.0, 8.2, .62, 0)); c = mix(c, (.115, .060, .030), calc('MULTIPLY', calc('MULTIPLY', run, .5), ramp(under, .15, 1.2, 1, 0))); K(c, b)
def shot(o):
    bpy.ops.wm.open_mainfile(filepath=str(HERE/o.blend)); s = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=600, location=(-58, -177, -1.0)); m = bpy.data.materials.new('ground'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.33, .31, .28, 1); p.inputs['Roughness'].default_value = .9; bpy.context.object.data.materials.append(m)
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
    d = Vector([float(v) for v in o.sun.split(',')] if o.sun else json.loads((ROOT/'layout.json').read_text())['sun']['to_sun_xyz']).normalized()
    sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06; nt.links.new(sky.outputs[0], bg.inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 5000; cam.data.sensor_fit = 'HORIZONTAL'; r = s.render; H = o.h or round(o.w/1.5)
    weather()
    if o.photo:
        c = json.loads((HERE/'cameras.json').read_text())['cameras'][o.photo]; x, y, z, yaw, pit, roll, f, cx, cy, asp = c['cam']; pw, ph = c['size']; H = round(o.w*ph/pw)
        fw = Vector((math.sin(yaw)*math.cos(pit), math.cos(yaw)*math.cos(pit), math.sin(pit))); rt = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = rt.cross(fw); r2 = rt*math.cos(roll) + up*math.sin(roll); u2 = -rt*math.sin(roll) + up*math.cos(roll)
        cam.matrix_world = PLACE @ Matrix.Translation((x, y, z)) @ Matrix((r2, u2, -fw)).transposed().to_4x4(); cam.data.lens = 36*f; cam.data.shift_x, cam.data.shift_y = -cx, -cy/asp; r.pixel_aspect_x = 1
        if abs(asp - 1) > .003: r.pixel_aspect_x, r.pixel_aspect_y = (asp, 1) if asp > 1 else (1, 1/asp)          # squeezed photo
    else:
        P, T = (Vector([float(v) for v in q.split(',')]) for q in (o.pos, o.look)); cam.location = P; cam.rotation_euler = (T - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = o.mm
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for dev in pr.devices: dev.use = dev.type == 'METAL'
    r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.time_limit = 45; s.cycles.use_denoising = True; r.resolution_x, r.resolution_y = o.w, H; s.cycles.transparent_max_bounces = 24
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05 + o.ev; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
    r.image_settings.file_format = 'PNG'; r.filepath = str(pathlib.Path(o.out).resolve()); bpy.ops.render.render(write_still=True); print('RENDERED', o.out)

args = sys.argv[sys.argv.index('--') + 1:]
while args[0] in ('--build', '--build-far'): subprocess.run([bpy.app.binary_path, '-b', '--factory-startup', '--python-exit-code', '1', '-P', str(HERE/'build.py'), '--', *(['--far'] if args.pop(0) == '--build-far' else [])], check=True)
sets = [[]]
for q in args: sets.append([]) if q == '+' else sets[-1].append(q)
for o in [a.parse_args(q) for q in sets]: shot(o)
