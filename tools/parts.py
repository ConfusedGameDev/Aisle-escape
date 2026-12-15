import bpy
from math import sin, cos, pi, copysign, tau
from mathutils import Euler, Vector

def power(x, exponent):
    return copysign(abs(x)**exponent, x)


class Part:
    """Combine rounded solids in pivot space. Coordinates are right, up, forward."""
    def __init__(self, name, parent, x, y, z):
        self.vertices, self.faces, self.colors = [], [], []
        data = bpy.data.meshes.new(name)
        self.obj = bpy.data.objects.new(name, data)
        bpy.context.collection.objects.link(self.obj)
        self.obj.parent = parent
        self.obj.location = x, -z, y

    def shape(self, color, x, y, z, a, b, c, exponent=1, tilt=0, n=10, rows=6):
        rot = Euler((0, tilt, 0)).to_matrix()
        start = len(self.vertices)
        for j in range(rows+1):
            v = pi*(j/rows-.5)
            r = power(cos(v), exponent)
            for i in range(n if 0 < j < rows else 1):
                u = tau*i/n
                p = Vector((a*r*power(cos(u),exponent), c*r*power(sin(u),exponent),
                            b*power(sin(v),exponent)))
                # Local depth uses Blender Y and height uses Z.
                p = rot @ p
                self.vertices.append((x+p.x, -z+p.y, y+p.z))
                self.colors.append(tuple(k/255 for k in bytes.fromhex(color))+(1,))
        for i in range(n):
            k = (i+1)%n
            lo = start+1
            self.faces.append((start,lo+k,lo+i))
            for j in range(rows-2):
                self.faces.append((lo+i,lo+k,lo+n+k,lo+n+i))
                lo += n
            self.faces.append((lo+i,lo+k,lo+n))

    def finish(self, material):
        mesh = self.obj.data
        mesh.from_pydata(self.vertices, [], self.faces)
        mesh.materials.append(material)
        attr = mesh.color_attributes.new(name='Palette', type='BYTE_COLOR', domain='POINT')
        for item, color in zip(attr.data, self.colors):
            item.color_srgb = color
        for polygon in mesh.polygons:
            polygon.use_smooth = True
        return self.obj


    def profile(self, color, rings, n=12):
        """Stack elliptical sections (height, half-width, depth, center X, forward)."""
        base = len(self.vertices)
        for j,(y,w,d,x,z) in enumerate(rings):
            start = base+j*n
            for i in range(n):
                t = tau*i/n
                self.vertices.append((x+w*cos(t),d*sin(t)-z,y))
                self.colors.append(tuple(k/255 for k in bytes.fromhex(color))+(1,))
                if j:
                    a,b = start+i,start+(i+1)%n
                    self.faces.append((a-n,b-n,b,a))
        self.faces.extend([tuple(reversed(range(base,base+n))),tuple(range(start,start+n))])


# Shared clerk and customer portrait geometry.
def detail(p,col,x,y,z,a,b,c,tilt=0,e=.42):
    # Spend geometry on silhouettes instead of small badges and stitches.
    tiny = min(a,b,c)<.021 and e<.8
    p.shape(col,x,y,z,a,b,c,e,tilt,6 if tiny else 8,4)

def face_profile(head,skin,h):
    head.profile(skin,[(-.227,.096,.106,0,.077),(-.202,h*.61,.196,0,.037),
        (-.154,h*.835,.235,0,.021),(-.094,h*.956,.26,0,.006),(.016,h,.27,0,0),(.16,h*.97,.256,0,0),
        (.236,.19,.194,0,0),(.247,.09,.101,0,0)],24)

def face_ribbon(head,col,sections,depth):
    base=len(head.vertices)
    for j,(u,lo,hi) in enumerate(sections):
        for y in [lo,hi]:
            z=.27-.106*y*y-1.47*u*u
            head.vertices.append((u,-z-depth,y))
            head.colors.append(tuple(k/255 for k in bytes.fromhex(col))+(1,))
        if j:
            k=base+2*j
            face=(k-2,k,k+1,k-1)
            head.faces.append(face if u>sections[0][0] else face[::-1])

def ink_eye(head,d,height,slope,iris,brow,eyes,ink,scale=1):
    # Keep the gaze centred while fitting the mask to the curved cheek.
    def across(u):
        return .12+(u-.12)*scale
    def eye(c,points,depth):
        face_ribbon(head,c,[(d*across(u),scale*(lo*height+slope*(u-.12)),scale*(hi*height+slope*(u-.12)))
                  for u,lo,hi in points],depth)
    eye_start=len(head.vertices)
    eye(ink,[(.004,-.017,.035),(.046,-.056,.063),(.14,-.076,.08),
             (.203,-.044,.062),(.228,-.018,.048),(.269,.061,.089)],.014)
    eyelid=range(eye_start,len(head.vertices))
    eye('fff9f3',[(.029,-.013,.012),(.06,-.045,.035),(.139,-.051,.047),
        (.19,-.033,.041),(.221,-.004,.032)],.022)
    x=d*across(.105)
    z=.27-1.47*x*x+.029
    iris_height=height*scale**1.5
    detail(head,ink,x,-.003,z,.051*scale,.059*iris_height,.013,0,.96)
    detail(head,iris,
           x,-.008,z+.011,.039*scale,.047*iris_height,.008,0,.96)
    detail(head,ink,x,.002,z+.019,.021*scale,.035*iris_height,.004,0,.94)
    detail(head,'ffffff',x-.012*scale,.018*iris_height,z+.024,.012*scale,.014*iris_height,.004)
    eyes.extend(range(eye_start,len(head.vertices)))
    eye(brow,
        [(.038,.086,.11),(.104,.101,.149),(.171,.11,.139),(.215,.086,.092)],.021)
    return eyelid
