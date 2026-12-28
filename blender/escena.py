"""Tomas realistas en Blender para cada libro (pip install bpy).
Uso: python3 escena.py LIBRO CAM ANCHO ALTO MUESTRAS FOTOGRAMAS SALIDA   (CAM: a = libro, b = detalle; fotogramas 0-120)
"""
import bpy, math, sys, random, time
from mathutils import Vector
A=sys.argv[1:]
import os
LIBRO,CAM=A[0],A[1]; RX,RY,SPP=int(A[2]),int(A[3]),int(A[4]); FR=[int(x) for x in A[5].split(',')]; OUT=A[6]; N=121
COVER=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'assets','cubiertas',LIBRO+'.jpg')
OSC=[(.34,(.016,.011,.008)),(.5,(.050,.032,.021)),(.68,(.105,.068,.044))]; NOG=[(.34,(.070,.038,.020)),(.5,(.20,.118,.064)),(.68,(.34,.215,.125))]
ROB=[(.34,(.17,.10,.052)),(.5,(.33,.215,.12)),(.68,(.47,.33,.20))]; CLA=[(.34,(.42,.33,.24)),(.5,(.60,.50,.39)),(.68,(.72,.63,.51))]; GRI=[(.34,(.060,.058,.055)),(.5,(.135,.13,.12)),(.68,(.23,.22,.20))]
# madera, luz principal (color, potencia), relleno frío, contra, hilo rojo, exposición
AMB=dict(nadie=(GRI,(1,.66,.36),34,2.4,1.0,.35),abras=(NOG,(1,.68,.40),30,1.8,.9,.15),mires=(GRI,(1,.78,.55),34,2.4,1.0,.35),creas=(ROB,(1,.74,.48),28,1.6,.9,.1),
 elijas=(GRI,(.62,1,.68),26,2.0,1.0,.35),leas=(ROB,(1,.78,.54),28,1.8,1.0,.1),hiper=(CLA,(1,.88,.74),22,3.4,2,.05),cuenta=(CLA,(1,.86,.70),22,3.4,2,.05),tequiero=(GRI,(1,.80,.64),22,4,1.6,.3),nosotros=(NOG,(1,.72,.45),34,2.6,1.6,.55))[LIBRO]
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; random.seed(4)
def mat(name,col=(.8,.8,.8),rough=.5,**k):
    m=bpy.data.materials.new(name); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
    return m,m.node_tree.nodes,m.node_tree.links,b
def smooth(o):
    for p in o.data.polygons: p.use_smooth=True
def bevel(o,w,s=3):
    m=o.modifiers.new('b','BEVEL'); m.width=w; m.segments=s; m.limit_method='ANGLE'
