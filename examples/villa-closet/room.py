"""Villa 2F Walk-In Closet, built from room.json (measured off the player's frames by tools/room_model.py) with the walls' own pictures (textures.py).
  blender -b -P room.py -- check <frame key> <out.png>     full walls, his camera
  blender -b -P room.py -- still <out.png> <seconds> [az el dist]   |   anim <outdir> [from to]   the cut-away model with the gadgets"""
import bpy,sys,math,json,random
from pathlib import Path
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:];H=Path(__file__).resolve().parent;J=json.load(open(H/'room.json'));r=J['room'];TX=str(H/'tex')+'/';FULL=A[0]=='check';random.seed(3)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene;L=sc.collection.objects.link
def use_gpu(scene):
    """the first graphics card type this PC has, else the processor (slow, but it works)"""
    pr=bpy.context.preferences.addons['cycles'].preferences
    for kind in('OPTIX','CUDA','HIP','METAL','ONEAPI'):
        try:pr.compute_device_type=kind;pr.get_devices()
        except Exception:continue
        found=[d for d in pr.devices if d.type==kind]
        if found:
            for d in pr.devices:d.use=d.type==kind
            scene.cycles.device='GPU';print('rendering on',kind);return
    print('rendering on CPU')
sc.render.engine='CYCLES';use_gpu(sc)
sc.cycles.samples=48;sc.cycles.use_denoising=True;sc.view_settings.view_transform='Standard';sc.render.film_transparent=True;sc.render.use_persistent_data=True;sc.cycles.max_bounces=5
xE,xF,yN=r['xE'],r['xF'],r['yN'];HT=3.0 if FULL else 2.62;LO=3.0 if FULL else .37;WH=2.95 if FULL else 1.30;ST=3.0 if FULL else 1.15;TW=.16
def mat(n,c=(1,1,1),ro=.75,me=0,tex=None,e=0,gain=1,alpha=False):
    m=bpy.data.materials.get(n)
    if m:return m
    m=bpy.data.materials.new(n);m.use_nodes=True;N=m.node_tree;b=N.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=ro;b.inputs['Metallic'].default_value=me;b.inputs['Specular IOR Level'].default_value=.25
    if tex:
        t=N.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(tex,check_existing=True);g=N.nodes.new('ShaderNodeHueSaturation');g.inputs['Value'].default_value=gain;N.links.new(t.outputs[0],g.inputs['Color']);N.links.new(g.outputs[0],b.inputs['Base Color'])
        if alpha:N.links.new(t.outputs[1],b.inputs['Alpha'])
        else:
            u=N.nodes.new('ShaderNodeBump');u.inputs['Strength'].default_value=.35;u.inputs['Distance'].default_value=.02;N.links.new(t.outputs[0],u.inputs['Height']);N.links.new(u.outputs[0],b.inputs['Normal'])
    if e:b.inputs['Emission Color'].default_value=(*c,1);b.inputs['Emission Strength'].default_value=e
    return m
t=lambda n,g=1:mat(n,tex=TX+n+'.png',gain=g)
south,north,stone,warm,barri,planks,steel,floor=[t(n) for n in('south','north','stone','warmstone','barricade','planks','steel','floor')]
wood=mat('wood',(.105,.045,.024),.55);woodd=mat('woodd',(.05,.022,.013),.7);trim=mat('trim',(.24,.19,.135),.6);green=mat('green',(.075,.125,.115),.6);cut=mat('cut',(.030,.032,.038),.7);skirt=mat('skirt',(.055,.065,.062),.6)
post=mat('post',(.16,.13,.10),.85);plas=mat('plas',(.42,.44,.46),.9);red=mat('red',(.13,.035,.03),.6);yel=mat('yel',(.42,.27,.05),.6);board=mat('board',(.085,.085,.05),.8);raw=mat('raw',(.50,.33,.16),.8)
def area(loc,at,s,e,c):l=bpy.data.lights.new('a','AREA');l.size=s;l.energy=e;l.color=c;o=bpy.data.objects.new('a',l);o.location=loc;o.rotation_euler=(Vector(at)-Vector(loc)).to_track_quat('-Z','Y').to_euler();L(o);return o
GR={}      # group -> objects, moved together
def add(o,g):GR.setdefault(g,[]).append(o);return o
def box(x0,x1,y0,y1,z0,z1,m,g='floor',uv=None,bev=0):
    """uv=(origin,U,V,w,h): the picture lies on the box as it lies on the wall"""
    v=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)];F=[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]
    me=bpy.data.meshes.new('b');c=Vector(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2));me.from_pydata([Vector(p)-c for p in v],[],F);me.validate();o=bpy.data.objects.new('b',me);o.location=c;L(o);me.materials.append(m)
    if uv:
        q=me.uv_layers.new();O,U,V,w,h=uv
        for l in me.loops:p=me.vertices[l.vertex_index].co+c-Vector(O);q.data[l.index].uv=(p.dot(Vector(U))/w,p.dot(Vector(V))/h)
    if bev:k=o.modifiers.new('b','BEVEL');k.width=bev;k.segments=2
    return add(o,g)
