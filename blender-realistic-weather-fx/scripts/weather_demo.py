"""Demo độc lập snow/water/rain. Tạo scene riêng; không xóa scene người dùng.
Chạy trong Blender Text Editor > Run Script. Không cần add-on ngoài.
"""
import bpy, math, random
from mathutils import Vector
TAG = 'weather_fx_demo_v1'
MODE = 'RAIN'  # SNOW / WATER / RAIN
SEED = 29

def material(name, color, roughness, transmission=0, ior=1.45, bump=0):
    m = bpy.data.materials.new(name); m[TAG] = True; m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    p = n.get('Principled BSDF'); p.inputs['Base Color'].default_value = (*color, 1)
    p.inputs['Roughness'].default_value = roughness
    p.inputs['IOR'].default_value = ior
    p.inputs['Transmission Weight'].default_value = transmission
    if bump:
        noise = n.new('ShaderNodeTexNoise'); noise.inputs['Scale'].default_value = 38
        b = n.new('ShaderNodeBump'); b.inputs['Strength'].default_value = .25; b.inputs['Distance'].default_value = bump
        l.new(noise.outputs['Fac'], b.inputs['Height']); l.new(b.outputs['Normal'], p.inputs['Normal'])
    return m

def mesh(coll, name, verts, faces, mat):
    d = bpy.data.meshes.new(name); d[TAG] = True; d.from_pydata(verts, [], faces); d.update()
    o = bpy.data.objects.new(name, d); o[TAG] = True; coll.objects.link(o)
    if mat: d.materials.append(mat)
    return o

def surface(coll, name, width, n, z, amplitude, mat):
    verts=[]; faces=[]
    for j in range(n+1):
        for i in range(n+1):
            x = width*(i/n-.5); y = width*(j/n-.5)
            h=amplitude*(.55*math.sin(x*3+y*2)+.28*math.sin(y*7-x*3)+.17*math.sin(x*12+y*9))
            verts.append((x,y,z+h))
    for j in range(n):
        for i in range(n):
            k=j*(n+1)+i; faces.append((k,k+1,k+n+2,k+n+1))
    o=mesh(coll,name,verts,faces,mat)
    for p in o.data.polygons: p.use_smooth=True
    return o

def streaks(coll, mat, snow=False):
    r=random.Random(SEED); vs=[]; fs=[]
    for _ in range(900 if not snow else 500):
        x,y,z=r.uniform(-5,5),r.uniform(-5,5),r.uniform(.1,5)
        w=r.uniform(.006,.018) if snow else r.uniform(.001,.003)
        h=w*1.7 if snow else r.uniform(.06,.18)
        k=len(vs); vs.extend([(x-w,y,z),(x+w,y,z),(x+w+.12*h,y,z+h),(x-w+.12*h,y,z+h)])
        fs.append((k,k+1,k+2,k+3))
    return mesh(coll,'Weather particles | static preview',vs,fs,mat)

def main():
    if MODE not in {'RAIN','SNOW','WATER'}: raise ValueError(MODE)
    # Reuse only an explicitly tagged demo scene, never touch a user's scene.
    old=next((s for s in bpy.data.scenes if s.get(TAG)),None)
    scene=bpy.data.scenes.new('Weather FX Demo'); scene[TAG]=True
    if bpy.context.window: bpy.context.window.scene=scene
    if old:
        for o in list(old.objects):
            if o.get(TAG) and len(o.users_scene)==1: bpy.data.objects.remove(o,do_unlink=True)
        for c in list(old.collection.children):
            if c.get(TAG) and c.users==1 and not c.objects and not c.children: bpy.data.collections.remove(c)
        bpy.data.scenes.remove(old)
    for datablocks in (bpy.data.meshes,bpy.data.materials,bpy.data.cameras,bpy.data.lights,bpy.data.worlds):
        for d in list(datablocks):
            if d.get(TAG) and d.users==0: datablocks.remove(d)
    coll=bpy.data.collections.new('FX | '+MODE); coll[TAG]=True; scene.collection.children.link(coll)
    scene.unit_settings.system='METRIC'; scene.render.engine='CYCLES'; scene.cycles.samples=32; scene.cycles.use_denoising=True
    scene.render.resolution_x=1080; scene.render.resolution_y=1920; scene.render.resolution_percentage=50
    world=bpy.data.worlds.new('FX World'); world[TAG]=True; world.use_nodes=True
    world.node_tree.nodes['Background'].inputs[0].default_value=(.35,.48,.65,1)
    world.node_tree.nodes['Background'].inputs[1].default_value=.4; scene.world=world
    ground=material('FX | ground',(.09,.10,.12),.26 if MODE=='RAIN' else .8,bump=.015)
    surface(coll,'Ground',12,60,-.05,.01,ground)
    if MODE=='SNOW':
        snow=material('FX | snow',(.8,.86,.92),.78,ior=1.31,bump=.009)
        o=surface(coll,'Snow blanket',9,100,.06,.055,snow); mod=o.modifiers.new('Thickness','SOLIDIFY'); mod.thickness=.06
        streaks(coll,snow,True)
    else:
        water=material('FX | water',(.88,.95,1),.045,1,1.333)
        surface(coll,'Water surface',9 if MODE=='WATER' else 3,120,.12 if MODE=='WATER' else .008,.055 if MODE=='WATER' else .002,water)
        if MODE=='RAIN':
            rain=material('FX | rain',(.65,.75,.85),.12,.65,1.333); streaks(coll,rain)
    camd=bpy.data.cameras.new('FX Camera'); camd[TAG]=True; cam=bpy.data.objects.new('FX Camera',camd); cam[TAG]=True; coll.objects.link(cam)
    cam.location=(7,-9,5); cam.rotation_euler=(Vector((0,0,.8))-cam.location).to_track_quat('-Z','Y').to_euler(); camd.lens=42; scene.camera=cam
    ld=bpy.data.lights.new('FX Key','AREA'); ld[TAG]=True; ld.energy=1800; ld.shape='DISK'; ld.size=5
    lo=bpy.data.objects.new('FX Key',ld); lo[TAG]=True; coll.objects.link(lo); lo.location=(-3,4,6); lo.rotation_euler=(-lo.location).to_track_quat('-Z','Y').to_euler()
    print('Weather demo created:',MODE,bpy.app.version_string,'| Render with F12. Static preview only.')

if __name__=='__main__': main()
