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
        # Long axis follows the shelf. Turn the cuts across the crown.
        s('b75921',0,.126,0,.314,.126,.186,.72)
        s('ef8824',0,.188,0,.323,.14,.195,.78,0,12,8)
        for x in [-.15,0,.15]:
            y = .327 if x==0 else .31
            start = len(p.vertices)
            s('a74419',0,y,0,.043,.019,.12,n=8,rows=4)
            s('ffeb9f',0,y+.009,0,.027,.018,.103,n=8,rows=4)
            for j in range(start,len(p.vertices)):
                u,h,v = p.vertices[j]
                p.vertices[j] = (x+.866*u-.5*h,.5*u+.866*h,v-1.5*h*h)
    else:
        if i==2:  # Folded milk carton
            block(p,c,0,.19,0,.204,.19,.165)
            block(p,white,0,.423,0,.204,.088,.136)
            block(p,purple,0,.513,0,.205,.023,.024)
            block(p,dark,0,.204,.165,.144,.117,.016,-.1)
            p.profile(white,[(.13,.036,.012,0,.19),(.175,.072,.02,0,.19),
                             (.215,.057,.017,0,.19),(.296,.005,.004,.015,.19)],10)
        elif i==3:  # Grape soda
            p.profile(c,[(0,.14,.14,0,0),(.04,.176,.176,0,0),
                         (.293,.176,.176,0,0),(.4,.078,.078,0,0),
                         (.46,.078,.078,0,0)],10)
            p.profile(aqua,[(.44,.096,.096,0,0),(.504,.096,.096,0,0)],10)
            p.profile(dark,[(.092,.18,.18,0,0),(.273,.18,.18,0,0)],10)
            for x,y in [(-.046,.214),(.046,.214),(0,.139)]:
                s('ea96ff',x,y,.179,.043,.043,.019,n=8,rows=4)
        elif i==4:  # Crimped chip bag
            block(p,c,0,.231,0,.214,.211,.146)
            for y in [.028,.439]:
                block(p,gold,0,y,0,.233,.028,.045)
            block(p,dark,0,.241,.14,.174,.111,.016,-.18)
            for x,y,t in [(-.04,.23,-.48),(.046,.249,.51)]:
                s(gold,x,y,.174,.051,.08,.014,1,t,8,4)
        else:  # Offset detergent spout and bubble motif
            p.profile(c,[(0,.176,.127,0,0),(.039,.21,.15,0,0),
                         (.295,.21,.15,0,0),(.419,.095,.089,-.09,0)],10)
            p.profile(pink,[(.41,.104,.095,-.09,0),(.517,.104,.095,-.09,0)],10)
            s(purple,0,.185,.149,.15,.116,.016,.68,.18,10,4)
            for x,y,r in [(-.039,.166,.059),(.055,.222,.036),(.077,.146,.02)]:
                s(aqua,x,y,.171,r,r,.013,n=8,rows=4)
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
for side in [-1,1]:
    block(cart,dark,side*.35,.99,-.46,.027,.088,.027)
    block(cart,gold,side*.32,1.076,-.46,.11,.054,.054)
cart.finish(mat)

# Low checkout modules sit along the south rail. The camera sees the belt
# from above, so the scanner, keypad and divider need distinct top faces.
counter = part('Checkout',7,4)
def till(c,x,y,z,w,h,d):
    block(counter,c,x,y,z,w,h,d)

till(purple,0,.45,0,1.98,.45,.57)
till(dark,0,.92,0,2.04,.09,.61)
till(white,0,1.015,0,2,.036,.58)
till('473961',-.74,1.06,0,1.14,.025,.45)
for side in [-1,1]:
    till(pink,-.74,1.09,side*.49,1.16,.046,.038)
    till(aqua,side*1.97,.53,0,.04,.33,.565)
for j in range(6):
    till('695989',-1.72+j*.36,1.087,0,.014,.006,.42)
till(gold,-1.14,1.128,0,.044,.046,.4)
till(dark,.77,1.067,0,.327,.032,.424)
till(aqua,.77,1.105,0,.268,.009,.347)
till(white,.77,1.117,0,.022,.006,.315)
till(dark,1.53,1.15,-.04,.338,.108,.394)
till('191635',1.53,1.282,-.23,.304,.028,.152)
for j in range(3):
    till(aqua,1.37+j*.16,1.316,-.23,.048,.009,.067)
    for k in range(2):
        till(gold if j==2 else white,1.37+j*.16,1.274,.035+k*.146,.062,.02,.051)
till(pink,0,.68,.57,1.94,.063,.018)
counter.finish(mat)