Z=(0,0,1);uS=((xF,0,0),(-1,0,0),Z,xF,3);uN=((0,yN,0),(1,0,0),Z,xE,3);uE=((0,yN,0),(0,-1,0),Z,1.64,3.4);uSt=((0,0,0),(1,0,0),Z,3.9,1.15)
def cap(x0,x1,y0,y1,z,g):FULL or box(x0-.006,x1+.006,y0-.006,y1+.006,z,z+.025,cut,g)
# floor slab
box(-TW,xE+TW+.0,-TW,yN+TW,-.20,-.02,cut);box(0,xE,0,yN,-.02,0,floor,uv=((0,0,0),(1,0,0),(0,1,0),xE,yN))
if not FULL:box(-1.25,-TW,-TW,y1h:=2.35,-.20,-.10,cut,'W');och=mat('och',(.46,.33,.13),.9);box(-1.25,-TW,-TW,y1h,-.10,-.0,och,'W');box(-1.30,-1.25,-TW,y1h,-.10,1.15,och,'W')
XB=5.50     # back of the wardrobe
box(xE,XB+.12,-TW,r['ys0']+.2,-.20,-.02,cut)
# south wall with the door to Master Bedroom
d0,d1,dz,lt=r['dx0'],r['dx1'],r['dz'],r['lt'];g='S'
for a,b in((-TW,d0),(d1,XB+.12)):box(a,b,-TW,0,0,LO,south,g,uS);cap(a,b,-TW,0,LO,g)
if FULL:box(d0,d1,-TW,0,dz,LO,south,g,uS)
for a,b in((d0-lt,d0+.02),(d1-.02,d1+lt)):box(a,b,-TW-.04,.045,0,dz,trim,'door',bev=.008)
box(d0-lt-.005,d1+lt+.005,-TW-.045,.05,dz-.01,dz+.13,trim,'door',bev=.01);box(d0-lt-.06,d1+lt+.06,-TW-.07,.09,dz+.13,dz+.18,trim,'door',bev=.01);box(d0+.02,d1-.02,-TW-.02,.02,-.03,.014,trim,'door')
box(d0-lt,d1+lt,-.62,-TW,-.10,-.0,mat('carpet',(.20,.045,.03),.95),'door');box(d0-lt,d1+lt,-.62,-TW,-.20,-.10,cut,'door')
for a,b in((0,d0-lt),(d1+lt,xF)):box(a,b,0,.02,0,.11,skirt,g)
if FULL:box(3.86,3.89,.01,.04,1.1,2.98,trim,g);box(3.80,3.94,0,.05,.95,1.12,mat('sw',(.6,.6,.55)),g);box(.4,3.89,.01,.04,2.96,2.99,trim,g)
# west wall: three soft panels. The first is opened (the rotate), the other two are reinforced
g='W';uW=((0,0,0),(0,1,0),Z,2.2,3.5);y1,y2=r['yr1'],r['yr2']
hole=[(.10,.22),(.08,1.08),(.34,1.30),(.58,1.90),(1.0,1.96),(1.30,1.84),(1.70,1.50),(1.74,.95),(1.58,.42),(1.0,.20)]
def zz(y):
    q=[]
    for i,(a,b) in enumerate(hole):
        c,d=hole[(i+1)%len(hole)]
        if (a-y)*(c-y)<0:q.append(b+(d-b)*(y-a)/(c-a))
    return (min(q),max(q)) if len(q)>1 else None
