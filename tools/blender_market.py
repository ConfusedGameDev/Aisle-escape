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

# Clerks and customers share a 1.698 eye line, .827 hip pivot and ink shapes.
from parts import detail, face_profile, face_ribbon, ink_eye
from math import sin, cos, tau
ink, denim, snow = '241930','332942','fff9f3'
styles = [
    (pink,'bd764d','432846',aqua,'bc57d8'),
    (aqua,'f4bd91','563523',gold,'12afaf'),
    (gold,'804631','241931',purple,'e18c31'),
    ('a8e839','a56345','37204b',pink,'9be93d'),
    ('7961e6','efae84','dbd5fa','ff633d','7f57d9')]
for i,(shirt,skin,hair,accent,iris) in enumerate(styles):
    x = -3-i*1.5
    w = [1,1.06,1.14,.97,1.04][i]
    body = part('Shopper'+str(i),x)
    # Ribbed hem, high collar, zip, and contrasting tape on the jacket.
    def band(color,y0,y1,a,b,depth):
        body.profile(color,[(y0,a*w,depth,0,0),(y1,b*w,depth,0,0)],12)
    band(ink,.738,.936,.27,.245,.194)
    band(shirt,.843,1.38,.267,.236,.186)
    band(shirt,1.38,1.45,.236,.125,.17)
    band(ink,.816,.868,.284,.278,.202)
    band(accent,.863,.89,.28,.277,.195)
    band(denim,1.407,1.526,.155,.126,.145)
    if i in (0,3):
        detail(body,ink,0,1.138,.188,.017,.26,.012)
        detail(body,white,0,1.315,.207,.02,.043,.009)
    for d in [-1,1]:
        detail(body,denim,d*.157,1.008,.155,.022,.084,.026,-d*.71)
        detail(body,accent,d*.163,1.34,.133,.035,.092,.04,d*.55)
    if i==3:
        detail(body,ink,-.113,1.248,.178,.068,.061,.017,.62)
        detail(body,accent,-.113,1.248,.196,.037,.034,.009,.62)
    if i==0:
        detail(body,ink,0,1.163,.193,.031,.343,.027,-.68)
        detail(body,ink,0,1.163,-.193,.031,.343,.027,-.68)
        detail(body,gold,.038,1.116,-.221,.048,.031,.009,-.68)
        block(body,purple,.152,.968,.192,.164,.107,.069,-.12)
        block(body,gold,.152,.968,.263,.04,.03,.012)
    elif i==1:
        detail(body,denim,0,1.358,-.105,.272,.129,.191,0,.76)
        detail(body,aqua,0,1.397,-.16,.224,.081,.143,0,.72)
        for d in [-1,1]:
            detail(body,snow,d*.092,1.065,-.184,.107,.022,.015,-d*.48)
        for d in [-1,1]:
            detail(body,white,d*.068,1.306,.193,.012,.096,.013,-d*.14)
        block(body,'248caf',0,1.018,.18,.17,.076,.031)
    elif i==2:
        band(denim,1.106,1.246,.265,.257,.194)
        band(snow,1.162,1.193,.269,.267,.2)
        for d in [-1,1]:
            detail(body,purple,d*.175,1.274,.155,.035,.175,.035,d*.12)
        block(body,purple,0,1.165,-.209,.25,.28,.113)
        block(body,aqua,0,1.062,-.31,.202,.11,.045)
        block(body,gold,0,1.12,-.36,.162,.012,.008)
        block(body,ink,0,1.297,-.325,.093,.061,.012,.16)
        block(body,gold,0,1.297,-.34,.048,.03,.01,.16)
        for d in [-1,1]:
            detail(body,ink,d*.173,1.263,-.306,.021,.15,.029)
            detail(body,white,d*.173,1.214,-.335,.028,.03,.01)
    elif i==4:
        band(purple,.626,1.096,.278,.247,.21)
        detail(body,accent,-.082,1.153,-.215,.072,.316,.041,.22)
        for y in [.894,.95]:
            detail(body,gold,-.135,y,-.259,.069,.011,.009,.22)
        band(ink,.608,.66,.286,.282,.219)
        for y in [.756,.879,1.002]:
            detail(body,gold,-.038,y,.211,.022,.023,.009)
        detail(body,accent,0,1.434,0,.221,.081,.197,0,.72)
        detail(body,accent,.124,1.232,.184,.07,.205,.031,-.11)
        detail(body,gold,.14,1.087,.218,.07,.019,.01,-.11)
    else:
        detail(body,ink,0,1.169,-.187,.127,.139,.022,.65)
        detail(body,accent,0,1.169,-.209,.071,.079,.014,.65)
    body.finish(mat)

    head = part('Look'+str(i),x)
    h = .324 if i==2 else .303
    face_profile(head,skin,h)
    head.profile(hair,[(-.18,.162,.123,0,-.124),(-.088,h,.203,0,-.118),
        (.081,h+.026,.25,0,-.085),(.18,h,.264,0,-.034),(.263,.231,.207,0,-.02),
        (.292,.079,.084,0,0)],16)
    eyes,brows=[],[]
    detail(head,ink,0,.009,.277,.046,.024,.013)
    for d in [-1,1]:
        head.profile(skin,[(-.098,.026,.028,d*.304,-.032),
            (-.065,.091,.054,d*.343,-.038),(-.012,.115,.049,d*.368,-.041),
            (.014,.064,.026,d*.413,-.048),(.044,.008,.006,d*.516,-.05)],10)
        detail(head,'a74d53',d*.388,-.029,.011,.06,.014,.008,-d*.32,.84)
        ink_eye(head,d,[1.1,.94,.86,1.09,.92][i],[.16,.09,.12,.19,.045][i],
                iris,ink,eyes,ink)
        brows.extend(range(eyes[-1]+1,len(head.vertices)))
        length=[.32,.135,.11,.212,.383][i]
        head.profile(hair,[(-length,.013,.018,d*.344,.116),
            (-length*.61,.063,.067,d*.301,.163),(.045,.057,.069,d*.277,.143),
            (.185,.054,.074,d*.221,.128)],8)
        detail(head,white,d*.307,-.049,.222,.012,.025,.009,d*.32)
        if i in (0,3):
            detail(head,gold,d*.354,-.091,.018,.029,.048,.029,.52)
        if i==1:
            detail(head,purple,d*.329,-.025,-.017,.069,.139,.136,0,.72)
            detail(head,gold,d*.389,-.025,-.017,.023,.087,.082)
        if i==3:
            detail(head,pink,d*.26,.227,-.117,.117,.091,.115)
            head.shape(hair,d*.361,.291,-.16,.18,.176,.18,.83)
            detail(head,'9454aa',d*.394,.376,-.009,.05,.018,.016,d*.54)
        if i==4:
            # Open wire rims preserve the eyes and blink targets.
            base=len(head.vertices)
            for j in range(20):
                t=tau*j/20
                for k in range(5):
                    v=tau*k/5
                    head.vertices.append((d*.129+(.121+.012*cos(v))*cos(t),
                                          -.322-.012*sin(v),(.098+.012*cos(v))*sin(t)))
                    head.colors.append(tuple(a/255 for a in bytes.fromhex(ink))+(1,))
                    def idx(a,b): return base+(a%20)*5+b%5
                    head.faces.append((idx(j,k),idx(j+1,k),idx(j+1,k+1),idx(j,k+1)))
            detail(head,ink,d*.249,.024,.246,.014,.014,.079)
    detail(head,skin,0,-.059,.266,.022,.017,.02)
    start=len(head.vertices)
    face_ribbon(head,ink,[(-.082,-.108,-.092),(-.028,-.141,-.111),
        (.033,-.138,-.107),(.082,-.103,-.092)],.016)
    mouth=range(start,len(head.vertices))
    if i==0:
        head.shape(hair,0,.319,-.157,.165,.148,.17,.83)
        detail(head,gold,0,.256,-.167,.181,.03,.166)
        for d in [-1,1]:
            detail(head,aqua,d*.092,.264,-.301,.102,.077,.04,d*.4)
        detail(head,purple,0,.263,-.343,.042,.046,.024)
        for d in [-1,1]:
            detail(head,aqua,d*.099,.29,.047,.109,.087,.068,d*.38)
        detail(head,purple,0,.29,.11,.053,.056,.047)
    elif i==1:
        head.profile(denim,[(.118,.346,.312,0,0),(.2,.346,.324,0,0),
            (.342,.22,.23,0,-.028),(.364,.077,.108,0,-.02)],16)
        detail(head,aqua,0,.159,.243,.337,.028,.242,0,.77)
        detail(head,gold,0,.264,.291,.06,.054,.02,.7)
        detail(head,aqua,0,.158,-.303,.154,.035,.026)
        detail(head,gold,0,.364,-.022,.044,.025,.044)
    elif i==2:
        for j in range(5):
            head.shape(hair,(j-2)*.116,.233-abs(j-2)*.02,.126,.117,.134,.152,.8)
        detail(head,snow,0,.162,0,.36,.039,.342,0,.62)
        for j in range(4):
            head.shape(hair,(j-1.5)*.124,.236,-.147,.119,.127,.13,.78,n=8,rows=4)
        for d in [-1,1]:
            detail(head,ink,d*.126,.008,.306,.124,.078,.019)
            detail(head,aqua,d*.135,.024,.33,.059,.009,.005,-.52)
    elif i==4:
        detail(head,ink,0,.013,.325,.023,.009,.009)
        head.profile(hair,[(-.326,.273,.175,0,-.151),(-.165,.345,.209,0,-.123),
            (.11,.32,.221,0,-.094),(.252,.234,.201,0,-.064)],12)
        for j in range(5):
            u=(j-2)*.112
            head.profile(hair,[(-.367+abs(u)*.31,.012,.016,u-.047,-.278+u*u),
                (-.206,.103,.063,u,-.319+u*u),(.027,.078,.05,u+.028,-.278+u*u)],8)
    for d in [-1,1]:
        if i==3:
            detail(head,'99529f',d*.391,.379,-.297,.057,.022,.017,d*.48)
        if i==4:
            detail(head,'fff9f3',d*.122,-.072,-.348,.049,.014,.009,d*.41)
    if i in (0,3,4):
        for j in range(4):
            u=(j-1.5)*.108
            head.profile(hair,[(.108+.017*(j%2),.009,.009,u-.054,.259-abs(u)*.25),
                (.181,.083,.061,u,.209-abs(u)*.25),(.256,.082,.067,u+.035,.121)],8)
    face=head.finish(mat)
    face.location.z=1.698
    face.shape_key_add(name='Basis')
    notice=face.shape_key_add(name='Notice',from_mix=False)
    blink=face.shape_key_add(name='Blink',from_mix=False)
    for j in eyes:
        notice.data[j].co.z*=1.12
        blink.data[j].co.z*=.09
    for j in brows:
        notice.data[j].co.z+=.023
        notice.data[j].co.y-=.012
    for j in mouth:
        point=notice.data[j].co
        point.x*=.65
        point.z=-.116+(point.z+.116)*1.83
        point.y-=.01

    for d,tag in [(-1,'L'),(1,'R')]:
        arm=Part('Sleeve'+tag+str(i),None,x+d*.293,1.355,0)
        arm.profile(shirt,[(-.464,.081,.085,0,0),(-.244,.108,.103,0,0),
            (-.066,.118,.125,0,0),(.032,.093,.096,0,0),(.067,.044,.054,0,0)],10)
        for y,col,r in [(-.46,denim,.089),(-.391,accent,.099),(-.161,white if i==3 else shirt,.121)]:
            arm.profile(col,[(y-.021,r,r,0,0),(y+.021,r,r,0,0)],10)
        arm.shape(skin,0,-.536,0,.084,.112,.083,.74,n=8,rows=4)
        detail(arm,skin,-d*.058,-.535,.052,.042,.062,.041,.24,.84)
        arm.finish(mat)
        thigh=Part('Thigh'+tag+str(i),None,x+d*.143,.827,0)
        thigh.profile(denim,[(-.382,.089,.09,0,0),(-.326,.111,.119,0,0),
            (-.092,.134,.146,0,0),(.041,.117,.122,0,0)],10)
        detail(thigh,shirt,d*.123,-.176,0,.014,.11,.024)
        thigh.finish(mat)
        shin=Part('Shin'+tag+str(i),None,x+d*.143,.501,0)
        shin.profile(denim,[(-.34,.091,.1,0,0),(-.087,.125,.122,0,0),
            (0,.11,.119,0,0),(.045,.089,.087,0,0)],10)
        shin.finish(mat)
        leg=Part('Shoe'+tag+str(i),None,x+d*.143,.16,0)
        detail(leg,ink,0,-.762,.054,.142,.064,.219)
        detail(leg,snow,0,-.746,.054,.144,.042,.222)
        detail(leg,shirt,0,-.685,.058,.137,.076,.207)
        detail(leg,ink,0,-.623,-.026,.121,.086,.122)
        detail(leg,accent,0,-.605,-.023,.122,.035,.129)
        for y in [-.64,-.612]:
            detail(leg,white,0,y,.122,.072,.011,.025)
        detail(leg,accent,0,-.672,-.146,.076,.032,.014)
        leg.vertices=[(u,v,y+.667) for u,v,y in leg.vertices]
        leg.finish(mat)

for area in bpy.context.screen.areas:
    if area.type=='VIEW_3D':
        area.spaces.active.shading.color_type='VERTEX'
bpy.ops.wm.save_as_mainfile(filepath=str(root/'art/market.blend'),compress=True)
bpy.ops.export_scene.gltf(filepath=str(root/'assets/market.glb'),export_vertex_color='ACTIVE')
