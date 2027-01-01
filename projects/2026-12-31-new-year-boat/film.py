# The boat film. Usage: Blender -b assets/village.blend --python film.py -- WIDTH SAMPLES FOLDER FRAMES   (FRAMES: 1,90,300 or 1-450 or 1-450/3+0)
import bpy, sys, math, random, os
from mathutils import Vector
W, SPP, OUT, FR = sys.argv[sys.argv.index('--')+1:][:4]; W=int(W); SPP=int(SPP)
FPS=30; END=450; LIGHT=(3.2,3.7,4.2,4.7)     # seconds when each number lights up
def key(o,prop,frames):
    for t,v in frames: setattr(o,prop,v); o.keyframe_insert(prop,frame=t*FPS+1)
HERE=os.path.dirname(os.path.abspath(__file__)); random.seed(2027)
D=bpy.data; S=bpy.context.scene; C=S.collection
def lin(h):
    h=h.lstrip('#'); v=[int(h[i:i+2],16)/255 for i in (0,2,4)]
    return tuple(((c+.055)/1.055)**2.4 if c>.04045 else c/12.92 for c in v)+(1,)
def mat(name,col,rough=.75,emit=0,metal=0):
    m=D.materials.new(name); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Base Color'].default_value=lin(col); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit: b.inputs['Emission Color'].default_value=lin(col); b.inputs['Emission Strength'].default_value=emit
    return m
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
def ball(loc,scale,m,rot=(0,0,0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,location=loc,rotation=rot); o=bpy.context.object; o.scale=scale; smooth(o); o.data.materials.append(m); return o
def box(loc,size,m,bev=.02,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.scale=size
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3; o.data.materials.append(m); return o
def tube(pts,rad,m):
    cu=D.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=1; cu.bevel_resolution=8; cu.resolution_u=20; cu.use_fill_caps=True
    s=cu.splines.new('BEZIER'); s.bezier_points.add(len(pts)-1)
    for bp,p,r in zip(s.bezier_points,pts,rad): bp.co=p; bp.radius=r; bp.handle_left_type=bp.handle_right_type='AUTO'
    o=D.objects.new('t',cu); C.objects.link(o); cu.materials.append(m); return o
def lathe(prof,loc,m,sx=1,sy=1,rot=(0,0,0),n=64):
    vs=[(r*math.cos(2*math.pi*i/n)*sx,r*math.sin(2*math.pi*i/n)*sy,z) for r,z in prof for i in range(n)]
    fs=[(a*n+i,a*n+(i+1)%n,(a+1)*n+(i+1)%n,(a+1)*n+i) for a in range(len(prof)-1) for i in range(n)]
    me=D.meshes.new('l'); me.from_pydata(vs,[],fs); o=D.objects.new('l',me); C.objects.link(o); o.location=loc; o.rotation_euler=rot
    smooth(o); me.materials.append(m); s=o.modifiers.new('s','SUBSURF'); s.levels=s.render_levels=2; return o

# ---------- village on the far shore, using our own map's buildings ----------
keep={}
for o in list(D.objects):
    if o.name in ('pagoda','hills') or o.name.startswith(('house_','palm_','big_tree','boat_01','boat_03')): keep[o.name]=o
    else: o.hide_render=True
def put(name,x,y,z=.9,rz=None,s=1,copy=False):
    o=keep[name]
    if copy: o=o.copy(); C.objects.link(o)
    o.hide_render=False; o.parent=None; o.location=(x,y,z); o.scale=(s,)*3
    if rz is not None: o.rotation_euler[2]=rz
    return o
for n,o in keep.items(): o.hide_render=True
put('pagoda',0,80)
def house(n,x,y,rz):
    put(n,x,y,.9,rz)
house('house_mae',-22,72,-1.45); house('house_02',22,72,1.4); house('house_03',-37,75,-1.2); house('house_07',37,76,1.75)
for i,(x,y,s) in enumerate([(-12.5,68,1),(-30,66,1.1),(-46,68,1.2),(-52,74,1.1),(13,69,1.05),(30,67,1.05),(45,68,1.15),(52,75,1.2),(-16,84,1.2),(17,86,1.25),(-41,84,1.3),(42,88,1.25)]):
    put(f'palm_sugar_{i+1:02d}' if i%2 else f'palm_coconut_{i+1:02d}',x,y,.8,random.random()*6,s)
for x,y,s in [(-28,84,.95),(28,86,1),(-55,82,1.1),(57,86,1.1),(-64,74,1),(66,76,1)]: put('big_tree',x,y,.6,random.random()*6,s,True)
put('boat_01',-11.5,33,.12,.35,1); put('boat_03',15,46,.12,1.2,1)
grass=mat('shore','#2c4a35',.95); n=160
vs=[(-140+280*i/n, 62+1.6*math.sin(i*.37)+1.1*math.sin(i*.83+1),-.3) for i in range(n+1)]+[(-140+280*i/n,64.5+1.6*math.sin(i*.37)+1*math.sin(i*.83+1),.75) for i in range(n+1)]+[(-140+280*i/n,150,1.0) for i in range(n+1)]
fs=[(r*(n+1)+i,r*(n+1)+i+1,(r+1)*(n+1)+i+1,(r+1)*(n+1)+i) for r in (0,1) for i in range(n)]
me=D.meshes.new('shore'); me.from_pydata(vs,[],fs); o=D.objects.new('shore',me); C.objects.link(o); me.materials.append(grass); smooth(o)
hill=mat('hill','#27305f',1)
for x,y,sx,sz in [(-120,230,90,25),(-30,260,80,17),(70,250,90,22),(160,235,80,30)]: ball((x,y,-2),(sx,30,sz),hill)

# warm windows and lamps along the shore
warm=mat('warm','#ff9a3c',.5,4)
def point(loc,e,col='#ffb066',r=.3):
    l=D.lights.new('p','POINT'); l.energy=e; l.color=lin(col)[:3]; l.shadow_soft_size=r; ob=D.objects.new('p',l); ob.location=loc; C.objects.link(ob); return ob
for x in range(-54,55,6):
    if abs(x)<4: continue
    y=66.2+1.1*math.sin(x); lathe([(.02,0),(.2,.08),(.27,.28),(.2,.48),(.02,.56)],(x,y,2.3),warm,n=20); box((x,y,1.5),(.07,.07,1.7),mat('post','#3a2418'))
    point((x,y-.5,2.6),130)
for x in (-9,-4,4,9): point((x,62.5,5),700,'#ffa24f',1)
for x,y in [(-22,66),(22,66),(-37,69),(37,70)]: point((x,y,4.5),420)
point((0,64.5,9),1500,'#ffbd70',2)

# ---------- water ----------
w=mat('water','#0b1c3d',.06); nt=w.node_tree; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['IOR'].default_value=1.45
tc=nt.nodes.new('ShaderNodeTexCoord'); mp=nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.35,1.5,1)
nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=1.1; nz.inputs['Detail'].default_value=3
bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.16; bp.inputs['Distance'].default_value=.12
nt.links.new(tc.outputs['Object'],mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'],nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'],bp.inputs['Height']); nt.links.new(bp.outputs['Normal'],b.inputs['Normal'])
nz.noise_dimensions='4D'; q=nz.inputs['W']
for t,v in ((0,0),(END/FPS,3.2)): q.default_value=v; q.keyframe_insert('default_value',frame=t*FPS+1)
boat=D.objects.new('boat_root',None); C.objects.link(boat)
tb=nt.nodes.new('ShaderNodeTexCoord'); tb.object=boat; ln=nt.nodes.new('ShaderNodeVectorMath'); ln.operation='LENGTH'
sq=nt.nodes.new('ShaderNodeVectorMath'); sq.operation='MULTIPLY'; sq.inputs[1].default_value=(1.5,.55,0); nt.links.new(tb.outputs['Object'],sq.inputs[0]); nt.links.new(sq.outputs[0],ln.inputs[0])
def M(op,a,b_=None):
    k=nt.nodes.new('ShaderNodeMath'); k.operation=op
    for i,x in enumerate((a,b_)):
        if x is None: continue
        if isinstance(x,(int,float)): k.inputs[i].default_value=x
        else: nt.links.new(x,k.inputs[i])
    return k.outputs[0]