n=19;bw=(y1)/n
for i in range(n):
    a,b=i*bw,(i+1)*bw;q=zz((a+b)/2);j=random.uniform(0,.012);k=lambda:random.uniform(-.07,.07)
    for z0,z1 in([(0,HT)] if not q else [(0,max(.04,q[0]+k())),(q[1]+k(),HT)]):
        o=box(-.05-j,0-j,a+.004,b-.004,z0,z1,planks,g,uW)
        if q:      # splintered ends
            for v in o.data.vertices:
                w=v.co+o.location
                if .03<w.z<HT-.01 and abs(w.z-(z1 if z0==0 else z0))<.001:v.co.z+=random.uniform(-.05,.05)
for y in(.02,.92,1.84):box(-.13,-.055,y,y+.07,0,HT,post,g)
box(-TW,0,y1,yN+TW,0,HT,woodd,g);cap(-TW,.0,-TW,yN+TW,HT,g)
if FULL:box(0,.12,0,yN,3.0,3.4,woodd,g);pa=mat('pa',(.50,.38,.26),.9);box(-TW,XB+.1,-TW,0,3.0,3.58,pa,g);box(0,xE,yN,yN+TW,3.0,3.58,stone,g,uN);box(xE,xE+TW,0,yN,3.0,3.58,pa,g);box(-TW,0,0,yN,3.0,3.58,woodd,g)
if FULL:box(-1,6,-4.5,-4.45,-.1,3.2,mat('bedroom',(.42,.22,.10),.9),g);box(-1,6,-4.5,-TW,-.12,-.1,mat('carpet',(.20,.045,.03),.95),g);area((2.5,-2.5,3.1),(2.5,-2.5,0),1.5,40,(1,.7,.4))
if FULL:box(-1.6,-1.55,-.5,3,0,3,mat('hall',(.45,.33,.14),.9),g);box(-1.6,0,-.5,3,-.05,-.02,wood,g)
zt=r['zr']-.14 if FULL else 2.40
for a,b in((y1,y2),(y2,yN)):
    box(0,.05,a+.03,b-.03,.02,zt,steel,g,((0,y1,0),(0,1,0),Z,4.6,2.72));s=(b-a)
    for i in range(24):z=.09+i*(zt-.1)/24;box(.05,.066,a+.05,b-.05,z,z+.022,mat('slat',(.075,.095,.12),.45,.5),g)
    for y in(a+.0,b-.06):box(0,.085,y,y+.06,0,zt,red,g)
    for z in(.32,1.12,1.92):box(.05,.078,a+.06,b-.06,z,z+.07,red,g)
box(0,.10,y1,yN,zt,zt+.16,red,g)
for i in range(16):      # splinters on the floor under the rotate
    y=random.uniform(.05,1.9);x=random.uniform(.03,.85);o=box(-.17,.17,-.014,.014,0,.014,raw,g);o.location=(x,y,.02+i*.001);o.rotation_euler=(0,random.uniform(-.05,.05),random.uniform(0,3.1))
# north wall with its two barred windows (they do not open)
g='N';box(0,xE+TW,yN,yN+TW,0,HT,north,g,uN);cap(0,xE+TW,yN,yN+TW,HT,g);box(0,xE,yN-.02,yN,0,.11,skirt,g)
for a,b in((r['a0'],r['a1']),(r['b0'],r['b1'])):
    z0,z1=r['wz0'],r['wz1'];z1=min(z1,HT-.04)
    for q in((a,a+.15,z0,z1),(b-.15,b,z0,z1),(a-.012,b+.012,z1-.14,z1+.008),(a-.03,b+.03,z0-.01,z0+.09)):w_=.07+.004*(q[1]-q[0]>.5);box(q[0],q[1],yN-w_,yN+.01,q[2],q[3],green,g,bev=.006)
    bar=mat('bar',(.22,.26,.29),.5)
    for i in range(1,4):x=a+.15+(b-a-.30)*i/4;box(x-.014,x+.014,yN-.035,yN-.01,z0+.09,z1-.14,bar,g)
    for i in range(1,4):z=z0+.09+(z1-z0-.23)*i/4;box(a+.15,b-.15,yN-.033,yN-.012,z-.012,z+.012,bar,g)
