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
