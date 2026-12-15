"""Run with Blender 5.2 in background mode from the project root."""
import bpy
from math import sin, cos, tau, acos, atan2, hypot
from pathlib import Path
from mathutils import Euler, Vector, Matrix
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent))
from parts import Part, detail, face_ribbon

def clerk_eye(head,d,big,ghost,iris,brow,eyes):
    # Eyelids, irises and pupils share the same curved facial surface.
    cx=.109 if big else .12 if ghost else .111
    width=.84 if big else .78 if ghost else .91
    height=.70 if big else .84 if ghost else .94
    slant=.02 if ghost else .10 if big else .18
    def lid(color,points,depth):
        face_ribbon(head,color,[(d*(cx+u*width),lo*height+slant*u,hi*height+slant*u)
                    for u,lo,hi in points],depth)
    start=len(head.vertices)
    lid(ink,[(-.084,-.008,.006),(-.063,-.031,.026),(-.024,-.047,.05),
             (.021,-.046,.057),(.063,-.028,.046),(.088,.006,.028),(.105,.033,.037)],.011)
    rim=range(start,len(head.vertices))
    lid('fff9f3',[(-.071,-.005,.002),(-.052,-.026,.018),(-.019,-.037,.033),
                   (.019,-.036,.039),(.053,-.022,.032),(.074,.006,.018)],.016)
    x=d*(cx-.005)
    base=len(head.vertices)
    radius=.030 if big or ghost else .034
    for color,offset,y,depth,a,b in [
        (ink,0,0,.022,radius,.039*height),
        (iris,0,-.003,.026,radius*.79,.031*height),
        (ink,0,.005,.030,radius*.51,.024*height),
        ('ffffff',-.009,.017*height,.034,.007,.008*height)]:
        detail(head,color,x+offset,y,.27+depth,a,b,.003,0,.96)
    for i in range(base,len(head.vertices)):
        u,v,w=head.vertices[i]
        head.vertices[i]=(u,v+1.47*u*u,w)
    eyes.extend(range(start,len(head.vertices)))
    lid(brow,[(-.072,.064,.071),(-.039,.078,.102),(.01,.085,.111),(.067,.072,.076)],.012)
    return rim


root = Path(__file__).resolve().parents[1]
ink, grape, violet, lime, cream = '241930','6332bb','9356f7','d5fb38','fff2d6'


# Ankle path in torso space, indexed at 24 fps. The first four intervals
# cover .72 units of floor contact in a 2.16-unit running cycle.
ANKLES = [
    (.36,.16,0),(.18,.16,0),(0,.16,0),(-.18,.16,0),(-.36,.16,0),
    (-.48,.34,.55),(-.45,.49,.97),(-.28,.51,1.03),(-.04,.42,.79),
    (.19,.34,.39),(.37,.29,.05),(.46,.264,-.17)]
HIPS = [.714,.731,.744,.731,.714,.737]


def half_steps(values):
    return [v for i,a in enumerate(values) for v in (a,(a+values[(i+1)%len(values)])/2)]

HIPS=half_steps(HIPS)
ANKLES=list(zip(*(half_steps(axis) for axis in zip(*ANKLES))))


def stride(step,side):
    forward,height,pitch=ANKLES[(step+(12 if side>0 else 0))%24]
    drop=HIPS[step%12]-height-(.005 if step%12 in (0,1,7,8) else .0025)
    reach=hypot(drop,forward)
    thigh,shin=.326,.341
    assert abs(thigh-shin)<reach<thigh+shin, reach
    knee=acos((reach**2-thigh**2-shin**2)/(2*thigh*shin))
    hip=-atan2(forward,drop)-atan2(shin*sin(knee),thigh+shin*cos(knee))
    return hip,knee,pitch-hip-knee


