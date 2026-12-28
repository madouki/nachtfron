import bpy,sys
A='/home/claude/game/site/assets/'
def dec(o,r):
    bpy.ops.object.select_all(action='DESELECT'); bpy.context.view_layer.objects.active=o; o.select_set(True); m=o.modifiers.new('d','DECIMATE'); m.ratio=r; m.use_collapse_triangulate=True
    while o.modifiers[0]!=m: bpy.ops.object.modifier_move_up(modifier='d')
    bpy.ops.object.modifier_apply(modifier='d')
tri=lambda o:sum(len(p.vertices)-2 for p in o.data.polygons)
N=[a for a in sys.argv[1:]]
for n,r in(q for q in(('hero',.36),('barbar',.26),('ghoul',.42),('knight',.36),('wraith',.42),('boss',.42),('diver',.42),('stoker',.42),('founder',.40),('cog',.42),('garg',.6),('warden',.40),('ringer',.42),('kraehe',.62)) if not N or q[0] in N):
    bpy.ops.wm.open_mainfile(filepath=n+'.blend')
    for o in list(bpy.data.objects):
        if o.type=='MESH': a=tri(o); dec(o,r); print('##',n,a,'->',tri(o))
    bpy.ops.export_scene.gltf(filepath=A+n+'_lo.glb',export_format='GLB',export_animations=True,export_animation_mode='ACTIONS',export_force_sampling=True,export_optimize_animation_size=True,export_skins=True,export_yup=True)
for LV in [q for q in('castle','under','tower','extra','glasturm') if not N or q in N]:
    bpy.ops.wm.open_mainfile(filepath=LV+'.blend'); T=[0,0]
    R=dict(lava=.5,water=.5,skull=.4,stone=.38,iron=.35,wax=.35,tin=.5,gold=.4,bronze=.45,bark=.4,rock=.4,roof=.45,black=.5,vine=.5,rose_=.3,leaf=1,wood=.6,banner=.5,wall=.62,floor=.62,dirt=.5,carpet=.6)
    for o in list(bpy.data.objects):
        if o.type!='MESH': continue
        k=o.name.split('_',1)[1]; a=tri(o)
        if not o.name.startswith('prop_') and k in R and R[k]<1 and not(LV=='glasturm' and k in('floor','carpet')): dec(o,R[k])
        T[0]+=a; T[1]+=tri(o); print('##',o.name,a,'->',tri(o))
    print('## castle',T); bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.context.scene.objects:
        if o.type=='MESH': o.hide_render=False; o.hide_set(False); o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=A+LV+'_lo.glb',export_format='GLB',use_selection=True,export_yup=True,export_animations=False,export_vertex_color='NONE')
    