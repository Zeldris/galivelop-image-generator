"""Piezas comunes de las maquetas orcas en Blender: hueso, atadura, cuerda tensa, piel, piedra, suelo, luz y render.
Cada edificio las usa con su propio diseño (docs/metodo/fichas/). Unidades: metros. La cámara mira hacia +y."""
import math
import os

import bpy
import numpy as np
from mathutils import Matrix, Vector  # noqa: F401

rng = np.random.default_rng(11)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
MASK = bool(os.environ.get("MASCARA"))    # solo el edificio, sin suelo ni cielo: su canal alfa recorta lo pintado


def material(name, dark, light, rough, scale, bump, mid=None, stretch=(1, 1, 1), low=None):
    """Color por ruido entre dark y light; `low` = (color, altura) ensucia por abajo."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    N, L = m.node_tree.nodes, m.node_tree.links
    b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = rough
    co, mp = N.new("ShaderNodeTexCoord"), N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = stretch
    L.new(co.outputs["Object"], mp.inputs["Vector"])

    def noise(s):
        n = N.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value, n.inputs["Detail"].default_value = s, 12
        L.new(mp.outputs["Vector"], n.inputs["Vector"])
        return n.outputs["Fac"]
    ramp = N.new("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].position, e[1].position, e[0].color, e[1].color = .36, .66, (*dark, 1), (*light, 1)
    if mid:
        e.new(.5).color = (*mid, 1)
    L.new(noise(scale), ramp.inputs["Fac"])
    out = ramp.outputs["Color"]
    if low:
        xyz, rg = N.new("ShaderNodeSeparateXYZ"), N.new("ShaderNodeMapRange")
        L.new(co.outputs["Object"], xyz.inputs[0])
        rg.inputs["From Min"].default_value, rg.inputs["From Max"].default_value = 0, low[1]
        rg.inputs["To Min"].default_value, rg.inputs["To Max"].default_value = .85, 0
        L.new(xyz.outputs["Z"], rg.inputs["Value"])
        mix = N.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        L.new(rg.outputs[0], mix.inputs["Factor"])
        L.new(out, mix.inputs["A"])
        mix.inputs["B"].default_value = (*low[0], 1)
        out = mix.outputs["Result"]
    L.new(out, b.inputs["Base Color"])
    bu = N.new("ShaderNodeBump")
    bu.inputs["Strength"].default_value, bu.inputs["Distance"].default_value = bump, .05
    L.new(noise(scale * 3), bu.inputs["Height"])
    L.new(bu.outputs["Normal"], b.inputs["Normal"])
    return m


def mesh(name, verts, faces, m, thick=0):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(map(float, p)) for p in verts], [], faces)
    me.materials.append(m)
    me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
    me.update()
    o = bpy.data.objects.new(name, me)
    scene.collection.objects.link(o)
    if thick:
        o.modifiers.new("s", "SOLIDIFY").thickness = thick
    return o


def frame(P):
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    u, U = np.cross(T[0], [.31, .2, .93]), []
    for t in T:
        u = u - t * (u @ t)
        u /= np.linalg.norm(u)
        U.append(u.copy())
    U = np.array(U)
    return T, U, np.cross(T, U)


def bone(P, r0, r1, m, head=1.5, foot=1.35, raw=0., broken=False):
    """Hueso largo por el camino P: r0 en el pie, r1 en la punta, con cabeza de dos lóbulos en cada extremo.
    `raw` lo deja en bruto: bultos, zonas planas, ovalado. `broken` parte la punta en astillas."""
    n, w = 120, 40
    s, q = np.linspace(0, 1, len(P)), np.linspace(0, 1, n)
    P = np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1)
    _, U, V = frame(P)
    L = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
    r = r0 + (r1 - r0) * q ** .8
    r = r * (1 + .10 * np.cos(q * 8 + rng.uniform(0, 6)) + .05 * np.cos(q * 23 + rng.uniform(0, 6)))
    gain = np.zeros(n)
    for d, size, top in ((q * L, r0 * 2.2, foot), ((1 - q) * L, r1 * 2.6, head)):
        if broken and size == r1 * 2.6:
            continue
        c = np.exp(-((d - size * .42) / (size * .62)) ** 2)
        gain = np.maximum(gain, c * (top - 1))
        r = r * np.sqrt(np.clip(1 - np.clip((size * .40 - d) / (size * .42), 0, 1) ** 2, .02, 1))
    a, turn = np.arange(w) / w * 2 * np.pi, rng.uniform(0, 3)
    rough = rng.normal(size=(n // 5 + 2, w // 4 + 1))
    rough[:, -1] = rough[:, 0]
    big = field(5, 11, w + 1, n)
    big = big[:, :w] * (1 - a / (2 * np.pi)) + big[:, 0:1] * a / (2 * np.pi)  # cierra la vuelta
    oval, spin, chip = raw * rng.uniform(.10, .28), np.cumsum(rng.normal(size=n)) * .02, rng.uniform(0, 6)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    jag = (np.abs(np.interp(np.arange(w), np.arange(0, w + 1, 4), np.resize(rng.normal(size=10), 11))) * 1.3 + rng.uniform(0, .35, w)) * r1 * broken
    v = []
    for i in range(n):
        k, fr = divmod(i / 5, 1)
        row = np.interp(a / (2 * np.pi) * (w // 4), np.arange(w // 4 + 1), rough[int(k)] * (1 - fr) + rough[int(k) + 1] * fr)
        R = r[i] * (1 + gain[i]) * (1 + .75 * gain[i] * np.cos(2 * (a + turn))) * (1 + .085 * row) * (1 + raw * .20 * big[i]) * (1 + oval * np.cos(2 * (a - chip) + spin[i]))
        v += list(P[i] - T[i] * (jag * np.clip((i - n + 9) / 8, 0, 1))[:, None] + U[i] * (np.cos(a) * R)[:, None] + V[i] * (np.sin(a) * R)[:, None])
    f = [(i * w + j, i * w + (j + 1) % w, (i + 1) * w + (j + 1) % w, (i + 1) * w + j) for i in range(n - 1) for j in range(w)]
    return mesh("hueso", v, f + [tuple(range(w))[::-1], tuple(range((n - 1) * w, n * w))], m)


def curve(paths, radius, m):
    cv = bpy.data.curves.new("c", "CURVE")
    cv.dimensions, cv.bevel_depth, cv.bevel_resolution = "3D", radius, 2
    for P in paths:
        sp = cv.splines.new("POLY")
        sp.points.add(len(P) - 1)
        for i, p in enumerate(P):
            sp.points[i].co = (*map(float, p), 1)
    cv.materials.append(m)
    scene.collection.objects.link(bpy.data.objects.new("cuerda", cv))


def lash(c, t, r, turns, m, thick=.024, tail=True):
    """Atadura: vueltas irregulares alrededor de un hueso de radio r, con su cabo suelto."""
    t = np.array(t, float) / np.linalg.norm(t)
    u = np.cross(t, [.2, .31, .93])
    u /= np.linalg.norm(u)
    w, n = np.cross(t, u), int(turns * 20)
    a, al = np.linspace(0, turns * 2 * np.pi, n), np.linspace(-1, 1, n) * turns * thick * .95 + rng.normal(size=n) * thick * .2
    knots = np.arange(0, n + 9, 9)
    R = r + thick * .6 + np.abs(np.interp(np.arange(n), knots, rng.normal(size=len(knots)))) * thick * .9
    P = np.array(c) + t * al[:, None] + u * (np.cos(a) * R)[:, None] + w * (np.sin(a) * R)[:, None]
    if tail:
        P = np.vstack([P, [P[-1] + [rng.normal() * .03, rng.normal() * .03, -.05 * k] for k in range(1, int(rng.integers(4, 9)))]])
    curve([P], thick * .62, m)


def rope(P, r, m, twist=9.):
    """Cuerda de tres cabos trenzados por el camino P."""
    P = np.asarray(P, float)
    d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    q = np.linspace(0, d[-1], int(d[-1] / .03) + 2)
    P = np.stack([np.interp(q, d, P[:, i]) for i in range(3)], 1)
    _, U, V = frame(P)
    curve([P + U * (np.cos(q * twist + f) * r * .55)[:, None] + V * (np.sin(q * twist + f) * r * .55)[:, None]
           for f in (0, 2.09, 4.19)], r * .55, m)


def field(nx, ny, sx, sy):
    """Ruido suave de sy × sx con nx × ny celdas."""
    g = rng.normal(size=(ny + 2, nx + 2))
    y, x = np.linspace(0, ny, sy), np.linspace(0, nx, sx)
    y0, x0 = y.astype(int), x.astype(int)
    fy, fx = (y - y0)[:, None], (x - x0)[None]
    fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy)
    return (g[y0][:, x0] * (1 - fx) + g[y0][:, x0 + 1] * fx) * (1 - fy) + (g[y0 + 1][:, x0] * (1 - fx) + g[y0 + 1][:, x0 + 1] * fx) * fy


def grid(V, m, thick=.03, keep=None):
    """Malla de una rejilla V[fila, columna, 3]; `keep` quita celdas."""
    h, w = V.shape[:2]
    f = [(j * w + i, j * w + i + 1, (j + 1) * w + i + 1, (j + 1) * w + i) for j in range(h - 1) for i in range(w - 1)
         if keep is None or keep[j, i]]
    return mesh("piel", V.reshape(-1, 3), f, m, thick)


def stone(c, r, m):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=tuple(map(float, c)))
    o = bpy.context.object
    o.data.materials.append(m)
    cuts = [(d / np.linalg.norm(d), rng.uniform(.62, .9)) for d in rng.normal(size=(9, 3))]
    p = np.empty(len(o.data.vertices) * 3)
    o.data.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    for d, k in cuts:
        p = p - d * np.maximum(0, p @ d - k)[:, None]
    o.data.vertices.foreach_set("co", (p * r * [1.15, 1, .75]).ravel())
    o.rotation_euler = (0, 0, rng.uniform(0, 6))


def ground(m, k=1.):
    if MASK:
        return
    n = 160
    X, Y, h = np.linspace(-16 * k, 16 * k, n), np.linspace(-13 * k, 60, n), field(40, 40, n, n) * .03 + field(110, 110, n, n) * .014
    grid(np.stack([*np.meshgrid(X, Y), h - .02], 2), m, 0)
    bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 300, -.03))
    bpy.context.object.data.materials.append(m)


def light(p, energy, color, size, at=(0, 0, 2.2)):
    li = bpy.data.lights.new("l", "AREA")
    li.energy, li.color, li.size = energy, color, size
    o = bpy.data.objects.new("l", li)
    o.location, o.rotation_euler = p, (Vector(at) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    scene.collection.objects.link(o)


def render(path, samples, camera, lens, shift, sky, strength, percent=100, size=(1344, 768)):
    ca = bpy.data.cameras.new("c")
    o = bpy.data.objects.new("c", ca)
    scene.collection.objects.link(o)
    scene.camera, o.location, o.rotation_euler = o, camera, (math.radians(90), 0, 0)
    ca.sensor_width, ca.lens, ca.shift_y = 36, lens, shift
    scene.world = bpy.data.worlds.new("w")
    scene.world.use_nodes = True
    bg = scene.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value, bg.inputs[1].default_value = (*sky, 1), strength
    r = scene.render
    r.engine, scene.cycles.device, scene.cycles.samples, scene.cycles.use_denoising = "CYCLES", "CPU", samples, True
    r.resolution_percentage = percent
    r.resolution_x, r.resolution_y, r.threads_mode, r.threads = *size, "FIXED", 6
    scene.view_settings.view_transform, r.image_settings.file_format, r.filepath = "AgX", "PNG", path
    big = max(size)
    px = lens / 36 * big / -camera[1]
    print("ESCALA", *size, f"{px:.2f} px/m, horizonte {size[1] / 2 + shift * big:.1f}, suelo {size[1] / 2 + shift * big + camera[2] * px:.1f}")
    r.film_transparent, r.image_settings.color_mode = MASK, "RGBA" if MASK else "RGB"
    bpy.ops.render.render(write_still=True)
