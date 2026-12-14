"""Build a reusable shelf, six product designs, cart and three shopper outfits."""
import bpy
import sys
from pathlib import Path
from mathutils import Euler
root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root/'tools'))
from parts import Part

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0
mat = bpy.data.materials.new('Market')
mat.use_nodes = True
nodes = mat.node_tree.nodes
color = nodes.new('ShaderNodeVertexColor')
color.layer_name = 'Palette'
mat.node_tree.links.new(color.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
dark, purple, white, gold, pink, aqua = '2c1c46','61409d','fff3d9','ffb62c','fa427a','49d8de'


def part(name,x=0,z=0):
    return Part(name,None,x,0,z)


def block(p,c,x,y,z,a,b,d,tilt=0):
    p.shape(c,x,y,z,a,b,d,.24,tilt,8,4)


rack = part('Rack')
block(rack,dark,0,.13,0,1.19,.13,2.73)
block(rack,purple,0,1.14,0,.075,1,2.71)
for side in [-1,1]:
    block(rack,purple,0,1.13,2.69*side,1.175,1.05,.06)
    for height in [.32,.99,1.66]:
        block(rack,white,side*.65,height,0,.58,.05,2.68)
        block(rack,dark,side*1.22,height+.04,0,.027,.07,2.67)
        for k in range(7):
            z = (k-3)*.76
            block(rack,gold if k%3==0 else white,side*1.25,height+.04,z,.013,.048,.154)
            block(rack,dark,side*1.264,height+.04,z,.003,.013,.078)
rack.finish(mat)

for i,c in enumerate(['a9ef25','ff922c','28d8fa','a76aff','ff438e','ffe238']):
    p = part('Product'+str(i),-2.5+i,4)
    s = p.shape
    if i==0:
        for x,z,col in [(-.115,.085,'fc4a50'),(.115,.085,'fc6147'),(0,-.115,c)]:
            s(col,x,.145,z,.143,.15,.143,n=8,rows=4)
            s('49a439',x+.032,.302,z,.083,.028,.043,1,-.52,6,4)
    elif i==1:
        s('c57630',0,.14,0,.235,.14,.23,.56)
        s(gold,0,.247,0,.239,.104,.234,.61)
        for x in [-.12,0,.12]:
            s('ffe294',x,.341,0,.031,.017,.14,n=6,rows=4)
        block(p,white,0,.156,.232,.19,.054,.012)
    else:
        if i in (2,4):
            block(p,c,0,.21,0,.209,.21,.17)
            block(p,white,0,.433,0,.21,.027,.178)
            if i==2:
                block(p,c,0,.473,0,.21,.03,.08)
        else:
            s(c,0,.182,0,.18,.184,.18,.73,n=10,rows=4)
            s(c,0,.34,0,.09,.091,.09,n=8,rows=4)
            s(pink if i==5 else white,0,.445,0,.091,.052,.091,.55,n=8,rows=4)
        block(p,dark,0,.214,.171,.15,.096,.022,-.12)
        s(white,0,.212,.199,.067,.067,.012,.48,.78,8,4)
        block(p,white,0,.076,.174,.106,.012,.01)
    p.finish(mat)

cart = part('Cart',4)
for d in [-1,1]:
    for z in [-.38,.38]:
        cart.shape(dark,d*.316,.119,z,.061,.119,.119,.77)
        cart.shape(white,d*.37,.119,z,.021,.051,.051)
    block(cart,aqua,d*.312,.27,0,.042,.042,.53)
    block(cart,dark,d*.312,.66,-.447,.034,.405,.035)
    block(cart,pink,d*.37,.93,0,.037,.039,.55)
    block(cart,pink,0,.93,d*.52,.38,.039,.037)
    for j in range(7):
        block(cart,aqua,d*.37,.708,(j-3)*.147,.019,.2,.023)
    for j in range(5):
        block(cart,aqua,(j-2)*.14,.708,d*.52,.022,.205,.018)
block(cart,dark,0,.489,0,.39,.048,.55)
block(cart,pink,0,1.076,-.46,.456,.05,.05)
cart.finish(mat)

for i,(shirt,skin,hair) in enumerate([(pink,'bd764d','432846'),(aqua,'f4bd91','563523'),(gold,'804631','241931')]):
    x = -3-i*1.5
    body = part('Shopper'+str(i),x)
    s = body.shape
    s(shirt,0,.94,0,.36,.412,.25,.66)
    s(white,0,.76,0,.362,.043,.251,.65)
    s(dark,0,1.23,0,.26,.096,.24,.67)
    s(skin,0,1.578,0,.423,.36,.35,.69,n=16)
    s(hair,0,1.69,-.158,.462,.376,.312,.79)
    for side in [-1,1]:
        s(skin,side*.423,1.54,0,.075,.096,.066)
        s(white,side*.148,1.59,.335,.094,.113,.031)
        s(dark,side*.148,1.59,.363,.049,.078,.021)
        s(hair,side*.15,1.731,.317,.085,.023,.02,.6,side*.15)
    s(skin,0,1.51,.349,.055,.044,.045)
    s(dark,0,1.425,.33,.067,.019,.016)
    if i==0:
        s(hair,0,1.872,0,.448,.197,.371)
        s(hair,0,2.08,-.155,.172,.162,.174)
        s(gold,0,1.992,-.155,.178,.032,.178)
    elif i==1:
        s(dark,0,1.894,0,.465,.19,.397,.68)
        s(shirt,0,1.83,0,.481,.07,.411,.47)
    else:
        for j in range(5):
            s(hair,(j-2)*.17,1.87-abs(j-2)*.036,.113,.165,.189,.207)
        s(white,0,1.844,-.033,.461,.043,.435)
    body.finish(mat)
    for side,tag in [(-1,'L'),(1,'R')]:
        arm = Part('Sleeve'+tag+str(i),None,x+side*.43,1.16,0)
        arm.shape(shirt,0,-.149,0,.136,.229,.145,.68)
        arm.shape(skin,0,-.407,0,.111,.132,.114,.75)
        arm.finish(mat)
        leg = Part('Shoe'+tag+str(i),None,x+side*.18,.55,0)
        leg.shape(dark,0,-.19,0,.144,.25,.148,.62)
        block(leg,shirt,0,-.422,.075,.165,.095,.245)
        block(leg,white,0,-.513,.075,.171,.037,.251)
        leg.finish(mat)

for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'art/market.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/'assets/market.glb'),export_vertex_color='ACTIVE')