# east wall of the bay: the window they come through
g='E';w0,w1,e0=r['wy0'],r['wy1'],r['ez0'];e1=2.32;y0=r['ys1']
box(xE,xE+TW,y0-.45,yN+TW,0,e0 if FULL else LO,stone,g,uE);
if FULL:
    for a,b in((y0,w0),(w1,yN)):box(xE,xE+TW,a,b,e0,3,stone,g,uE)
    box(xE,xE+TW,w0,w1,e1,3,stone,g,uE);box(xE+.05,xE+.07,w0,w1,e0,e1,barri,g,((0,w1,e0),(0,-1,0),Z,w1-w0,1.6))
else:
    for a,b in((y0-.45,w0-.06),(w1+.06,yN+TW)):cap(xE,xE+TW,a,b,LO,g)
box(xE-.03,xE,y0,yN,0,.13,skirt,g)
for a in(w0,w1-.075):box(xE+.02,xE+.08,a,a+.075,e0,e1,yel,'win',bev=.006);[box(xE+.012,xE+.024,a+.028,a+.048,e0+.12+i*.21,e0+.14+i*.21,woodd,'win') for i in range(9)]
if not FULL:
    for a,b,c,d in((w0-.09,w0,e0-.03,e1+.09),(w1,w1+.09,e0-.03,e1+.09),(w0-.09,w1+.09,e1,e1+.09)):box(xE-.02,xE+TW+.03,a,b,c,d,mat('wf',(.10,.105,.095),.7),'win',bev=.01)
    box(xE-.02,xE+TW+.05,w0-.12,w1+.12,LO-.01,e0+.015,mat('wf'),'win',bev=.01)
    for i,(p,q) in enumerate(((.30,.62),(.0,.22))):    # what is left of the barricade, along the top
        o=box(xE+.04,xE+.06,w0+.07,w1-.07,e1-.02-(i+1)*.17,e1-.03-i*.17,board,'win')
# the wall end between the bay and the wardrobe, with its post
s0,s1,xs=r['ys0'],r['ys1'],r['xS'];g='stub';box(xs+.03,XB+.12 if 0 else xE,s0,s1,0,ST,warm,g,uSt);box(xs,xs+.04,s0,s1,0,ST,plas,g);box(xs-.09,xs+.0,r['yp0']-.02,r['yp1']-.0,0,ST,post,g,bev=.012);cap(xs-.0,xE,s0,s1,ST,g)
box(xs,xE,s0-.02,s0,0,.11,skirt,g)
# wardrobe along the east wall, five bays
g='ward';V=[s0,r['v1'],r['v2'],r['v3'],r['v4'],0.0];top=WH;zs=r['zsh']
box(XB-.03,XB,0,s0,0,top,woodd,g);box(xF,XB,0,s0,0,.06,wood,g)
for y in V:y=min(max(y,.03),s0-.03);box(xF,XB,y-.03,y+.03,0,top,wood,g,bev=.004)
def shelf(i,z,m=wood):
    if z<top:box(xF+.01,XB-.03,V[i+1]+.03,V[i]-.03,z-.018,z+.018,m,g)
for i in range(5):shelf(i,zs) if FULL else 0
for i,Q in((0,(.30,.55,.86,1.10)),(2,(.28,.56,.82,1.10)),(3,(.40,.80,1.06))):[shelf(i,z) for z in Q]
cl=lambda n,c:mat(n,c,.95)
def cloth(y,z1,ln,c,w=.32,g=g,x=None):   # a hanging dress: shoulders, waist, skirt
    x=x or (xF+XB)/2-.02;pr=[(-.06,z1),(.06,z1),(w*.5,z1-.06),(w*.56,z1-.30),(w*.34,z1-.32),(w*.30,z1-.50),(w*.52,z1-ln),(-w*.52,z1-ln),(-w*.30,z1-.50),(-w*.34,z1-.32),(-w*.56,z1-.30),(-w*.5,z1-.06)]
    n=len(pr);me=bpy.data.meshes.new('d');me.from_pydata([(s*.045,a,b) for s in(-1,1) for a,b in pr],[],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]);o=bpy.data.objects.new('d',me);o.location=(x,y,0);L(o);me.materials.append(cl(*c));k=o.modifiers.new('b','BEVEL');k.width=.02;k.segments=3;o.rotation_euler=(0,0,random.uniform(-.25,.25));return add(o,g)