for i,(shirt,skin,hair) in enumerate([(pink,'bd764d','432846'),(aqua,'f4bd91','563523'),
                                     (gold,'804631','241931'),('a8e839','a56345','37204b'),
                                     ('7961e6','efae84','dbd5fa')]):
    x = -3-i*1.5
    body = part('Shopper'+str(i),x)
    s = body.shape
    s(shirt,0,.94,0,.36,.412,.25,.66)
    s(white,0,.76,0,.362,.043,.251,.65)
    s(dark,0,1.23,0,.26,.096,.24,.67)
    head = part('Look'+str(i),x)
    s = head.shape
    eyes, brows = [], []
    s(skin,0,1.578,0,.423,.36,.35,.69,n=16)
    s(hair,0,1.69,-.158,.462,.376,.312,.79)
    for side in [-1,1]:
        s(skin,side*.423,1.54,0,.075,.096,.066)
        start = len(head.vertices)
        s(white,side*.148,1.59,.335,.094,.113,.031)
        s(dark,side*.148,1.59,.363,.056,.078,.021)
        s(white,side*.148-.015,1.619,.384,.017,.021,.008,n=6,rows=4)
        eyes.extend(range(start,len(head.vertices)))
        start = len(head.vertices)
        s(hair,side*.15,1.731,.317,.085,.023,.02,.6,side*.15)
        brows.extend(range(start,len(head.vertices)))
    s(skin,0,1.51,.349,.055,.044,.045)
    start = len(head.vertices)
    s(dark,0,1.425,.341,.067,.019,.016,1,(i-1)*.17)
    mouth = range(start,len(head.vertices))
    if i==0:
        s(hair,0,1.872,0,.448,.197,.371)
        s(hair,0,2.08,-.155,.172,.162,.174)
        s(gold,0,1.992,-.155,.178,.032,.178)
        # Oversized bow, earrings and a diagonal satchel strap.
        for side in [-1,1]:
            s(aqua,side*.122,2.047,.045,.132,.104,.077,.63,side*.32)
            s(gold,side*.451,1.447,.041,.042,.062,.042)
        s(purple,0,2.047,.084,.067,.07,.061)
        block(body,dark,0,.995,.25,.035,.383,.02,-.76)
        block(body,purple,.179,.83,.26,.183,.125,.075,-.14)
        block(body,gold,.179,.84,.337,.045,.036,.01)
    elif i==1:
        s(dark,0,1.894,0,.465,.19,.397,.68)
        s(shirt,0,1.83,0,.481,.07,.411,.47)
        s(shirt,0,1.827,.35,.37,.045,.27,.68)
        s(gold,0,2.081,0,.062,.035,.062)
        for side in [-1,1]:
            s(purple,side*.452,1.607,0,.112,.18,.165,.74)
            s(gold,side*.547,1.607,0,.041,.102,.099)
        block(body,white,0,.976,.25,.025,.308,.014)
    elif i==2:
        for j in range(5):
            s(hair,(j-2)*.17,1.87-abs(j-2)*.036,.113,.165,.189,.207)
        s(white,0,1.844,-.033,.461,.043,.435)
        for side in [-1,1]:
            block(body,purple,side*.213,1.096,.195,.046,.218,.048,side*.16)
            block(head,dark,side*.15,1.598,.395,.134,.088,.022)
            block(head,aqua,side*.15,1.624,.42,.061,.012,.008,-.45)
        block(head,dark,0,1.612,.395,.052,.018,.021)
        block(body,purple,0,1.008,-.254,.306,.331,.137)
        block(body,aqua,0,.912,-.392,.233,.137,.046)
        block(body,gold,0,.985,-.441,.184,.014,.008)
    elif i==3:
        # Twin puffs and a varsity jacket.
        s(hair,0,1.865,-.044,.456,.21,.403)
        for side in [-1,1]:
            s(pink,side*.36,1.914,-.114,.137,.13,.14)
            s(hair,side*.47,1.992,-.151,.241,.221,.224,.82)
            s(gold,side*.455,1.448,.052,.042,.061,.045)
        block(body,dark,0,1.004,.249,.021,.279,.015)
        body.shape(pink,-.163,1.097,.235,.075,.076,.026,.55,.78)
        block(body,dark,0,.988,-.252,.133,.16,.022,.36)
        block(body,white,0,.988,-.277,.06,.083,.012,.36)
    else:
        # Silver bob, round glasses and a knitted scarf.
        s(hair,0,1.866,-.035,.48,.218,.416,.69)
        s(hair,-.12,1.82,.249,.312,.119,.149,.85,-.26)
        for side in [-1,1]:
            s(hair,side*.403,1.652,-.065,.109,.284,.244)
            s(dark,side*.15,1.59,.381,.137,.137,.024)
            s('cdfafb',side*.15,1.59,.403,.109,.109,.015)
            start = len(head.vertices)
            s(dark,side*.15,1.595,.421,.044,.069,.012)
            eyes.extend(range(start,len(head.vertices)))
        block(head,dark,0,1.61,.392,.045,.017,.017)
        body.shape('ff633d',0,1.267,0,.337,.108,.314,.64)
        block(body,'ff633d',.137,1.03,.265,.079,.246,.046,-.12)
        block(body,gold,.16,.854,.314,.079,.02,.013,-.12)
    # Pivot just above the collar. Keep expression keys on the head alone.
    head.vertices = [(u,v,h-1.35) for u,v,h in head.vertices]
    face = head.finish(mat)
    face.location.z = 1.35
    face.shape_key_add(name='Basis')
    notice = face.shape_key_add(name='Notice')
    blink = face.shape_key_add(name='Blink')
    for j in eyes:
        point = notice.data[j].co
        point.z = .24+(point.z-.24)*1.12
        point = blink.data[j].co
        point.z = .24+(point.z-.24)*.09
    for j in brows:
        notice.data[j].co.z += .044
        notice.data[j].co.y -= .025
    for j in mouth:
        point = notice.data[j].co
        point.x *= .8
        point.z = .075+(point.z-.075)*2.8
        point.y -= .014
    body.finish(mat)
    for side,tag in [(-1,'L'),(1,'R')]:
        arm = Part('Sleeve'+tag+str(i),None,x+side*.43,1.16,0)
        arm.shape(shirt,0,-.149,0,.136,.229,.145,.68)
        if i==3:
            block(arm,white,0,-.163,0,.138,.031,.146)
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