def mesh(name,v,f,m):
    me=bpy.data.meshes.new(name); me.from_pydata(v,[],f); me.update(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(m); return o
def ramp(n,l,fac,stops):
    r=n.new('ShaderNodeValToRGB'); e=r.color_ramp.elements
    while len(e)<len(stops): e.new(.5)
    for x,(p,c) in zip(e,stops): x.position=p; x.color=(*c,1)
    l.new(fac,r.inputs[0]); return r
def bump(n,l,b,h,st,d):
    q=n.new('ShaderNodeBump'); q.inputs['Strength'].default_value=st; q.inputs['Distance'].default_value=d; l.new(h,q.inputs['Height']); l.new(q.outputs[0],b.inputs['Normal'])
# ---- madera por tablas
wood,n,l,b=mat('wood',rough=.42); g=n.new('ShaderNodeTexCoord'); mp=n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(3.2,34,10)
oi=n.new('ShaderNodeObjectInfo'); ad=n.new('ShaderNodeVectorMath'); ad.operation='ADD'
sc=n.new('ShaderNodeVectorMath'); sc.operation='SCALE'; sc.inputs['Scale'].default_value=9; cb=n.new('ShaderNodeCombineXYZ')
for i in range(3): l.new(oi.outputs['Random'],cb.inputs[i])
l.new(cb.outputs[0],sc.inputs[0]); l.new(g.outputs['Object'],ad.inputs[0]); l.new(sc.outputs[0],ad.inputs[1]); l.new(ad.outputs[0],mp.inputs[0])
t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=3.2; t.inputs['Detail'].default_value=14; t.inputs['Roughness'].default_value=.68; t.inputs['Distortion'].default_value=.6; l.new(mp.outputs[0],t.inputs[0])
r=ramp(n,l,t.outputs[0],AMB[0]); l.new(r.outputs[0],b.inputs['Base Color'])
rr=ramp(n,l,t.outputs[0],[(.3,(.6,.6,.6)),(.7,(.36,.36,.36))]); l.new(rr.outputs[0],b.inputs['Roughness']); bump(n,l,b,t.outputs[0],.25,.002)
for i in range(-6,9):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(0,i*.121,-.0125)); o=bpy.context.object; o.scale=(1.8,.1195,.025); bpy.ops.object.transform_apply(location=False,rotation=False); o.data.materials.append(wood); bevel(o,.0016)
# ---- libro
cov,n,l,b=mat('cov',rough=.5); im=n.new('ShaderNodeTexImage'); im.image=bpy.data.images.load(COVER); l.new(im.outputs[0],b.inputs['Base Color']); b.inputs['Coat Weight'].default_value=.12; b.inputs['Coat Roughness'].default_value=.35
nz=n.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=900; bump(n,l,b,nz.outputs[0],.05,.0002)
paper,n,l,b=mat('paper',(.86,.82,.74),.85); w=n.new('ShaderNodeTexWave'); w.bands_direction='Z'; w.inputs['Scale'].default_value=420; w.inputs['Distortion'].default_value=.6; tc=n.new('ShaderNodeTexCoord'); l.new(tc.outputs['Object'],w.inputs[0]); bump(n,l,b,w.outputs[0],.5,.0004)
kraft=mat('kraft',{'nosotros':(.52,.33,.17),'cuenta':(.85,.80,.70),'hiper':(.85,.80,.72),'tequiero':(.8,.78,.74)}.get(LIBRO,(.012,.012,.013)),.55)[0]
B=bpy.data.objects.new('libro',None); S.collection.objects.link(B); Wd,Hd,T=(.20,.254,.0085) if LIBRO=='nosotros' else (.1524,.2286*(1 if LIBRO in('cuenta','tequiero','hiper') else 1.0667),.017)
bpy.ops.mesh.primitive_cube_add(size=1,location=(.0,0,T/2)); o=bpy.context.object; o.scale=(Wd-.0008,Hd-.0008,T-.0006); bpy.ops.object.transform_apply(location=False,rotation=False); o.data.materials.append(paper); o.parent=B
bpy.ops.mesh.primitive_cube_add(size=1,location=(-Wd/2,0,T/2)); o=bpy.context.object; o.scale=(.0006,Hd,T+.0002); bpy.ops.object.transform_apply(location=False,rotation=False); o.data.materials.append(kraft); o.parent=B
# tapa: ligera curva en la esquina
v=[];f=[];uv=[];K=40
for j in range(K+1):
    for i in range(K+1):
        u,vv=i/K,j/K; lift=(.006 if LIBRO=='nosotros' else .0035)*max(0,(u-.45)/.55)**2.4*(1-.55*vv)
        v.append((-Wd/2+u*Wd,-Hd/2+vv*Hd,T+.0002+lift)); uv.append((u,vv))
for j in range(K):
    for i in range(K): a=j*(K+1)+i; f.append((a,a+1,a+K+2,a+K+1))
o=mesh('tapa',v,f,cov); U=o.data.uv_layers.new()
for lp in o.data.loops: U.data[lp.index].uv=uv[lp.vertex_index]
smooth(o); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.00035; so.offset=-1; o.parent=B
B.rotation_euler=(0,0,math.radians(-7)); B.location=(-.005,0,0)
# ---- taza
def torno(prof,m,loc,seg=96):
    v=[];f=[];P=len(prof)
    for s in range(seg):
        a=2*math.pi*s/seg
        for r_,z in prof: v.append((r_*math.cos(a),r_*math.sin(a),z))
    for s in range(seg):
        for p in range(P-1): a=s*P+p; c=((s+1)%seg)*P+p; f.append((a,c,c+1,a+1))
    o=mesh('torno',v,f,m); o.location=loc; smooth(o); return o
