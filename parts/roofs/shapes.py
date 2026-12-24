# Lisboa, a walk in your browser. Copyright 2026 ricardosilva1998, Apache-2.0: https://github.com/ricardosilva1998/lisboa-walk
"""Draws what shapes.mjs wrote: python3 tools/slot.py blender -b --factory-startup -P parts/roofs/shapes.py -- name:camera,camera ...      cameras from cams.json, pictures into cache/shapes/. Colours and light only rough"""
import json, math, pathlib, sys
import bpy, numpy as np
from mathutils import Vector
H = pathlib.Path(__file__).resolve().parent; C = json.loads((H / "cams.json").read_text()); sun_to = Vector(json.loads((H.parents[1] / "layout.json").read_text())["sun"]["to_sun_xyz"])
for job in sys.argv[sys.argv.index("--") + 1:]:
    name, cams = job.split(":"); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; d = np.fromfile(H / f"cache/shapes/{name}.bin", np.float32).reshape(-1, 6); n = len(d)
    me = bpy.data.meshes.new(name); me.vertices.add(n); me.vertices.foreach_set("co", d[:, :3].ravel()); me.loops.add(n); me.loops.foreach_set("vertex_index", np.arange(n, dtype=np.int32)); me.polygons.add(n // 3); me.polygons.foreach_set("loop_start", np.arange(0, n, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.color_attributes.new("c", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[d[:, 3:], np.ones(n)].astype(np.float32).ravel())
    m = bpy.data.materials.new("m"); m.use_nodes = True; t = m.node_tree; a = t.nodes.new("ShaderNodeVertexColor"); a.layer_name = "c"; b = next(q for q in t.nodes if q.type == "BSDF_PRINCIPLED"); b.inputs["Roughness"].default_value = .9; t.links.new(a.outputs[0], b.inputs[0]); me.materials.append(m); S.collection.objects.link(bpy.data.objects.new(name, me))
    w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = next(q for q in w.node_tree.nodes if q.type == "BACKGROUND"); bg.inputs[0].default_value = (.45, .62, .9, 1); bg.inputs[1].default_value = .7
    l = bpy.data.lights.new("s", "SUN"); l.energy = 3; o = bpy.data.objects.new("s", l); o.rotation_euler = sun_to.to_track_quat("Z", "Y").to_euler(); S.collection.objects.link(o)
    S.render.engine = "CYCLES"; S.cycles.samples = 24; S.cycles.use_denoising = True; S.cycles.max_bounces = 3; S.render.resolution_x, S.render.resolution_y = 960, 640; S.render.image_settings.file_format = "JPEG"; S.view_settings.view_transform = "AgX"
    for k in cams.split(","):
        eye, look, mm = C[k][:3]; c = bpy.data.cameras.new(k); c.sensor_fit = "VERTICAL"; c.sensor_height = 24; c.lens = mm; c.clip_end = 3000; q = bpy.data.objects.new(k, c); q.location = eye; q.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler(); S.collection.objects.link(q); S.camera = q; S.render.filepath = str(H / f"cache/shapes/{k}.jpg"); bpy.ops.render.render(write_still=True)
