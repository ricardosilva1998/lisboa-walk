# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Test pictures of the bridge from the solved cameras of real photos, or from any place. Light of tools/render.py; own script because that one stands on Rossio and sees 1 km.
python3 tools/slot.py blender -b --factory-startup -P parts/bridge/render.py -- --out /path/x.png (--photo 148 | --pos=x,y,z --look=x,y,z --mm 35) [--w 960] [--samples 48] [--blend part.blend]"""
import argparse, fcntl, json, math, pathlib, sys
import bpy
from mathutils import Matrix, Vector
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parents[1]
# photo: size, then position, heading, pitch, roll, focal length / width, picture shift x and y (joint fit, NOTES.md)
CAMS = {
    148: ((1920, 2891), (-104.1094, 768.8183, 5.2084, 2.9445, 0.0357, -0.0061, 1.7052, 0.1269, 0.475)),
    127: ((1920, 1280), (436.8207, -765.917, 1.9502, -0.4081, 0.068, 0.0007, 3.9198, -0.0002, -0.0)),
    128: ((1920, 1280), (199.7294, 810.1848, 0.2002, -0.6378, 0.1451, -0.0192, 1.5653, -0.003, 0.0076)),
    129: ((1920, 966), (-470.3064, 826.5389, 2.3717, 0.7821, 0.1125, 0.0366, 0.808, -0.0009, 0.0318)),
    131: ((1920, 1440), (165.5748, 1738.6055, 32.013, -2.5714, -0.0073, -0.014, 0.738, 0.0888, -0.0029)),
}
if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--out', required=True); a.add_argument('--photo', type=int); a.add_argument('--pos'); a.add_argument('--look'); a.add_argument('--mm', type=float, default=35)
    a.add_argument('--w', type=int, default=960); a.add_argument('--ratio', type=float, default=1.5); a.add_argument('--samples', type=int, default=48); a.add_argument('--blend', default='part.blend'); a.add_argument('--ev', type=float, default=0)
    o = a.parse_args(sys.argv[sys.argv.index('--') + 1:])
    lock = open(ROOT/'.render.lock', 'w'); fcntl.flock(lock, fcntl.LOCK_EX)
    bpy.ops.wm.open_mainfile(filepath=str(HERE/o.blend)); s = bpy.context.scene
    bpy.ops.mesh.primitive_plane_add(size=60000); m = bpy.data.materials.new('water'); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.05, .09, .11, 1); p.inputs['Roughness'].default_value = .35; bpy.context.object.data.materials.append(m)
    n = bpy.data.materials['bridge_road'].node_tree; g, k = n.nodes.new('ShaderNodeNewGeometry'), n.nodes.new('ShaderNodeMath'); k.operation = 'SUBTRACT'; k.inputs[0].default_value = 1
    n.links.new(g.outputs['Backfacing'], k.inputs[1]); n.links.new(k.outputs[0], n.nodes['Principled BSDF'].inputs['Alpha'])   # one-sided as in three.js: from below the sky shows through the grating
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; sky = nt.nodes.new('ShaderNodeTexSky'); sky.sky_type = 'MULTIPLE_SCATTERING'; sky.sun_disc = False
    t = math.radians(8.2617); d = Matrix.Rotation(t, 3, 'Z') @ Vector(json.loads((ROOT/'layout.json').read_text())['sun']['to_sun_xyz']).normalized()   # project axes to the bridge's own
    sky.sun_elevation = math.asin(d.z); sky.sun_rotation = math.atan2(d.x, d.y); bg.inputs[1].default_value = .06; nt.links.new(sky.outputs[0], bg.inputs[0])
    sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); s.collection.objects.link(sun); sun.data.energy = 4.2; sun.data.angle = math.radians(.53); sun.data.color = (1, .96, .90); sun.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(cam); s.camera = cam; cam.data.clip_end = 40000; cam.data.sensor_fit = 'HORIZONTAL'; ratio = o.ratio
    if o.photo:
        (pw, ph), (x, y, z, yaw, pit, roll, f, cx, cy) = CAMS[o.photo]; ratio = pw/ph
        fw = Vector((math.sin(yaw)*math.cos(pit), math.cos(yaw)*math.cos(pit), math.sin(pit))); rt = Vector((math.cos(yaw), -math.sin(yaw), 0)); up = rt.cross(fw)
        r2 = rt*math.cos(roll) + up*math.sin(roll); u2 = -rt*math.sin(roll) + up*math.cos(roll)
        cam.matrix_world = Matrix.Translation((x, y, z)) @ Matrix((r2, u2, -fw)).transposed().to_4x4(); cam.data.lens = 36*f; cam.data.shift_x, cam.data.shift_y = -cx, cy
    else:
        P, L = (Vector([float(v) for v in q.split(',')]) for q in (o.pos, o.look)); cam.location = P; cam.rotation_euler = (L - P).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = o.mm
    pr = bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type = 'METAL'; pr.get_devices()
    for dev in pr.devices: dev.use = dev.type == 'METAL'
    r = s.render; r.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = o.samples; s.cycles.time_limit = 45; s.cycles.use_denoising = True; r.resolution_x, r.resolution_y = o.w, round(o.w/ratio)
    v = s.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = -.05 + o.ev; v.use_white_balance = True; v.white_balance_temperature = 7250; v.white_balance_tint = 20
    r.image_settings.file_format = 'PNG'; r.filepath = str(pathlib.Path(o.out).resolve()); bpy.ops.render.render(write_still=True); print('RENDERED', o.out)