def taza(loc,col,giro):
    c,n,l,b=mat('cer',col,.28,Coat_Weight=.5); q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=60; bump(n,l,b,q.outputs[0],.08,.001)
    o=torno([(0,.002),(.030,.002),(.034,.004),(.039,.012),(.041,.03),(.0415,.085),(.0410,.0885),(.0395,.0893),(.0380,.0885),(.0375,.085),(.037,.03),(.033,.012),(0,.009)],c,loc)
    cf=mat('cafe',(.030,.012,.005),.06,Coat_Weight=.4)[0]; d=torno([(0,.0745),(.030,.0745),(.0355,.0747),(.0374,.0757)],cf,loc)
    cu=bpy.data.curves.new('asa','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0052; cu.bevel_resolution=8; sp=cu.splines.new('BEZIER'); pts=[(.040,0,.074),(.066,0,.066),(.066,0,.036),(.039,0,.024)]; sp.bezier_points.add(3)
    for p,x in zip(sp.bezier_points,pts): p.co=x; p.handle_left_type=p.handle_right_type='AUTO'
    h=bpy.data.objects.new('asa',cu); S.collection.objects.link(h); cu.materials.append(c); h.location=loc; h.rotation_euler=(0,0,giro)
def manta(col):
    # ---- manta de punto
    wool,n,l,b=mat('wool',col,.95,Sheen_Weight=.6); tc=n.new('ShaderNodeTexCoord'); w=n.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=60; w.inputs['Distortion'].default_value=2.5; w.inputs['Detail Scale'].default_value=6; l.new(tc.outputs['UV'],w.inputs[0]); w2=n.new('ShaderNodeTexWave'); w2.bands_direction='Y'; w2.inputs['Scale'].default_value=60; w2.inputs['Distortion'].default_value=2; l.new(tc.outputs['UV'],w2.inputs[0]); mu=n.new('ShaderNodeMath'); mu.operation='MULTIPLY'; l.new(w.outputs[1],mu.inputs[0]); l.new(w2.outputs[1],mu.inputs[1]); q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=500; bump(n,l,b,q.outputs[0],.6,.0008)
    from mathutils import noise
    v=[];f=[];uv=[];K=420
    for j in range(K+1):
        for i in range(K+1):
            a_,b_=i/K,j/K; x=-.60+.44*a_; y=-.06+.62*b_
            pl=noise.noise(Vector((x*9+y*7,y*1.6-x*1.2,3))); pl2=noise.noise(Vector((x*20+y*14,y*4,8)))
            ed=min(1,(1-a_)*6,b_*6); h=.007+(.020*max(0,.45+pl)**1.3+.007*(.5+pl2))*max(0,ed)
            cu_=a_*62; fi=b_*88; st=abs(math.sin(math.pi*cu_))**.6*(.55+.45*abs(math.sin(math.pi*(fi+.5*abs((cu_%1)-.5)*2))))
            v.append((x+.035*math.sin(y*8)+.03*noise.noise(Vector((y*8,1,0))),y+.03*noise.noise(Vector((x*7,5,0))),h+.0032*st)); uv.append((a_,b_))
    for j in range(K):
        for i in range(K): a=j*(K+1)+i; f.append((a,a+1,a+K+2,a+K+1))
    o=mesh('manta',v,f,wool); U=o.data.uv_layers.new()
    for lp in o.data.loops: U.data[lp.index].uv=uv[lp.vertex_index]
    smooth(o); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.004

# ---- utilería
def caja(sx,sy,sz,loc,m,giro=0,bv=.0008,P=None):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.scale=(sx,sy,sz); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.location=(loc[0],loc[1],loc[2]+sz/2); o.rotation_euler=(0,0,giro); o.data.materials.append(m); bevel(o,bv,3); smooth(o)
    if P: o.parent=P
    return o
def cilv(r_,h,loc,m,seg=64,P=None,bv=.0004):
    bpy.ops.mesh.primitive_cylinder_add(vertices=seg,radius=r_,depth=h,location=(loc[0],loc[1],loc[2]+h/2)); o=bpy.context.object; o.data.materials.append(m); bevel(o,bv,2)
    if seg>12: smooth(o)
    if P: o.parent=P
    return o
def grupo(loc,giro=0):
    P=bpy.data.objects.new('g',None); S.collection.objects.link(P); P.location=loc[:3]; P.rotation_euler=(0,0,giro); return P
def tubo(pts,rad,m,P=None,ciclo=False):
    cu=bpy.data.curves.new('h','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rad; cu.bevel_resolution=4; cu.resolution_u=24; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1); sp.use_cyclic_u=ciclo
    for p,x in zip(sp.bezier_points,pts): p.co=x; p.handle_left_type=p.handle_right_type='AUTO'
    o=bpy.data.objects.new('h',cu); S.collection.objects.link(o); cu.materials.append(m)
    if P: o.parent=P
def hilo():
    red=mat('hilo',(.42,.008,.012),.75,Sheen_Weight=.4)[0]; z=.0009
    tubo([(.40,.06,z),(.27,.02,z),(.20,-.07,z),(.145,-.11,z),(.175,-.17,z),(.09,-.185,z),(.02,-.165,z),(-.06,-.21,z),(-.16,-.175,z),(-.30,-.23,z)],.0008,red)
blk=mat('boli',(.02,.02,.022),.25,Coat_Weight=.6)[0]; gold=mat('oro',(.80,.56,.27),.25,Metallic=1)[0]; acero=mat('acero',(.55,.55,.56),.32,Metallic=1)[0]; laton=mat('laton',(.42,.29,.13),.42,Metallic=1)[0]; hierro=mat('hierro',(.10,.095,.09),.5,Metallic=1)[0]; goma=mat('goma',(.015,.015,.016),.6)[0]
def cil(r1,r2,L,x,m,P,seg=48):
    bpy.ops.mesh.primitive_cone_add(vertices=seg,radius1=r1,radius2=r2,depth=L,location=(x,0,0),rotation=(0,math.pi/2,0)); o=bpy.context.object; o.data.materials.append(m)
    if seg>12: smooth(o)
    bevel(o,.0003,2); o.parent=P
def boli(loc,g):
    P=grupo((*loc,.0051),math.radians(g)); cil(.0048,.0048,.085,-.02,blk,P); cil(.0051,.0051,.004,.0245,gold,P); cil(.0048,.0044,.035,.044,blk,P); cil(.0044,.0012,.014,.0685,gold,P); cil(.0044,.0048,.004,-.0645,gold,P)
def lapiz(loc,g,col=(.62,.36,.03)):
    P=grupo((*loc,.0037),math.radians(g)); cil(.0037,.0037,.13,-.02,mat('lap',col,.35,Coat_Weight=.4)[0],P,6); cil(.0036,.0008,.015,.0525,mat('mad',(.60,.42,.25),.8)[0],P); cil(.0009,.0002,.003,.061,goma,P); cil(.0038,.0038,.010,-.09,laton,P); cil(.0036,.0034,.008,-.099,mat('gom',(.55,.20,.18),.8)[0],P)
def papel(w,h,loc,g,col,rayas=None,ali=.004,imgn=None):
    """Hoja con una curva suave."""
    m,n,l,b=mat('hoja_p',col,.85); K=24; v=[];f=[];uv=[]
    for j in range(K+1):
        for i in range(K+1):
            u,q=i/K,j/K; v.append(((u-.5)*w,(q-.5)*h,.0005+ali*(max(0,(u-.55)/.45)**2*(1-q)+.5*max(0,(q-.7)/.3)**2*(1-u)))); uv.append((u,q))
    for j in range(K):
        for i in range(K): a=j*(K+1)+i; f.append((a,a+1,a+K+2,a+K+1))
    o=mesh('hoja_p',v,f,m); U=o.data.uv_layers.new()
    for lp in o.data.loops: U.data[lp.index].uv=uv[lp.vertex_index]
    smooth(o); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.00025; o.location=loc; o.rotation_euler=(0,0,math.radians(g))
    if rayas:
        tc=n.new('ShaderNodeTexCoord'); w_=n.new('ShaderNodeTexWave'); w_.bands_direction='Y'; w_.inputs['Scale'].default_value=rayas; l.new(tc.outputs['UV'],w_.inputs[0]); r_=ramp(n,l,w_.outputs[1],[(.0,(.38,.45,.58)),(.03,col),(1,col)]); l.new(r_.outputs[0],b.inputs['Base Color'])
    if imgn:
        im=n.new('ShaderNodeTexImage'); im.image=imgn; l.new(im.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.25
    return o
def sobre(loc,g,col,sello=(.35,.01,.012),z=0):
    P=grupo((loc[0],loc[1],z),math.radians(g)); m,n,l,b=mat('sob',col,.8); q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=400; bump(n,l,b,q.outputs[0],.15,.0004)
    caja(.17,.115,.0022,(0,0,0),m,0,.0006,P); m2=mat('sob2',tuple(c*.90 for c in col),.8)[0]
    o=mesh('solapa',[(-.084,.0565,.0024),(.084,.0565,.0024),(.010,-.008,.0040),(-.010,-.008,.0040)],[(0,3,2,1)],m2); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=-.0014; so.offset=1; o.parent=P
    if sello:
        lc=mat('lacre',sello,.28,Coat_Weight=.6)[0]; o=cilv(.0125,.0028,(0,.002,.0036),lc,48,P,.001); o=cilv(.0085,.0008,(0,.002,.0060),lc,48,P,.0003)
def llave(loc,g,m=None,k=1.0):
    m=m or laton; P=grupo((*loc,.004*k),math.radians(g)); P.scale=(k,k,k); tubo([(.0,.012,0),(.012,0,0),(0,-.012,0),(-.012,0,0)],.0028,m,P,True); cil(.0030,.0030,.058,.041,m,P); cil(.0046,.0046,.004,.016,m,P)
    for x,L in((.058,.013),(.066,.010)): o=caja(.0050,L,.0034,(x,-L/2-.001,-.0017),m,0,.0004,P)
def vela(loc,h=.075):
    P=grupo((*loc,0)); cilv(.040,.005,(0,0,0),laton,64,P,.0015); cera=mat('cera',(.78,.70,.56),.45,Subsurface_Weight=.5,Subsurface_Scale=.02)[0]; cilv(.024,h,(0,0,.005),cera,64,P,.003); tubo([(0,0,h),(0,.001,h+.012)],.0008,goma,P)
    fm=bpy.data.materials.new('fl'); fm.use_nodes=True; nn=fm.node_tree.nodes; nn.clear(); e=nn.new('ShaderNodeEmission'); e.inputs[0].default_value=(1,.50,.14,1); e.inputs[1].default_value=34; ou=nn.new('ShaderNodeOutputMaterial'); fm.node_tree.links.new(e.outputs[0],ou.inputs[0])
    f_=torno([(0.0002,0),(.0040,.006),(.0050,.011),(.0030,.021),(.0002,.034)],fm,(0,0,h+.011),32); f_.parent=P; L=bpy.data.lights.new('v','POINT'); L.energy=.55; L.color=(1,.58,.25); L.shadow_soft_size=.006; o=bpy.data.objects.new('v',L); S.collection.objects.link(o); o.location=(loc[0],loc[1],h+.05)
def camara(loc,g):
    P=grupo((*loc,0),math.radians(g)); cu,n,l,b=mat('cuero',(.018,.017,.017),.6); q=n.new('ShaderNodeTexVoronoi'); q.inputs['Scale'].default_value=500; bump(n,l,b,q.outputs[0],.6,.0006)
    caja(.140,.048,.058,(0,0,.006),cu,0,.004,P); caja(.142,.050,.016,(0,0,.064),acero,0,.004,P); caja(.142,.050,.008,(0,0,0),acero,0,.002,P); caja(.046,.044,.018,(0,0,.078),acero,0,.006,P)
    cilv(.010,.009,(.050,0,.080),acero,48,P,.001); cilv(.012,.007,(-.050,0,.080),acero,48,P,.001); cilv(.004,.012,(.032,-.008,.080),acero,32,P)
    vid=mat('vidrio',(.012,.015,.030),.04,Coat_Weight=1.0)[0]
    for r_,L,y,mm in((.033,.012,-.030,acero),(.030,.022,-.046,goma),(.0315,.006,-.052,acero),(.027,.004,-.0585,goma)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=96,radius=r_,depth=L,location=(0,y,.040),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(mm); bevel(o,.0008,2); smooth(o); o.parent=P
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64,ring_count=32,radius=.030,location=(0,-.0395,.040)); o=bpy.context.object; o.scale=(.78,.72,.78); o.data.materials.append(vid); smooth(o); o.parent=P
def foto(loc,g,sem=0):
    import numpy as np
    W_,H_=256,300; y,x=np.mgrid[0:H_,0:W_]/256.; rg=np.random.default_rng(sem); c=.32+.30*np.exp(-((x-rg.uniform(.3,.7))**2+(y-.75)**2)*6); hz=rg.uniform(.42,.6); c=np.where(y<hz+.05*np.sin(x*7+sem),c*.35,c); c=c+rg.normal(0,.02,c.shape); mk=(x>.07)&(x<.93)&(y>.24)&(y<1.10); a=np.ones((H_,W_,4),np.float32); a[...,0]=np.where(mk,c*1.05,.86); a[...,1]=np.where(mk,c*.95,.83); a[...,2]=np.where(mk,c*.80,.77)
    im=bpy.data.images.new('f',W_,H_); im.pixels.foreach_set(a.ravel()); im.update(); papel(.088,.103,loc,g,(.8,.8,.8),None,.003,im)
def cuaderno(loc,g,col=(.05,.045,.04)):
    P=grupo((loc[0],loc[1],0),math.radians(g)); hojas=mat('hj',(.72,.66,.54),.85)[0]; tp=mat('tp',col,.6)[0]; caja(.150,.210,.002,(0,0,0),tp,0,.0006,P); caja(.144,.204,.010,(.001,0,.002),hojas,0,.001,P); caja(.150,.210,.002,(0,0,.012),tp,0,.0006,P); tubo([(.052,.1052,.0145),(.052,0,.0148),(.052,-.1052,.0145)],.0014,mat('gom2',(.25,.02,.02),.6)[0],P)
def libros(loc,g,cols):
    z=0
    for k,c in enumerate(cols):
        hh=[.028,.036,.024,.032][k%4]; P=grupo((loc[0]+.006*(-1)**k,loc[1]+.004*k,z),math.radians(g+[0,5,-4,7][k%4])); tp,n,l,b=mat('lom',c,.65); q=n.new('ShaderNodeTexNoise'); q.inputs['Scale'].default_value=300; bump(n,l,b,q.outputs[0],.3,.0008)
        caja(.215,.150,.0028,(0,0,0),tp,0,.0008,P); caja(.206,.143,hh-.0056,(0,.002,.0028),paper,0,.0008,P); caja(.215,.150,.0028,(0,0,hh-.0028),tp,0,.0008,P); caja(.215,.0035,hh,(0,-.0745,0),tp,0,.0014,P)
        for x in(-.075,.075): caja(.004,.0008,hh*.96,(x,-.0766,hh*.02),laton,0,.0002,P)
        z+=hh
def planta(loc,k=1.0):
    ba=mat('barro',(.50,.24,.14),.75)[0]; o=torno([(0,0),(.034,0),(.042,.062),(.046,.062),(.046,.074),(.040,.074),(.039,.064),(0,.062)],ba,(*loc,0)); hj=mat('hj2',(.055,.16,.055),.45,Coat_Weight=.2)[0]
    for i in range(26):
        a=i*2.4; el=.35+1.0*((i*7)%10)/10; L=.075+.03*((i*3)%5)/5; v=[];f=[]; K=8
        for j in range(K+1):
            t_=j/K; w=.019*math.sin(math.pi*min(1,t_*.93+.05))**.8; rr=t_*L*math.cos(el*(1-.5*t_)); z_=.070+.05*((i*3)%4)/4+t_*L*math.sin(el)-.045*t_**2.4
            for s_ in(-1,0,1): v.append((loc[0]+rr*math.cos(a)-s_*w*math.sin(a),loc[1]+rr*math.sin(a)+s_*w*math.cos(a),z_-(.003 if s_==0 else 0)))
        for j in range(K):
            for q in(0,1): c=j*3+q; f.append((c,c+1,c+4,c+3))
        o=mesh('h',v,f,hj); smooth(o)
def movil(loc,g,luz=None):
    P=grupo((*loc,0),math.radians(g)); caja(.072,.150,.0082,(0,0,0),mat('mv',(.035,.037,.042),.3,Metallic=.8)[0],0,.0035,P)
    if luz:
        p_=bpy.data.materials.new('pt'); p_.use_nodes=True; b=p_.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(.01,.01,.01,1); b.inputs['Roughness'].default_value=.12; b.inputs['Specular IOR Level'].default_value=.25; b.inputs['Emission Color'].default_value=(*luz,1); b.inputs['Emission Strength'].default_value=1.3; caja(.067,.144,.0006,(0,0,.0080),p_,0,.0002,P)
        bb=[(-.012,.040,.030),(.010,.024,.036),(-.008,.008,.038),(.014,-.008,.028)]
        for k,(x,y,w) in enumerate(bb): e=bpy.data.materials.new('bb'); e.use_nodes=True; q=e.node_tree.nodes['Principled BSDF']; c=(.30,.62,.42) if k%2 else (.55,.55,.55); q.inputs['Base Color'].default_value=(0,0,0,1); q.inputs['Emission Color'].default_value=(*c,1); q.inputs['Emission Strength'].default_value=1.0; caja(w,.011,.0003,(x,y,.0087),e,0,.0001,P)
    else:
        caja(.030,.032,.0022,(-.016,.054,.0080),mat('cm',(.02,.02,.022),.2,Coat_Weight=1.)[0],0,.001,P)
        for x,y in((-.022,.061),(-.022,.047),(-.009,.054)): cilv(.0052,.0014,(x,y,.0100),goma,32,P)
def calculadora(loc,g):
    P=grupo((*loc,0),math.radians(g)); caja(.078,.130,.012,(0,0,0),mat('cal',(.12,.13,.15),.45)[0],0,.003,P); caja(.064,.022,.0008,(0,.046,.0118),mat('lcd',(.35,.42,.33),.15,Coat_Weight=.8)[0],0,.0003,P)
    k1=mat('k1',(.55,.53,.48),.5)[0]; k2=mat('k2',(.70,.42,.05),.5)[0]
    for i in range(4):
        for j in range(5): caja(.0125,.0115,.0040,(-.0245+i*.0163,.018-j*.0165,.0115),k2 if i==3 else k1,0,.0012,P)
def moneda(loc,r_=.0116,z=0,m=None): cilv(r_,.0021,(*loc,z),m or gold,64,None,.0003)
def tuerca(loc,g,k=1):
    v=[];f=[]
    for z_ in(0,.006*k):
        for i in range(6): a=math.radians(60*i+g); v.append((.0095*k*math.cos(a),.0095*k*math.sin(a),z_))
        for i in range(24): a=math.radians(15*i); v.append((.0052*k*math.cos(a),.0052*k*math.sin(a),z_))
    for i in range(6):
        f.append((i,(i+1)%6,30+(i+1)%6,30+i))
        for zf in(0,30):
            for q in range(4): f.append((zf+i,zf+6+(i*4+q)%24,zf+6+(i*4+q+1)%24))
            f.append((zf+i,zf+6+(i*4+4)%24,zf+(i+1)%6))
    for i in range(24): f.append((6+i,36+i,36+(i+1)%24,6+(i+1)%24))
    o=mesh('tu',v,f,acero); bpy.context.view_layer.objects.active=o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(); bpy.ops.object.mode_set(mode='OBJECT'); o.location=(*loc,0)
def inglesa(loc,g):
    P=grupo((*loc,0),math.radians(g)); caja(.135,.013,.0055,(0,0,.001),acero,0,.002,P); 
    for sx,rr in((-1,.0155),(1,.0135)):
        cx=sx*.072; pts=[]
        for i in range(25): a=math.radians(38+i*(284/24)); pts.append((cx+sx*-1*rr*math.cos(a)*-1*-1 if False else cx+sx*rr*math.cos(a),rr*math.sin(a)*1.0,.0038))
        tubo(pts,.0042,acero,P)
def dado(loc,g,c=.018):
    P=grupo((*loc,0),math.radians(g)); caja(c,c,c,(0,0,0),mat('dd',(.50,.012,.015),.2,Coat_Weight=.6)[0],0,.0022,P); w=mat('pp',(.85,.83,.78),.4)[0]
    for x,y in((-1,-1),(1,1),(-1,1),(1,-1),(0,0)): cilv(.0016,.0003,(x*.0045,y*.0045,c-.0001),w,24,P,.00005)
    for x,z_ in((-1,-1),(1,1)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24,radius=.0016,depth=.0004,location=(x*.0045,-c/2,c/2+z_*.0045),rotation=(math.pi/2,0,0)); o=bpy.context.object; o.data.materials.append(w); o.parent=P
CRE,ROS,BLA,VER,NEG=(.80,.74,.64),(.70,.42,.38),(.78,.77,.74),(.12,.20,.17),(.035,.036,.040); KRA=(.50,.34,.19)
if LIBRO=='nosotros': taza((.155,.155,0),CRE,-.6); taza((.045,.235,0),ROS,.5); manta((.62,.33,.30)); hilo(); boli((.158,-.03),68)
if LIBRO=='nadie': cuaderno((.165,.13,0),12); lapiz((.150,-.02),74); inglesa((-.155,.12),70); tuerca((-.125,-.035),10,1.2); tuerca((-.150,-.010),35); tuerca((.125,-.115),20); taza((.03,.235,0),NEG,.7); llave((-.10,-.150),-25,acero,.8)
if LIBRO=='abras': vela((.150,.165)); vela((.085,.235),.05); sobre((-.150,.175),28,KRA); llave((.130,-.045),70,laton,1.25); hilo()
if LIBRO=='mires': camara((.105,.215),-14); foto((-.140,.150,0),14,1); foto((-.165,.055,.0006),-12,2); foto((.150,.045,0),-9,3); foto((.140,-.090,0),11,4)
if LIBRO=='creas': sobre((.150,.150),-16,(.74,.66,.52)); sobre((.165,.090),9,(.68,.60,.46),None,.0045); papel(.15,.20,(-.155,.120,0),12,(.78,.70,.54),14); boli((.135,-.070),62); taza((-.02,.245,0),CRE,.3)
if LIBRO=='elijas': sobre((.160,.170),-14,(.42,.02,.025),(.75,.6,.3),.0042); sobre((.045,.225),6,BLA); sobre((-.150,.170),20,(.05,.05,.055),(.42,.02,.02)); dado((.128,-.030),22); dado((.150,-.075),58); moneda((-.118,-.060)); moneda((.115,-.130),.013,0,acero)
if LIBRO=='leas': libros((.110,.235),-8,[(.16,.035,.03),(.05,.09,.08),(.26,.17,.08),(.06,.055,.11)]); papel(.125,.075,(-.140,.130,0),16,(.78,.70,.54),9); lapiz((.135,.000),70,(.35,.03,.03)); taza((-.09,.245,0),VER,.5)
if LIBRO=='hiper': planta((.140,.190)); movil((-.140,.120),16); taza((.005,.235,0),(.62,.30,.18),.6); lapiz((.128,-.030),72,(.10,.20,.18)); manta((.72,.66,.56)) if CAM=='b' else None
if LIBRO=='cuenta': papel(.165,.165,(-.135,.150,.0),12,(.85,.84,.80),None,.006); lapiz((-.130,.130),35); calculadora((.150,.135),-12); taza((.030,.225,0),(.14,.20,.32),.5); [moneda((.118+.026*i,-.045-.022*(i%2)),.0116+.001*(i%2),0,gold if i%2 else laton) for i in range(3)]; [moneda((.118,-.045),.0116,.0021*k) for k in range(1,4)]
if LIBRO=='tequiero': movil((.140,.095),-14,(.030,.045,.050)); taza((-.030,.220,0),BLA,.6); llave((-.125,.030),60,acero,.9); boli((.130,-.075),66); sobre((-.150,.150),24,(.72,.69,.63),None)
# ---- luces: ventana cálida con celosía + lámpara
wo=bpy.data.worlds.new('w'); S.world=wo; wo.use_nodes=True; wo.node_tree.nodes['Background'].inputs[0].default_value=(.55,.62,.75,1); wo.node_tree.nodes['Background'].inputs[1].default_value=.16
def area(loc,tgt,size,pw,col,sy=None):
    L=bpy.data.lights.new('a','AREA'); L.energy=pw; L.color=col; L.size=size
    if sy: L.shape='RECTANGLE'; L.size_y=sy
    o=bpy.data.objects.new('a',L); S.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
area((-1.1,1.0,.95),(0,0,0),.05,AMB[2],AMB[1]); area((.9,.5,1.0),(0,0,0),.9,AMB[3],(.78,.87,1)); area((0,-1,1.3),(0,0,0),1.2,AMB[4],(1,.90,.80))
# pared del fondo y luces desenfocadas
pr=mat('pared',tuple(.25*c for c in (AMB[1])) if LIBRO in('hiper','cuenta','nosotros') else tuple(.035*c for c in AMB[1]),.9)[0]; mesh('pared',[(-4,2.6,-1),(4,2.6,-1),(4,2.6,3),(-4,2.6,3)],[(0,1,2,3)],pr); mesh('suelo',[(-4,-3,-.7),(4,-3,-.7),(4,2.6,-.7),(-4,2.6,-.7)],[(0,1,2,3)],pr)
bk=bpy.data.materials.new('bk'); bk.use_nodes=True; q=bk.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value=(0,0,0,1); q.inputs['Emission Color'].default_value=(*AMB[1],1); q.inputs['Emission Strength'].default_value=14 if LIBRO not in('hiper','cuenta') else 5
for k in range(16):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=.010+.008*random.random(),location=(random.uniform(-1.3,1.5),2.3+.2*random.random(),random.uniform(-.55,.55))); bpy.context.object.data.materials.append(bk)
# hojas de planta: sombra suave
leaf=mat('hoja',(.05,.12,.04),.6)[0]
for k in range(16):
    a=random.uniform(0,6.28); c=Vector((-.50+random.uniform(-.20,.20),.42+random.uniform(-.20,.20),.46+random.uniform(-.05,.05))); u=Vector((math.cos(a),math.sin(a),random.uniform(-.3,.3)))*.10; w_=Vector((-math.sin(a),math.cos(a),.2))*.022
    mesh('hoja',[c-u,c-u*.3+w_,c+u*.4+w_*.8,c+u,c+u*.4-w_*.8,c-u*.3-w_],[(0,1,2,3,4,5)],leaf)
# ---- cámara: travelling con foco en el título
cam=bpy.data.cameras.new('c'); cam.lens=50; cam.sensor_fit='VERTICAL'; cam.sensor_height=36; C=bpy.data.objects.new('c',cam); S.collection.objects.link(C); S.camera=C
cam.dof.use_dof=True; cam.dof.aperture_fstop=5.0; cam.dof.aperture_blades=9
S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_adaptive_sampling=True; S.cycles.adaptive_threshold=.03; S.cycles.use_denoising=True; S.cycles.denoiser='OPENIMAGEDENOISE'; S.cycles.max_bounces=6; S.cycles.caustics_reflective=S.cycles.caustics_refractive=False; S.cycles.sample_clamp_indirect=4
S.render.use_persistent_data=True; S.render.resolution_x=RX; S.render.resolution_y=RY; S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=AMB[5]
V_=Vector
if CAM=='a': POS=(V_((.085,-.42,.42)),V_((.01,-.27,.55)),V_((.022,.045,0)),V_((.008,.040,0))); FOCO=V_((0,.03,T)); cam.dof.aperture_fstop=5.0
else: POS=(V_((-.19,-.25,.185)),V_((-.08,-.29,.205)),V_((.040,.12,.012)),V_((.045,.125,.012))); FOCO=V_((.09,.12,.02)); cam.dof.aperture_fstop=2.8; cam.lens=42
def pose(fr):
    e=fr/(N-1); p0,p1,t0,t1=POS
    C.location=p0.lerp(p1,e); tg=t0.lerp(t1,e); d=tg-C.location; C.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
    f0=FOCO; cam.dof.focus_distance=(f0-C.location).dot(d.normalized())
for fr in FR:
    t0=time.time(); pose(fr); S.frame_set(fr); S.render.filepath=f'{OUT}{fr:04d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME',fr,round(time.time()-t0,1),flush=True)