def animate(parts):
    for clip in ['Idle','Run','CarryIdle','CarryRun','Guide']:
        run = clip.endswith('Run')
        carry = clip.startswith('Carry')
        length = 24 if run else 96
        for index, obj in enumerate(parts):
            base = obj.location.copy()
            side = 1 if index%2 else -1
            samples=24 if run else 8
            for step in range(samples+1):
                t = tau*step/samples
                swing = side*cos(t+.39)
                obj.location = base
                if index == 0:
                    obj.location.z += HIPS[step%12]-.827 if run else .014*sin(t)
                    obj.rotation_euler.z = .065*sin(t) if run and not carry else (.12 if mika else -.12 if big else .05) if clip=="Idle" else 0
                    obj.rotation_euler.z += .009*sin(t)
                    obj.rotation_euler.x = .105+.022*cos(2*t) if run and not carry else 0
                elif index == 1:
                    roll = -.112 if mika else .062 if ghost else 0
                    obj.rotation_euler.y = (.16 if clip=="Idle" else 1)*(roll+.036*sin(t))
                    obj.rotation_euler.x = (.096 if big else .056 if mika else -.025) - (.077 if run and not carry else 0)
                    obj.rotation_euler.z = .19*sin(t) if clip=='Guide' else 0
                elif index < 4 or obj.name.startswith(('Knee','Ankle')):
                    joint=0 if index<4 else 1 if obj.name.startswith('Knee') else 2
                    if run:
                        obj.rotation_euler.x=stride(step,side)[joint]
                        if not joint:
                            obj.location.z=HIPS[step%12]
                    else:
                        # Counter-rotate the ankle so the sole stays level.
                        obj.rotation_euler.x=(-.013,.026,-.013)[joint]*side*sin(t)
                else:
                    # Aim the upper and lower arms independently in torso space.
                    d = -1 if obj.name.endswith('.L') else 1
                    upper = (d*.055,-.276,.012)
                    lower = (-d*.016,-.27,.037)
                    if carry:
                        upper = (d*.06,-.242,.177)
                        lower = (d*(.39-shoulder*w-.04),-.112+.01*sin(t),.261)
                    elif clip=='Guide' and d==1:
                        upper = (.19,.072,.16)
                        lower = (.08,.207+.045*sin(2*t),.135)
                    elif run:
                        upper = (d*.066,-.23,.198*swing-.052)
                        lower = (-d*.05,-.104+.126*swing,.215)
                    elif big:
                        upper = (-d*.116,-.129+d*.063,.253)
                        lower = (-d*.36,.017+d*.033,.066)
                    elif mika and d==-1:
                        upper = (-.196,-.21,-.035)
                        lower = (.194,-.102,.128)
                    elif ghost:
                        upper = (d*.098,-.271,-.014)
                        lower = (-d*.026,-.271,.037)
                    # Subtle breathing keeps the static poses in sampled glTF tracks.
                    upper=(upper[0],upper[1],upper[2]+.006*sin(t+d*.4))
                    lower=(lower[0],lower[1]+.006*cos(t),lower[2])
                    def aim(v):
                        x,y,z=v
                        return Vector((0,0,-1)).rotation_difference(Vector((x,-z,y)))
                    q=aim(upper)
                    obj.rotation_mode='QUATERNION'
                    obj.rotation_quaternion=q if index<6 else q.inverted() @ aim(lower)
                for prop in ('location','rotation_quaternion' if 4<=index<8 else 'rotation_euler'):
                    obj.keyframe_insert(data_path=prop, frame=length*step/samples)
            anim = obj.animation_data
            action = anim.action
            action.name = obj.name+'_'+clip
            track = anim.nla_tracks.new()
            track.name = clip
            track.strips.new(clip,0,action)
            track.mute = clip != 'Idle'
            anim.action = None