def stack(i,z,cs,f=.5):
    yc=V[i+1]+(V[i]-V[i+1])*f
    for j,c in enumerate(cs):box(xF+.06,XB-.12,yc-.17+random.uniform(-.01,.01),yc+.17,z+.02+j*.042,z+.058+j*.042,cl(*c),g,bev=.015)
Wt,Pk,Gy,Cr=('cw',(.50,.47,.42)),('cp',(.42,.14,.12)),('cg',(.20,.20,.20)),('cc',(.42,.36,.26))
for y,c in((V[1]-.24,('d1',(.30,.31,.40))),(V[1]-.62,('d2',(.46,.44,.28)))):cloth(y,zs-.13 if FULL else 1.24,1.0,c)
box((xF+XB)/2-.03,(xF+XB)/2-.01,V[2]+.03,V[1]-.03,1.245,1.265,mat('rail',(.4,.4,.4),.3,.8),g)
cloth(V[4]-.45,1.25,1.08,('d3',(.44,.40,.31)),.42)
for z,cs,f in((1.10,(Wt,Pk,Wt),.70),(1.10,(Wt,Gy,Wt),.28),(.82,(Gy,Pk,Wt),.45)):stack(2,z,cs,f)
def shoe(y,z,c):
    for s in(-.055,.055):box(xF+.05,xF+.30,y+s-.036,y+s+.036,z+.02,z+.085,cl(*c),g,bev=.025)
for z,c in((.56-.28,('s1',(.16,.09,.06))),(.0+.06,('s2',(.44,.38,.30)))):[shoe(V[3]+.17+k*.27,z,c) for k in range(3)]
box(xF+.08,XB-.08,V[4]+.12,V[4]+.55,1.08,1.27,cl('bx',(.36,.22,.12)),g,bev=.01);box(xF+.08,XB-.1,V[4]+.12,V[4]+.48,.42,.66,cl('bx2',(.45,.42,.38)),g,bev=.01);box(xF+.06,XB-.1,V[4]+.52,V[4]+.80,.42,.68,cl('bx3',(.10,.12,.17)),g,bev=.01)
if FULL:
    for i in(0,2):
        for k in(0,1):z=zs+.05+k*.30;box(xF-.01,xF+.02,V[i+1]+.04,V[i]-.04,z,z+.28,wood,g,bev=.005);yc=(V[i]+V[i+1])/2;box(xF-.04,xF-.01,yc-.08,yc+.08,z+.12,z+.145,mat('hd',(.5,.48,.44),.4,.6),g)
    box(xF,XB,0,s0,2.9,2.95,wood,g)
    for i,cs in((0,('ca',(.35,.06,.06))),(3,('cb',(.22,.33,.20))),(4,('ce',(.30,.05,.05)))):[cloth(V[i+1]+.16+k*.19,2.75,.75,cs,.30) for k in range(4)] if i!=4 else shelf(4,2.1)
    [box(xF+.05,XB-.1,V[2]+.1,V[1]-.1,z-.01,z+.01,wood,g) for z in(1.95,2.4)]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.11,location=(xF+.2,V[2]+.42,zs+.07));o=bpy.context.object;o.scale=(1,1,.8);o.data.materials.append(cl('hat',(.45,.32,.18)));add(o,g);box(xF+.02,xF+.38,V[2]+.24,V[2]+.60,zs+.02,zs+.03,cl('hat',()),g)
    lp=mat('lamp',(1,.80,.50),e=2.2);bpy.ops.mesh.primitive_uv_sphere_add(radius=.17,location=(2.67,1.41,2.68));o=bpy.context.object;o.scale=(1,1,1.25);o.data.materials.append(lp);box(2.60,2.74,1.34,1.48,2.43,2.50,woodd,g);box(2.66,2.68,1.40,1.42,2.86,3.6,woodd,g)
    box(0,xF,0,yN,3.58,3.6,mat('ceil',(.35,.32,.28),.9),g);box(0,xE,s0,s1,3.25,3.58,post,g)