ph=nt.nodes.new('ShaderNodeValue'); 
for t,v in ((0,0),(END/FPS,-5*END/FPS)): ph.outputs[0].default_value=v; ph.outputs[0].keyframe_insert('default_value',frame=t*FPS+1)
dist=ln.outputs['Value']; wave=M('SINE',M('ADD',M('MULTIPLY',dist,7),ph.outputs[0])); ring=M('MULTIPLY',wave,M('MULTIPLY',M('EXPONENT',M('MULTIPLY',dist,-.55)),.5))
nt.links.new(M('ADD',nz.outputs['Fac'],ring),bp.inputs['Height'])
bpy.ops.mesh.primitive_plane_add(size=400,location=(0,100,0)); bpy.context.object.data.materials.append(w)

# ---------- paper-lantern material: bright at the flame below, soft paper above ----------
def paper(name,lo,mid,hi,strength,rib,light=None):
    m=D.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
    tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); r=N('ShaderNodeValToRGB'); e=N('ShaderNodeEmission'); out=N('ShaderNodeOutputMaterial')
    r.color_ramp.elements[0].color=lin(lo); r.color_ramp.elements[1].color=lin(hi); k=r.color_ramp.elements.new(.45); k.color=lin(mid)
    axis='Y' if rib else 'Z'
    L(tc.outputs['Generated'],sp.inputs[0]); L(sp.outputs[axis],r.inputs[0]); L(r.outputs[0],e.inputs[0])
    lw=N('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.35
    ed=N('ShaderNodeMapRange'); ed.inputs[1].default_value=0; ed.inputs[2].default_value=1; ed.inputs[3].default_value=strength; ed.inputs[4].default_value=strength*.3
    L(lw.outputs['Facing'],ed.inputs[0]); val=ed.outputs[0]
    if rib:
        nx=N('ShaderNodeTexNoise'); nx.inputs['Scale'].default_value=7; nx.inputs['Detail'].default_value=8
        a=N('ShaderNodeMapRange'); a.inputs[1].default_value=.3; a.inputs[2].default_value=.7; a.inputs[3].default_value=.86; a.inputs[4].default_value=1.1
        L(tc.outputs['Generated'],nx.inputs['Vector']); L(nx.outputs['Fac'],a.inputs[0])
        mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; L(val,mu.inputs[0]); L(a.outputs[0],mu.inputs[1]); val=mu.outputs[0]
    if light is not None:
        g=N('ShaderNodeMath'); g.operation='MULTIPLY'; L(val,g.inputs[0]); val=g.outputs[0]; q=g.inputs[1]
        for t,v in ((0,.2),(light,.2),(light+.35,1.25),(light+1.1,1)): q.default_value=v; q.keyframe_insert('default_value',frame=t*FPS+1)
        mxc=N('ShaderNodeMix'); mxc.data_type='RGBA'; mxc.inputs[6].default_value=lin('#7f7fc0'); L(r.outputs[0],mxc.inputs[7]); L(mxc.outputs[2],e.inputs[0]); q=mxc.inputs[0]
        for t,v in ((0,0),(light,0),(light+.35,1)): q.default_value=v; q.keyframe_insert('default_value',frame=t*FPS+1)
    L(val,e.inputs[1]); L(e.outputs[0],out.inputs[0]); return m
bigs=[paper(f'big{i}','#ffc23d','#ff9a1f','#f0561c',1.55,True,t) for i,t in enumerate(LIGHT)]
small=paper('small','#ffc04a','#ff8f22','#e24a1c',2.0,False)

# ---------- the year ----------
f=D.fonts.load(os.path.join(HERE,'assets/fonts/KhmerOSMoulLight.ttf'))
digs=[]
for ch in '២០២៧':
    cu=D.curves.new('d','FONT'); cu.body=ch; cu.font=f; cu.size=30; cu.extrude=1.3; cu.bevel_depth=.32; cu.bevel_resolution=5; cu.resolution_u=24
    o=D.objects.new('year',cu); C.objects.link(o); cu.materials.append(bigs[len(digs)]); o.rotation_euler=(math.pi/2,0,0); digs.append(o)
bpy.context.view_layer.update()
bb=[(min(c[0] for c in o.bound_box),max(c[0] for c in o.bound_box),min(c[1] for c in o.bound_box),max(c[1] for c in o.bound_box)) for o in digs]
gap=3.2; tot=sum(b[1]-b[0] for b in bb)+gap*3; H=max(b[3]-b[2] for b in bb); k=101/tot; x=-50.5
print('YEAR total',tot,'height',H,'scale',k)
for o,b,dz,rz in zip(digs,bb,(0,1.6,.6,2.0),(.02,-.015,.012,-.02)):
    o.scale=(k,)*3; o.location=(x-b[0]*k,108,28.5+dz-b[2]*k); o.rotation_euler=(math.pi/2,rz,0); x+=(b[1]-b[0]+gap)*k

# ---------- small sky lanterns ----------
prof=[(.40,0),(.46,.05),(.62,.75),(.60,1.05),(.38,1.28),(.02,1.36)]
proto=lathe(prof,(0,-500,0),small,n=32)
def lantern(x,y,z,s):
    o=proto.copy(); C.objects.link(o); o.location=(x,y,z); o.scale=(s,)*3; o.rotation_euler=(random.uniform(-.12,.12),random.uniform(-.12,.12),random.random()*6)
    v=random.uniform(.10,.2)*(y/60 if y>60 else .5); key(o,'location',[(0,(x,y,z-v*9)),(END/FPS,(x+v*2,y,z+v*6))])
cnt=0
while cnt<150:
    y=random.uniform(70,230); tx=random.uniform(-.6,.6); tz=random.uniform(.10,1.15)
    if .21<tz<.60 and abs(tx)<.52: continue
    if .60<tz<.86 and abs(tx)<.44: continue          # quiet sky behind the headline
    if tz>.6 and random.random()<.4: continue
    lantern(tx*y,y,tz*y+2,random.uniform(1.0,1.9)); cnt+=1
for x,y,z,s in [(-7.4,17,4.3,.62),(8.3,19,5.6,.6),(-13.2,29,6.6,.8),(13.4,27,3.9,.75)]: lantern(x,y,z,s)

woods=[mat(f'wood{i}',c,.62) for i,c in enumerate(('#6b4329','#7a4e30','#5e3a25','#74492c'))]
# ---------- people, seen from behind ----------
skin=mat('skin','#b9794f',.6); skin2=mat('skin2','#c78a5e',.6); white=mat('whitehair','#f4f1ec',.8); grey=mat('grey','#d9d6d4',.85); black=mat('blackhair','#1d1517',.45)
cream=mat('cream','#e8b84e',.8); blue=mat('blue','#4d78a8',.85); pink=mat('pink','#e2879a',.85); plum=mat('plum','#6d3358',.7); dark=mat('trouser','#30364f',.85); gold=mat('gold','#e0a63a',.35,0,.8)
krama=D.materials.new('krama'); krama.use_nodes=True; nt=krama.node_tree; b=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Roughness'].default_value=.9
tc=nt.nodes.new('ShaderNodeTexCoord'); ck=nt.nodes.new('ShaderNodeTexChecker'); ck.inputs['Scale'].default_value=22; ck.inputs['Color1'].default_value=lin('#c02f35'); ck.inputs['Color2'].default_value=lin('#f6ead9')
nt.links.new(tc.outputs['Object'],ck.inputs['Vector']); nt.links.new(ck.outputs['Color'],b.inputs['Base Color'])
Z=.59; Y=5.25
def torso(x,h,r,m,lean=0): return lathe([(.01,0),(r*1.05,.01),(r*1.12,h*.14),(r*1.0,h*.42),(r*1.02,h*.68),(r*.86,h*.86),(r*.42,h*.97),(r*.3,h*1.0)],(x,Y,Z),m,1.0,.72,(-.03,lean,0))
def head(x,z,r,hair,sk,tilt=0):
    ball((x,Y+.03,z),(r*.96,r*.98,r*1.06),sk)
    ball((x,Y-.012,z+r*.24),(r*1.05,r*1.04,r*.95),hair)
    for s in(-1,1): ball((x+s*r*.98,Y+.03,z-r*.12),(r*.13,r*.2,r*.25),sk)
    tube([(x,Y+.01,z-r*1.5),(x,Y+.02,z-r*.6)],(r*.42,r*.4),sk)
# grandpa (left)
mark=set(D.objects)
gx=0; torso(gx,.80,.29,blue,.05); head(gx+.05,Z+1.03,.19,grey,skin)
tube([(gx-.24,Y,Z+.64),(gx-.27,Y+.17,Z+.44),(gx+.05,Y+.36,Z+.50)],(.085,.075,.055),blue); ball((gx+.09,Y+.38,Z+.51),(.055,.055,.055),skin)
tube([(gx-.25,Y+.10,Z+.60),(gx-.19,Y-.10,Z+.76),(gx+.05,Y-.17,Z+.79),(gx+.27,Y-.10,Z+.75),(gx+.29,Y+.10,Z+.62)],(.06,.075,.08,.075,.06),krama)
kr=box((gx-.13,Y-.235,Z+.55),(.17,.035,.46),krama,.015,(.05,.04,0))
GPA=set(D.objects)-mark
# grandma (right)
mx=.64; torso(mx,.74,.285,cream,-.06); head(mx-.06,Z+.955,.185,white,skin2)
ball((mx-.06,Y-.20,Z+1.02),(.105,.09,.1),white); tube([(mx-.20,Y-.23,Z+1.07),(mx+.09,Y-.24,Z+.99)],(.011,.011),gold); ball((mx-.21,Y-.23,Z+1.073),(.022,)*3,gold)
tube([(mx+.23,Y,Z+.59),(mx+.38,Y-.02,Z+.33),(mx+.33,Y+.14,Z+.08)],(.083,.073,.055),cream); ball((mx+.32,Y+.16,Z+.06),(.055,.07,.045),skin2)
lathe([(.01,0),(.34,.0),(.35,.09),(.31,.17),(.29,.2)],(mx,Y+.02,Z-.005),plum,1,.8); lathe([(.352,.05),(.356,.065),(.352,.08)],(mx,Y+.02,Z),gold,1,.8)
g0=set(D.objects)
for a in ((gx-.215,Z+.635,.105,blue),(gx+.215,Z+.635,.10,blue)): ball((a[0],Y,a[1]),(a[2],a[2]*.95,a[2]),a[3])
tube([(gx+.23,Y,Z+.63),(gx+.44,Y+.05,Z+.42),(gx+.46,Y+.24,Z+.28)],(.085,.075,.055),blue); ball((gx+.46,Y+.27,Z+.27),(.055,.055,.055),skin)
tube([(gx-.16,Y+.44,Z+.68),(gx+.46,Y+.27,Z+.27),(gx+1.05,Y+.10,Z-.12)],(.024,.024,.022),woods[1])
ob=ball((gx+1.27,Y+.04,Z-.265),(.27,.035,.09),woods[3],(0,.585,-.28))
GPA|=set(D.objects)-g0
for a in ((mx-.205,Z+.585,.10,cream),(mx+.205,Z+.585,.10,cream),(.02,Z+.40,.07,pink),(.215,Z+.40,.07,pink)): ball((a[0],Y,a[1]),(a[2],a[2]*.95,a[2]),a[3])
# grandchild (middle), leaning on grandma; grandma's arm around the child
cx=.09; torso(cx,.52,.205,pink,.10); head(cx+.09,Z+.70,.165,black,skin2)
for s in(-1,1): ball((cx+.09+s*.165,Y-.04,Z+.77),(.07,.07,.085),black); ball((cx+.09+s*.135,Y-.05,Z+.79),(.03,.035,.035),mat('rib','#d8404f'))
tube([(mx-.22,Y-.02,Z+.60),(mx-.40,Y-.14,Z+.47),(mx-.60,Y-.185,Z+.36),(cx-.10,Y-.165,Z+.30)],(.08,.075,.065,.05),cream); ball((cx-.13,Y-.165,Z+.29),(.06,.035,.045),skin2)
tube([(cx-.15,Y+.02,Z+.40),(cx-.25,Y+.06,Z+.27),(cx-.36,Y+.14,Z+.10)],(.06,.05,.04),pink); ball((cx-.37,Y+.15,Z+.08),(.042,.05,.035),skin2)
lathe([(.01,0),(.24,0),(.24,.08),(.20,.13)],(cx,Y+.02,Z-.004),dark,1,.8); 
GPA.add(lathe([(.01,0),(.33,0),(.33,.08),(.29,.13)],(gx,Y+.02,Z-.004),dark,1,.8))
new=[o for o in D.objects if o not in mark]
bpy.context.view_layer.update()
gpa=D.objects.new('gpa',None); fam=D.objects.new('fam',None)
for e in (gpa,fam): C.objects.link(e); e.parent=boat
def is_gpa(o): return o in GPA
from mathutils import Matrix
for o in new:
    e=gpa if is_gpa(o) else fam
    off=(0,Y,Z) if e is gpa else (.37,Y,Z)
    o.parent=e; o.matrix_parent_inverse=Matrix.Translation((-off[0],-off[1],-off[2]))
gpa.location=(0,-.95,.40); fam.location=(0,.55,.36)
# the boat: a long wooden sampan with raised ends
def hull(inset):
    n,mm=64,24; vs=[]
    for i in range(n+1):
        t=-1+2*i/n; w=(.74-inset)*(1-abs(t)**2.6)**.75+.035; low=-.16+.42*abs(t)**3.2+(.0 if not inset else .03); top=.42+.62*abs(t)**3.0
        for j in range(mm+1):
            u=-1+2*j/mm; vs.append((w*math.copysign(abs(u)**.72,u),t*2.75,low+(top-low)*abs(u)**2.6))
    fs=[(i*(mm+1)+j,i*(mm+1)+j+1,(i+1)*(mm+1)+j+1,(i+1)*(mm+1)+j) for i in range(n) for j in range(mm)]
    me=D.meshes.new('hull'); me.from_pydata(vs,[],fs); o=D.objects.new('hull',me); C.objects.link(o); smooth(o); return o
bw=mat('boatwood','#7d3f22',.45); red=mat('boatred','#b5342a',.5)
o=hull(0); o.data.materials.append(bw); sm=o.modifiers.new('s','SOLIDIFY'); sm.thickness=.045; sm.offset=1; o.parent=boat
for sd in (-1,1):
    pts=[]
    for i in range(17):
        t=-1+2*i/16; pts.append((sd*((.74)*(1-abs(t)**2.6)**.75+.035),t*2.75,.42+.62*abs(t)**3.0+.01))
    tube(pts,[.038]*17,red).parent=boat
for yy in (-.95,.55): 
    o=box((0,yy,.33),(1.36,.42,.05),woods[3],.012); o.parent=boat
# lamp at the front of the boat
lp=[lathe([(.10,0),(.13,.03),(.17,.16),(.13,.30),(.08,.33)],(0,2.05,.62),small,n=32),lathe([(.1,0),(.1,.03),(.01,.05)],(0,2.05,.95),woods[2],n=32),lathe([(.01,-.28),(.05,-.28),(.05,0),(.13,.0),(.13,.03),(.1,.035)],(0,2.05,.59),woods[2],n=32),point((0,1.75,1.15),26,'#ffa75a',.2),point((-.35,-.15,1.1),7,'#ffb878',.2)]
for o in lp: o.parent=boat
# movement
for i in range(0,END+61,3):
    t=i/FPS; w=2*math.pi*t/3.0
    boat.location=(-.75+.085*t,6.0+.40*t+.05*math.sin(w-.6),.02+.022*math.sin(t*1.7)); boat.rotation_euler=(.010*math.sin(t*1.7+1),.017*math.sin(t*1.25),-.50+.018*t)
    gpa.rotation_euler=(-.05-.10*math.sin(w),.05*math.cos(w),.20*math.sin(w+1.2)); fam.rotation_euler=(.012*math.sin(t*1.1),.02*math.sin(t*1.25+.5),0)
    for o in (boat,gpa,fam):
        o.keyframe_insert('rotation_euler',frame=i+1)
    boat.keyframe_insert('location',frame=i+1)
# little floating lights on the water
for x,y in [(-3.1,9.5),(3.4,11),(-5.4,14),(5.9,16.5),(-2.4,18),(2.2,21),(-8.5,21),(8.8,24),(-5,28),(5,31),(-12,31),(13,34)]:
    pad(x,y,.42) if 0 else None
    q=proto.copy(); C.objects.link(q); q.scale=(.42,.42,.36); q.rotation_euler=(0,0,random.random()*6)
    key(q,'location',[(0,(x,y,.03)),(END/FPS,(x+random.uniform(-.4,.4),y+random.uniform(.2,.7),.03))])
# lotus flowers
lot=mat('lotus','#f08fb0',.6,.12); lot2=mat('lotus2','#ffd0dc',.6,.12); leaf=mat('leaf','#2d6a4c',.55)
def lotus(x,y,s):
    for ring,(cnt,tilt,m) in enumerate(((8,1.0,lot),(8,.62,lot),(6,.28,lot2))):
        for i in range(cnt):
            a=2*math.pi*(i+ring*.5)/cnt; d=.16*s*math.sin(tilt)
            o=ball((x+math.cos(a)*d,y+math.sin(a)*d,.05+.16*s*math.cos(tilt)),(.065*s,.025*s,.18*s),m); o.rotation_mode='XYZ'
            v=Vector((math.cos(a)*math.sin(tilt),math.sin(a)*math.sin(tilt),math.cos(tilt))); o.rotation_mode='QUATERNION'; o.rotation_quaternion=v.to_track_quat('Z','Y')
    ball((x,y,.12*s),(.05*s,)*3,gold)
def pad(x,y,r):
    bpy.ops.mesh.primitive_cylinder_add(vertices=48,radius=r,depth=.015,location=(x,y,.02)); bpy.context.object.data.materials.append(leaf)
for x,y,s in [(-1.75,3.4,1.1),(-2.6,4.9,1.2),(1.95,3.7,1.15),(3.0,5.6,1.2),(-4.4,8.2,1.2),(4.9,9.0,1.2),(-6.2,11.5,1.2),(6.6,13,1.2)]:
    lotus(x,y,s)
    for _ in range(4): a=random.random()*6.28; r=random.uniform(.38,.75); pad(x+math.cos(a)*r,y+math.sin(a)*r,random.uniform(.2,.36))

# ---------- sky ----------
wd=S.world or D.worlds.new('w'); S.world=wd; wd.use_nodes=True; nt=wd.node_tree; nt.nodes.clear(); N=nt.nodes.new; L=nt.links.new
tc=N('ShaderNodeTexCoord'); sp=N('ShaderNodeSeparateXYZ'); r=N('ShaderNodeValToRGB'); bg=N('ShaderNodeBackground'); out=N('ShaderNodeOutputWorld')
els=[(0,'#e79a86'),(.07,'#b87494'),(.20,'#625a9c'),(.42,'#2c4384'),(.8,'#182a5e')]
cr=r.color_ramp; cr.elements[0].position=0; cr.elements[0].color=lin(els[0][1]); cr.elements[1].position=.8; cr.elements[1].color=lin(els[-1][1])
for p,c in els[1:-1]: q=cr.elements.new(p); q.color=lin(c)
L(tc.outputs['Generated'],sp.inputs[0]); L(sp.outputs['Z'],r.inputs[0])
vo=N('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=95; st=N('ShaderNodeMapRange'); st.inputs[1].default_value=.0; st.inputs[2].default_value=.075; st.inputs[3].default_value=1.1; st.inputs[4].default_value=0
L(tc.outputs['Generated'],vo.inputs['Vector']); L(vo.outputs['Distance'],st.inputs[0])
mk=N('ShaderNodeMapRange'); mk.inputs[1].default_value=.15; mk.inputs[2].default_value=.5; mk.inputs[3].default_value=0; mk.inputs[4].default_value=1; L(sp.outputs['Z'],mk.inputs[0])
sc=N('ShaderNodeSeparateColor'); L(vo.outputs['Color'],sc.inputs[0]); m1=N('ShaderNodeMath'); m1.operation='MULTIPLY'; L(st.outputs[0],m1.inputs[0]); L(mk.outputs[0],m1.inputs[1])
pw=N('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=3; L(sc.outputs[0],pw.inputs[0]); m2=N('ShaderNodeMath'); m2.operation='MULTIPLY'; L(m1.outputs[0],m2.inputs[0]); L(pw.outputs[0],m2.inputs[1])
mx_=N('ShaderNodeVectorMath'); mx_.operation='ADD'; L(r.outputs[0],mx_.inputs[0]); L(m2.outputs[0],mx_.inputs[1]); L(mx_.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=.62; L(bg.outputs[0],out.inputs[0])
# soft warm key as if from the lantern numbers, and gentle fill on their backs
def area(loc,target,size,e,col):
    l=D.lights.new('a','AREA'); l.size=size; l.energy=e; l.color=lin(col)[:3]; o=D.objects.new('a',l); o.location=loc; o.rotation_euler=(Vector(target)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C.objects.link(o); o.visible_camera=False; o.visible_glossy=False
area((0,24,10),(0,8,1),8,1500,'#ffb873'); area((-4,1,5.5),(0,8,1),3.5,150,'#ffc999')

# ---------- camera: starts close to the boat, opens up to show the year ----------
cd=D.cameras.new('c'); cam=D.objects.new('c',cd); C.objects.link(cam); cam.rotation_euler=(math.pi/2,0,0); S.camera=cam
cd.sensor_fit='HORIZONTAL'; cd.sensor_width=36; cd.clip_end=2000; cd.clip_start=.05
def ease(a): a=max(0,min(1,a)); return a*a*a*(a*(a*6-15)+10)
for i in range(0,END+1,3):
    t=i/FPS; e=ease((t-.6)/5.2); vw=.66+(1.06-.66)*e; mid=-.10+(.165+.10)*e
    cam.location=(-.25+.25*e,.2+3.4*ease(t/19)*1.25,2.0+.35*e); cd.lens=36/vw; cd.shift_y=mid/vw
    cam.keyframe_insert('location',frame=i+1); cd.keyframe_insert('lens',frame=i+1); cd.keyframe_insert('shift_y',frame=i+1)
S.render.fps=FPS; S.frame_start=1; S.frame_end=END
# straight, even movement for things with only two keys
from bpy_extras import anim_utils
for act in D.actions:
    for ly in act.layers:
        for sp_ in ly.strips:
            for cb in sp_.channelbags:
                for fc in cb.fcurves:
                    if len(fc.keyframe_points)==2:
                        for kp in fc.keyframe_points: kp.interpolation='LINEAR'
R=S.render; R.resolution_x=W; R.resolution_y=round(W*16/9); R.resolution_percentage=100; R.engine='CYCLES'
pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
for d in pr.devices: d.use=d.type=='METAL'
cy=S.cycles; cy.device='GPU'; cy.samples=SPP; cy.use_denoising=True; cy.denoiser='OPENIMAGEDENOISE'; cy.denoising_use_gpu=True; cy.max_bounces=5; cy.sample_clamp_indirect=4; cy.use_animated_seed=True; R.use_persistent_data=True
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.35
R.image_settings.file_format='PNG'; R.image_settings.compression=15
if '-' in FR:
    rng,_,st=FR.partition('/'); a,b=map(int,rng.split('-')); n,_,k=(st or '1+0').partition('+'); frames=range(a+int(k),b+1,int(n))
else: frames=map(int,FR.split(','))
import time
for f_ in frames:
    p=os.path.join(os.path.abspath(OUT),f'{f_:04d}.png')
    if os.path.exists(p): continue
    t0=time.time(); S.frame_set(f_); R.filepath=p; bpy.ops.render.render(write_still=True); print('FRAME',f_,round(time.time()-t0,2),flush=True)