for name in ['mika','bruno','yuki']:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.filepaths.save_version = 0
    scene = bpy.context.scene
    scene.render.fps = 48
    scene.frame_start = 0
    scene.frame_end = 96
    material = bpy.data.materials.new('Uniform')
    material.use_nodes = True
    nodes = material.node_tree.nodes
    color = nodes.new('ShaderNodeVertexColor')
    color.layer_name = 'Palette'
    shader = nodes.get('Principled BSDF')
    material.node_tree.links.new(color.outputs[0],shader.inputs['Base Color'])
    mika, big, ghost = name=='mika', name=='bruno', name=='yuki'
    plum, denim, lemon, pink = '59345f','332942','ffde16','fa4089'
    snow, charcoal, orange = 'fff1ec','20182e','ff7518'
    skin = 'c66531' if big else 'ffba92' if mika else 'ffdfc0'
    hair = '462037' if big else orange if mika else 'b6ee78'
    w = 1.44 if big else .86 if ghost else 1

    shoulder = .239 if big else .201 if mika else .196
    hip = .163 if big else .125

    def flowing(col,rings,n=10):
        # Refine long sections with a Catmull-Rom midpoint and blend the tips.
        curve=[]
        for i,(a,b) in enumerate(zip(rings,rings[1:])):
            curve.append(a)
            if b[0]-a[0]>.085:
                prev=rings[max(0,i-1)]
                nxt=rings[min(len(rings)-1,i+2)]
                curve.append(tuple((9*(u+v)-p-q)/16 for p,u,v,q in zip(prev,a,b,nxt)))
        curve.append(rings[-1])
        start=len(head.vertices)
        head.profile(col,curve,n)
        tip='e53253' if mika else '9468ce'
        for idx in range(start,len(head.vertices)):
            y=head.vertices[idx][2]
            t=min(1,max(0,1-(y-rings[0][0])/(.16 if mika else .24)))
            head.colors[idx]=tuple((a*(1-t)+b*t)/255 for a,b in zip(bytes.fromhex(col),bytes.fromhex(tip)))+(1,)

    body = Part('Torso',None,0,1.114,0)
    def band(col,y1,y2,a,b,d):
        body.profile(col,[(y1,a*w,d,0,0),(y2,b*w,d,0,0)],16)

    body.profile(denim if ghost else snow,[
        (-.27,.24*w,.177,0,0),(.07,.20*w,.157,0,0),(.26,.267*w,.188,0,0),
        (.345,.215*w,.151,0,0),(.38,.12,.114,0,0)],16)
    band(charcoal,.34,.395,.147,.134,.123)
    if ghost:
        band(ink,-.35,-.29,.315,.309,.225)
        band(denim,-.31,.2,.319,.256,.207)
        detail(body,'88748e',0,-.065,.215,.009,.27,.008)
        detail(body,'755678',0,.02,-.185,.093,.086,.026,.77)
        detail(body,lemon,0,.02,-.213,.046,.048,.009,.77)
        for j in range(3):
            detail(body,lemon if j==1 else snow,.095,.14-j*.029,.206,.047,.008,.008)
    else:
        band(ink,-.377,-.34,.316,.31,.223)
        band(plum,-.351,.013,.316,.236,.219)
        band(plum,.0,.233,.226,.174,.198)
        for d in [-1,1]:
            for face in [-1,1]:
                detail(body,ink,d*.147*w,.256,face*.139,.033,.137,.064,d*.36)
            detail(body,lemon,d*.145*w,.201,.191,.02,.021,.014)
        band(ink,-.038,.027,.257,.247,.232)
        detail(body,lemon,0,-.003,.235,.097,.044,.014)
        detail(body,plum,.014,-.003,.25,.034,.018,.006)
        detail(body,'835071',.064*w,-.198,.217,.138*w,.116,.014)
        detail(body,plum,.064*w,-.19,.231,.129*w,.113,.01)
        detail(body,'ffa14c',.137*w,-.262,.243,.033,.009,.006)
        detail(body,lemon,.081,.135,.204,.064,.033,.009,-.08)
        detail(body,snow,.078,.14,.214,.042,.012,.004)
        detail(body,ink,0,-.015,-.251,.159,.11,.066)
        detail(body,lemon,0,.012,-.316,.097,.043,.01)
        detail(body,ink,0,.026,-.327,.052,.009,.005)
        detail(body,lemon,.026,-.047,-.323,.024,.049,.011,.26)
        for d in [-1,1]:
            detail(body,'a55d88',d*.244*w,-.216,-.127,.009,.123,.012,-d*.21)
        if big:
            detail(body,denim,-.367,-.18,.139,.114,.113,.08)
            for j,c in enumerate([pink,lemon,'8ddd55']):
                detail(body,c,-.446+j*.067,-.131,.224,.026,.09,.017,-.09)
    if ghost:
        for d in [-1,1]:
            detail(body,'93729e',d*.125,-.187,.183,.079,.019,.031,-d*.44)
    # Fitted upper body with a slight flare over the waistband.
    body.profile(skin,[(.325,.097,.09,0,0),(.506,.084,.081,0,0)])
    torso = body.finish(material)
    torso.data.transform(Matrix.Diagonal((.793 if big else .707,.815,.935,1)))
    socket = bpy.data.objects.new('CargoSocket',None)
    bpy.context.collection.objects.link(socket)
    socket.parent = torso
    socket.location = (0,-.56,-.133)
    socket.empty_display_size = .08

    head = Part('Head',torso,0,.584,0)
    h = .344 if big else .303
    # A rounded lower cheek, then a separate jaw and chin for each silhouette.
    chin=-.256 if big else -.247 if mika else -.239
    head.profile(skin,[(chin,.044 if not big else .09,.071,0,.092),
        (chin+.013,h*(.53 if big else .34),.144,0,.068),
        (chin+.047,h*(.755 if big else .62),.192,0,.045),
        (-.153,h*(.90 if big else .84),.228,0,.026),
        (-.095,h*.966,.254,0,.012),(-.025,h,.269,0,0),
        (.068,h*.99,.266,0,0),(.16,h*.94,.254,0,0),
        (.236,.19,.194,0,0),(.247,.09,.101,0,0)],32)
    # Tuck the upper hairline inside the crown, especially on Bruno's wider head.
    head.profile(hair,[(-.168,.148,.093,0,-.139),(-.114,h*.82,.152,0,-.128),
        (-.021,h*.99,.188,0,-.107),(.086,h*.99,.196,0,-.099),
        (.119,h*.94,.184,0,-.091),(.18,h*.83,.164,0,-.069)],16)
    eyes=[]
    eyelids=[]
    locks=[]
    # Connected dark eye markings and a strong sweeping brow.
    bridge_start=len(head.vertices)
    if not ghost:
        face_ribbon(head,ink,[(-.058,-.024,.013),(-.023,-.013,.005),
                    (0,-.011,.006),(.023,-.013,.005),(.058,-.024,.013)],.012)
    bridge=range(bridge_start,len(head.vertices))
    for d in [-1,1]:
        x=d*.119
        head.profile(skin,[(-.098,.026,.028,d*.304,-.032),
            (-.065,.091,.054,d*.343,-.038),(-.012,.115,.049,d*.368,-.041),
            (.014,.064,.026,d*.413,-.048),(.044,.008,.006,d*.516,-.05)],10)
        detail(head,'b76256' if not big else '763736',d*.383,-.029,.011,.066,.016,.008,-d*.32,.84)
        detail(head,hair,d*(h-.044),.056,.105,.056,.088,.064,d*.1)
        if not big:
            lock_start = len(head.vertices)
            # Tapered locks frame the face, with contrasting tips and specular flecks.
            length = .92 if ghost else .377
            flowing(hair,[(-length,.014,.021,d*.405,.18),
                (-length+.028,.056,.042,d*.37,.182),
                (-length+.074,.091,.066,d*.328,.178),
                (-length*.59,.086,.077,d*.307,.194),(-.09,.068,.064,d*.282,.163),
                (.108,.063,.076,d*.246,.142),(.178,.026,.038,d*.171,.112)],10)
            if ghost:
                head.profile('9e74cc',[(-length-.005,.012,.021,d*.405,.18),
                    (-length+.048,.063,.052,d*.352,.199),(-length+.155,.019,.02,d*.332,.233)],8)
            for j in range(2):
                detail(head,snow,d*(.287+j*.022),-.111+j*.031,.223,.013,.021,.009,d*.32,.9)
            if ghost:
                for i in range(lock_start,len(head.vertices)):
                    u,v,y=head.vertices[i]
                    bend=max(0,min(1,(-y-.15)/.74))
                    head.vertices[i]=(u+d*(.149*bend+.049*sin(bend*3.14)),v+.171*bend,y)
                for j in range(3):
                    detail(head,'e9ffae',d*(.439+j*.014),-.65-j*.047,.143-j*.012,
                           .019-j*.003,.032-j*.004,.013,.15*d,.9)
            locks.extend(range(lock_start,len(head.vertices)))
        # Curved ink shapes follow the cheek instead of hovering in front.
        eyelids.append(clerk_eye(head,d,big,ghost,'96e743' if ghost else 'bb52c4' if mika else 'd36722',
                ink if big else 'b64618' if mika else '799543',eyes))
        if ghost:
            # Continuous tubular frames, with separate arms at the temples.
            base=len(head.vertices)
            for j in range(28):
                t=tau*j/28
                for k in range(6):
                    v=tau*k/6
                    head.vertices.append((d*.120+(.092+.007*cos(v))*cos(t),
                                          -.303-.007*sin(v),(.070+.007*cos(v))*sin(t)))
                    head.colors.append(tuple(k/255 for k in bytes.fromhex(ink))+(1,))
                    def idx(a,b):
                        return base+(a%28)*6+b%6
                    head.faces.append((idx(j,k),idx(j+1,k),idx(j+1,k+1),idx(j,k+1)))
            detail(head,ink,d*.213,.017,.239,.008,.008,.07)
    detail(head,skin,0,-.063,.265,.024 if big else .014,.011,.014)
    if not big:
        for d in (-1,1):
            for j in range(3):
                x=d*(.141+.018*j)
                detail(head,'ef997c' if mika else 'efb7a4',x,-.065+.004*j,
                       .269-1.55*x*x,.004,.009,.003,d*.38,.85)
    # Mirror each layer across the nose so both corners rise together.
    mouth_start=len(head.vertices)
    def smile(color,half,depth):
        assert half[0][0]==0
        left=[(-x,lo,hi) for x,lo,hi in reversed(half[1:])]
        face_ribbon(head,color,left+half,depth)

    if ghost:
        detail(head,ink,0,.005,.305,.031,.006,.006)
        smile(ink,[(0,-.126,-.116),(.017,-.124,-.114),
                   (.034,-.118,-.110),(.048,-.107,-.103)],.008)
        head.profile(denim,[(.105,.342,.32,0,0),(.234,.33,.308,0,-.025),
            (.36,.266,.232,-.035,-.069),(.422,.144,.145,-.083,-.09),
            (.43,.036,.048,-.138,-.114)],16)
        head.profile('463650',[(.087,.37,.342,0,0),(.103,.38,.354,0,0),
            (.202,.367,.35,0,0),(.219,.332,.312,0,0)],16)
        detail(head,lemon,-.197,.146,.295,.036,.022,.009)
    else:
        if big:
            smile(ink,[(0,-.142,-.113),(.032,-.139,-.111),(.063,-.13,-.106),
                       (.084,-.116,-.1),(.098,-.097,-.092)],.007)
            smile(snow,[(0,-.128,-.119),(.031,-.125,-.117),
                        (.057,-.118,-.113),(.075,-.109,-.107)],.011)
        else:
            smile(ink,[(0,-.156,-.109),(.024,-.153,-.108),(.05,-.142,-.104),
                       (.071,-.122,-.098),(.087,-.094,-.089)],.008)
            smile(snow,[(0,-.129,-.115),(.023,-.126,-.114),(.05,-.117,-.11),
                        (.07,-.106,-.104)],.012)
            smile(pink,[(0,-.149,-.136),(.018,-.147,-.137),(.033,-.141,-.139)],.012)
        mouth_end=len(head.vertices)
        cap = '99d4c8' if big else 'e94188'
        head.profile(cap,[(.115,.354,.327,0,0),(.179,.357,.332,0,0),(.235,.34,.309,0,-.01),
            (.32,.274,.261,0,-.018),(.372,.145,.146,0,-.026),(.379,.04,.05,0,-.026)],24)
        head.shape(snow,0,.247,.226,.218,.126,.111,.76,n=12)
        detail(head,lemon,0,.293,.337,.057,.047,.011,.62)
        detail(head,plum,0,.295,.349,.023,.024,.009,.62)
        brim = len(head.vertices)
        head.shape(ink,0,.154,.278,.349,.029,.259,.7,n=18)
        head.shape(cap,0,.175,.277,.355,.021,.258,.72,n=18)
        for i in range(brim,len(head.vertices)):
            x,y,z=head.vertices[i]
            head.vertices[i]=(x,y,z+.35*(-y-.23)-.48*x*x)
        if mika:
            pony_start=len(head.vertices)
            detail(head,plum,0,-.039,-.338,.126,.091,.084)
            for d in [-1,1]:
                for j in range(2):
                    k=.17+j*.122
                    flowing(orange,[(-k-.078,.019,.021,d*(.32-j*.14),-.645),
                        (-k-.034,.077,.074,d*(.304-j*.146),-.622),
                        (-k+.027,.096,.102,d*(.26-j*.131),-.585),
                        (-k+.108,.102,.125,d*(.184-j*.105),-.522),
                        (-.044,.055,.059,d*.042,-.376),(.021,.035,.033,d*.048,-.413)],9)
                    detail(head,'ffce58',d*(.26-j*.131),-k+.04,-.682,.024,.041,.011,d*.33)
            locks.extend(range(pony_start,len(head.vertices)))
    if ghost:
        rear=len(head.vertices)
        for d in [-1,1]:
            flowing(hair,[(-.827,.016,.028,d*.301,-.224),(-.706,.101,.089,d*.242,-.248),
                (-.352,.107,.09,d*.215,-.235),(.07,.117,.101,d*.176,-.191)])

        locks.extend(range(rear,len(head.vertices)))
    parts = [torso,head.finish(material)]
    parts[1].data.transform(Matrix.Diagonal((.91,.89,.886,1)))
    face=parts[1]
    face.shape_key_add(name='Basis')
    def new_shape(name):
        # Start each target from Basis, never from a previously posed face.
        key=face.shape_key_add(name=name,from_mix=False)
        key.value=0.0
        return key
    blink=new_shape('Blink')
    for i in eyes:
        v=blink.data[i].co
        # Close the ink ribbon over the iris, following the cheek curvature.
        v.z=.008-.018*(1-((abs(v.x)-.113)/.095)**2)
        if not any(i in lid for lid in eyelids):
            v.y+=.043
    for lid in eyelids:
        for j,i in enumerate(lid):
            blink.data[i].co.z+=(1 if j%2 else -1)*(.003 if j<2 or j>=len(lid)-2 else .009)
    for i in bridge:
        v=blink.data[i].co
        v.z=v.z*.55-.009
    if locks:
        sweep=new_shape('Sweep')
        for i in locks:
            v=sweep.data[i].co
            weight=max(0,min(1,(.074-v.z)/(.86 if ghost else .39)))**1.55
            v.x+=weight*(.097 if ghost else .073)
            v.y+=weight*(.13 if v.y>0 else -.046)
            v.z+=weight*(.117 if mika else .057)
    if not ghost:
        grin=new_shape('Grin')
        for i in range(mouth_start,mouth_end):
            v=grin.data[i].co
            # Maintain the cheek depth as the smile widens.
            x=v.x
            v.x*=1.045
            v.y+=1.47*.89*(v.x*v.x-x*x)/(.91*.91)
            v.z+=(v.z+.11)*.14+.007*(v.x/.09)**2
    face.active_shape_key_index=0
    for key in face.data.shape_keys.key_blocks[1:]:
        assert key.value == 0, key.name
        assert max((v.co-base.co).length for v,base in zip(key.data,face.data.shape_keys.key_blocks[0].data)) < .21, key.name
    def joint_cap(center,radius,sign,stretch=1,offset=0):
        # The two limb profiles meet tangentially at their common pivot.
        # Compensate for the segment's baked scale so rotation preserves radius.
        angles=(.24,.48,.72,.96,1.2,1.43,1.55)
        rings=[(center+sign*radius*sin(t)/stretch,radius*cos(t),radius*cos(t),offset,0)
               for t in angles]
        return rings if sign>0 else rings[::-1]

    knees=[]
    ankles=[]
    for d in [-1,1]:
        leg = Part('Leg.L' if d<0 else 'Leg.R',None,d*hip*w,.827,0)
        thigh=leg
        knee=.060*w
        # Keep lateral stance in the limb shafts, away from the rotating caps.
        thigh.profile(skin,joint_cap(-.326,knee,-1)+[
            (-.326,knee,knee,0,0),(-.295,.062*w,.065*w,0,.001),
            (-.242,.069*w,.075*w,0,.003),(-.166,.079*w,.085*w,0,.001),
            (-.035,.081*w,.089*w,-d*.013,0)],16)
        leg=Part('Knee.L' if d<0 else 'Knee.R',thigh.obj,0,-.326,0)
        def lower(c,y1,y2,r,t):
            leg.profile(c,[(y1,r,r,0,0),(y2,t,t,0,0)],12)
        leg.profile(skin,[(-.61,.049*w,.051*w,0,0),(-.507,.055*w,.056*w,0,-.006),
            (-.451,.063*w,.067*w,0,-.012),(-.411,.065*w,.069*w,0,-.011),
            (-.372,.061*w,.063*w,0,-.004),(-.346,.060*w,.060*w,0,0),
            (-.326,knee,knee,0,0)]+joint_cap(-.326,knee,1),16)
        thigh.profile(charcoal,[(-.136,.088*w,.097*w,0,0),(-.12,.092*w,.101*w,0,0),
            (-.046,.099*w,.102*w,-d*.012,0),(.023,.098*w,.1*w,-d*.03,0),
            (.081,.09*w,.09*w,-d*.05,0)],10)
        shoe_start=len(leg.vertices)
        lower('25968c' if d>0 else plum,-.394,-.275,.079*w,.08*w)
        lower(ink,-.293,-.273,.081*w,.083*w)
        shin=leg
        leg=Part('Ankle.L' if d<0 else 'Ankle.R',shin.obj,0,-.341,0)
        a = .128 if ghost else .199 if big else .169
        b = .175 if ghost else .241
        shoe = denim if ghost else '89397d'
        detail(leg,ink,0,-.598,.067,a,.028,b)
        detail(leg,snow,0,-.563,.067,a+.004,.042,b+.003)
        detail(leg,shoe,0,-.486,.067,a,.075,b)
        detail(leg,shoe,0,-.405,-.021,a*.84,.088,b*.57)
        detail(leg,ink if ghost else pink,0,-.487,b*.85,a*.89,.06,b*.44)
        detail(leg,ink if ghost else lemon,0,-.409,.116,a*.61,.062,.088)
        for j in range(3):
            detail(leg,snow,0,-.36-j*.022,.197+j*.016,a*.49,.009,.021)
        detail(leg,lemon if not ghost else plum,0,-.397,-.155,a*.49,.042,.016)
        detail(leg,plum if not ghost else ink,0,-.583,-b*.74,a*.55,.036,.014)
        detail(leg,lemon,d*a*.96,-.475,.039,.016,.037,.061)
        detail(leg,ink if ghost else pink,0,-.357,.047,a*.55,.046,.061)
        detail(leg,lemon,0,-.353,.108,.039,.018,.008)
        # Bake each segment in its joint's local coordinates.
        for i,(x,z,y) in enumerate(leg.vertices):
            leg.vertices[i]=(x*.864+d*.056,z*.912,-.16+(y+.626)*.982)
        for i in range(shoe_start,len(shin.vertices)):
            x,z,y=shin.vertices[i]
            shin.vertices[i]=(x*.864,z*.912,-.827+(y+.626)*.982)
        for i,(x,z,y) in enumerate(thigh.vertices):
            thigh.vertices[i]=(x+d*.030*min(1,-y/.295),z,y)
        shin.vertices=[(x+d*(.030+.026*max(0,min(1,(-y-.346)/.269))),z,y+.326) for x,z,y in shin.vertices]
        parts.append(thigh.finish(material))
        knees.append(shin.finish(material))
        ankles.append(leg.finish(material))
    radius=.86 if big else .69
    fore_scale=1 if big else 1.17
    elbows=[]
    for d in [-1,1]:
        tag='.L' if d<0 else '.R'
        arm=Part('Arm'+tag,torso,d*shoulder*w,.255,0)
        size = 1.46 if big else 1
        sleeve = denim if ghost else snow
        elbow=(.106 if ghost else .085)*size
        upper_cap=joint_cap(-.265,elbow,-1,1.16/radius)
        cuff=[(-.265,elbow,elbow,0,0),(-.229,elbow*1.04,elbow*1.04,0,0)]
        if ghost:
            sleeve_base=upper_cap+cuff
        else:
            arm.profile(skin,upper_cap+cuff+[
                (-.191,.096*size,.097*size,0,0),(-.145,.099*size,.101*size,0,0)],16)
            sleeve_base=[(-.18,.126*size,.127*size,0,0)]
            arm.profile('dfbedd',[(-.193,.126*size,.129*size,0,0),(-.164,.136*size,.14*size,0,0)])
        arm.profile(sleeve,sleeve_base+[
            (-.15,.137*size,.14*size,0,0),(-.044,.139*size,.135*size,0,0),
            (.049,.104*size,.116*size,0,0),(.083,.051,.064,0,0)],16)
        if big:
            detail(arm,plum,d*.196,-.061,0,.017,.052,.081)
            detail(arm,lemon,d*.211,-.06,0,.01,.031,.035)
        parts.append(arm.finish(material))
        fore=Part('Forearm'+tag,parts[-1],0,-.265,0)
        length=.379 if big else .244
        belly=(.116 if ghost else .101)*size
        fore.profile(sleeve if ghost else skin,[
            (-length+.048,.079*size,.080*size,0,0),
            (-length*.60,belly*.90,belly*.91,0,0),
            (-length*.38,belly,belly,0,0),
            (-length*.18,elbow*1.06,elbow*1.06,0,0),
            (0,elbow,elbow,0,0)]+joint_cap(0,elbow,1,fore_scale/radius),16)
        detail(fore,ink,0,-length+.066,0,.099*size,.049,.11*size)
        detail(fore,charcoal,0,-length,0,.101*size,.092,.109*size,0,.73)
        detail(fore,lemon,0,-length,.103*size,.062*size,.054,.016)
        detail(fore,ink,-d*.075,-length+.021,.067,.043,.062,.046,d*.37)
        for j in range(3):
            detail(fore,'47304b',(j-1)*.052*size,-length-.059,.036,.03*size,.047,.062)
        elbows.append(fore.finish(material))
    parts.extend(elbows)
    # Elbows remain on the ends of the lengthened sleeves.
    for upper,lower in zip(parts[4:6],parts[6:]):
        upper.data.transform(Matrix.Diagonal((radius,radius,1.16,1)))
        lower.location.z=-.265*1.16
        lower.data.transform(Matrix.Diagonal((radius,radius,fore_scale,1)))
    parts.extend(knees)
    parts.extend(ankles)
    animate(parts)
    scene.frame_set(0)
    for area in bpy.context.screen.areas:
        if area.type=='VIEW_3D':
            view = area.spaces.active
            view.shading.color_type = 'VERTEX'
            view.region_3d.view_location = (0,0,1)
            view.region_3d.view_distance = 3.4
            view.region_3d.view_rotation = Euler((1.39,0,.25)).to_quaternion()
    bpy.ops.wm.save_as_mainfile(filepath=str(root/'art'/f'{name}.blend'),compress=True)
    bpy.ops.export_scene.gltf(filepath=str(root/'assets/characters'/f'{name}.glb'),
        export_animation_mode='NLA_TRACKS',export_vertex_color='ACTIVE',export_yup=True)

    # Orthographic review image, separate from the saved game assets.
    bpy.ops.object.camera_add(location=(-.92,-5,1.41), rotation=(1.493,0,-.182))
    scene.camera = bpy.context.object
    scene.camera.data.type = 'ORTHO'
    scene.camera.data.ortho_scale = 2.34
    scene.render.engine = 'BLENDER_WORKBENCH'
    scene.display.shading.color_type = 'VERTEX'
    scene.display.shading.show_object_outline = True
    scene.display.shading.show_specular_highlight = False
    scene.view_settings.exposure = 1.18
    scene.render.film_transparent = True
    scene.view_settings.view_transform = 'Standard'
    scene.render.resolution_x = scene.render.resolution_y = 640
    scene.render.filepath = str(root/'art'/f'{name}-v7.png')
    bpy.ops.render.render(write_still=True)

    scene.camera.location = (2.25,4.5,2.52)
    scene.camera.rotation_euler = (1.28,0,2.678)
    scene.render.filepath = str(root/'art'/f'{name}-back-v7.png')
    bpy.ops.render.render(write_still=True)