# ---------- gadgets, built round (0,0,0) and hung on an empty
dark=mat('dk',(.018,.020,.024),.4,.4);grey=mat('gy',(.16,.17,.17),.42,.55);lite=mat('lt',(.40,.39,.36),.5,.2);bulb=mat('bulb',(.05,.33,.80),.2,e=1.3);bars=mat('bars',(.55,.85,.95),.3,e=.45)
def emp(n,loc,rot,s):e=bpy.data.objects.new(n,None);L(e);e.location=loc;e.rotation_euler=rot;e.scale=(s,s,s);return e
def par(e,o):o.parent=e;return o
def sph(e,loc,rad,m,sc_=(1,1,1)):bpy.ops.mesh.primitive_uv_sphere_add(radius=rad,location=loc,segments=32,ring_count=16);o=bpy.context.object;o.scale=sc_;bpy.ops.object.shade_smooth();o.data.materials.append(m);return par(e,o)
def cyl(e,loc,rad,h,m,rot=(0,0,0)):bpy.ops.mesh.primitive_cylinder_add(radius=rad,depth=h,location=loc,rotation=rot,vertices=40);o=bpy.context.object;o.data.materials.append(m);k=o.modifiers.new('b','BEVEL');k.width=.008;k.segments=2;bpy.ops.object.shade_smooth();return par(e,o)
def ads(n,loc,rot,s):      # four pods on a cross, a turret head in the middle with its blue lens
    e=emp(n,loc,rot,s)
    for a in(45,135,225,315):
        x,y=.135*math.cos(math.radians(a)),.135*math.sin(math.radians(a));sph(e,(x,y,.055),.075,grey,(1,1,.8));cyl(e,(x,y,.045),.084,.045,dark)
        b=cyl(e,(x/2,y/2,.05),.022,.16,grey,(0,math.pi/2,math.radians(a)))
    cyl(e,(0,0,.06),.055,.10,dark);cyl(e,(0,0,.14),.042,.10,grey);sph(e,(0,0,.215),.055,dark);sph(e,(0,0,.250),.038,bulb);return e
def jam(n,loc,rot,s):      # the open slab: a pale plate in front, a dark back edge, four light rods standing on it
    e=emp(n,loc,rot,s);G='tmp'
    for a in((-.26,.26,-.16,.17,0,.035,dark),(-.20,.20,-.15,.03,.035,.055,lite),(-.24,.24,.05,.17,.035,.085,dark),(-.06,.06,-.075,-.055,.055,.062,dark)):o=box(*a,G,bev=.008);par(e,o)
    for i in range(4):o=box(-.011,.011,-.010,.010,0,.17,bars,G,bev=.003);o.location=(-.075+i*.05,.12,.165);o.rotation_euler=(0,.22,0);par(e,o)
    return e
def token(n,loc,s):        # his operator, as a standing piece
    e=emp(n,loc,(0,0,0),s);card=mat('card',(.55,.50,.42),.8);cyl(e,(0,0,.025),.24,.05,card);t_=emp('tilt',(0,.03,.04),(-.36,0,0),1);par(e,t_);o=box(-.40,.40,-.012,.012,.0,.82,card,'tmp',bev=.004);par(t_,o)
    m=mat('player',tex=TX+'player.png',alpha=True);p=box(-.38,.38,-.0150,-.0135,.03,.79,m,'tmp',((-.38,0,.03),(1,0,0),Z,.76,.76));par(t_,p);return e
if not FULL:
    IT={'ads1':(ads('ads1',(4.38,s0,.78),(math.pi/2,0,0),1.7),.90),       # on the wall end (seen at 20200.5, 20227)
        'ads2':(ads('ads2',(4.60,5.62,0),(0,0,.4),1.7),1.45),             # on the floor right of the window (seen at 20230)
        'ads3':(ads('ads3',(4.72,yN,2.02),(math.pi/2,0,0),1.75),2.00),     # the third: he says window; in the round it stood in Master Bedroom
        'jdoor':(jam('jdoor',(4.25,.40,0),(0,0,math.pi),1.75),3.84),       # 20195.. 20273, 14986
        'jwin':(jam('jwin',(4.80,6.38,0),(0,0,-math.pi/2),1.4),5.34),      # 20199.4, 20230, 14874
        'you':(token('you',(2.35,2.75,0),1.75),6.19)}
# ---------- light
w=bpy.data.worlds.new('w');sc.world=w;w.use_nodes=True;W=w.node_tree.nodes['Background'].inputs
cd=bpy.data.cameras.new('c');cam=bpy.data.objects.new('c',cd);L(cam);sc.camera=cam;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
def shot(p):sc.render.filepath=str(Path(p).resolve());bpy.ops.render.render(write_still=True)
if FULL:
    W[0].default_value=(.9,.85,.8,1);W[1].default_value=.25;area((2.6,1.6,3.2),(2.6,1.7,0),1.2,60,(1,.80,.55));area((2.4,5.6,3.2),(2.4,5.6,0),1.5,45,(.65,.85,1))
    x,y,z,yaw,pit,rol=J['cam'][A[1]];F=Vector((math.cos(pit)*math.cos(yaw),math.cos(pit)*math.sin(yaw),math.sin(pit)));R=Vector((math.sin(yaw),-math.cos(yaw),0));U=R.cross(F)
    X=R*math.cos(rol)-U*math.sin(rol);Y=R*math.sin(rol)+U*math.cos(rol);cam.matrix_world=Matrix(((X.x,Y.x,-F.x,x),(X.y,Y.y,-F.y,y),(X.z,Y.z,-F.z,z),(0,0,0,1)))
    cd.lens=J['f']/1920*36;cd.clip_start=.02;sc.render.resolution_x,sc.render.resolution_y=1920,1080;sc.render.resolution_percentage=60;shot(A[2]);sys.exit()
W[0].default_value=(.80,.86,1,1);W[1].default_value=.75;area((-3,-5,10),(2.7,3.4,0),2.2,1150,(1,.90,.76));area((9,1,8),(3,3.4,0),3,420,(1,.86,.70));area((3,10,7),(2.7,3.4,0),3,260,(.7,.84,1))
sc.render.resolution_x,sc.render.resolution_y=1300,800;AZ,EL,DS=-42,55,27.0
if A[0]=='still' and len(A)>3:AZ,EL,DS=map(float,A[3:6])
cd.lens=62;C=Vector((2.62,3.36,.62));eo=lambda x:1-(1-min(1,max(0,x)))**3
def settle(k,h):   # falls, touches, one small bounce
    if k<=0:return None
    if k<.62:q=k/.62;return h*(1-q*q)
    if k<1:q=(k-.62)/.38;return h*.055*4*q*(1-q)
    return 0
B={o:o.location.copy() for g,G in GR.items() if g!='tmp' for o in G};ORD={'floor':0,'W':.05,'N':.09,'S':.13,'stub':.16,'E':.17,'ward':.20,'door':.24,'win':.27}
IL={k:v[0].location.copy() for k,v in ({} if FULL else IT).items()}
def pose(tm):
    for g,G in GR.items():
        if g=='tmp':continue
        k=eo((tm-ORD[g])/.24);h=(1-k)*(.9 if g!='floor' else .35)
        for o in G:o.location=B[o]+Vector((0,0,h));o.hide_render=(tm<ORD[g] and g!='floor')
    for n,(e,at) in IT.items():
        z=settle((tm-at)/.34,1.5);hid=z is None
        for o in e.children_recursive:o.hide_render=hid
        e.location=IL[n]+Vector((0,0,z or 0))
    a=math.radians(AZ-2.5+5*tm/8.4);el=math.radians(EL);d=DS-.35*tm/8.4
    cam.location=C+Vector((math.cos(a)*math.cos(el),math.sin(a)*math.cos(el),math.sin(el)))*d;cam.rotation_euler=(C-cam.location).to_track_quat('-Z','Y').to_euler()
    q=cam.location-IT['you'][0].location;IT['you'][0].rotation_euler=(0,0,math.atan2(q.y,q.x)+math.pi/2-.10)
if A[0]=='still':pose(float(A[2]));shot(A[1])
else:
    O=Path(A[1]);O.mkdir(parents=True,exist_ok=True);f0,f1=(int(A[2]),int(A[3])) if len(A)>2 else (0,504)
    for i in range(f0,f1):
        p=O/f'f{i:04d}.png'
        if not p.exists():pose((i+.5)*1001/60000);shot(p)