# Compare silhouettes from the same height with hands clear of the body.
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
for index,name in enumerate(('mika','bruno','yuki')):
    with bpy.data.libraries.load(str(root/'art'/f'{name}.blend')) as (source,target):
        target.objects=source.objects
    for obj in target.objects:
        scene.collection.objects.link(obj)
        obj.animation_data_clear()
        if obj.parent is None:
            obj.location.x+=(index-1)*1.28
        if obj.name.startswith(('Torso','Head')):
            obj.rotation_euler=(0,0,0)
        if obj.name.startswith(('Arm','Forearm')):
            side=1 if '.L' in obj.name else -1
            obj.rotation_mode='XYZ'
            obj.rotation_euler=(0,side*(.255 if obj.name.startswith('Arm') else -.205),0)
bpy.ops.object.camera_add(location=(0,-7,1.035),rotation=(tau/4,0,0))
scene.camera=bpy.context.object
scene.camera.data.type='ORTHO'
scene.camera.data.ortho_scale=3.92
scene.render.engine='BLENDER_WORKBENCH'
scene.display.shading.color_type='VERTEX'
scene.display.shading.show_specular_highlight=False
scene.display.shading.show_object_outline=True
scene.world=bpy.data.worlds.new('Paper')
scene.world.color=(.32,.286,.395)
scene.display.shading.background_type='WORLD'
scene.view_settings.view_transform='Standard'
scene.view_settings.exposure=1.18
scene.render.resolution_x=1568
scene.render.resolution_y=936
scene.render.filepath=str(root/'art'/'lineup-v7.png')
bpy.ops.render.render(write_still=True)
