"""Instanced chamfered solids. Y up, +Z faces camera, distances in stage units."""

from itertools import product
from math import cos, radians, sin, tan

import moderngl as gl
import numpy as np
from scipy.spatial import ConvexHull

IDENTITY = np.eye(3)


def unit(a):
    return a / np.linalg.norm(a)


def rotation(a=0, b=0, c=0):
    x, y, z = map(cos, (a, b, c))
    i, j, k = map(sin, (a, b, c))
    return np.array(
        [
            [y * z, -y * k, j],
            [x * k + i * j * z, x * z - i * j * k, -i * y],
            [i * k - x * j * z, i * z + x * j * k, x * y],
        ]
    )


def mesh():
    pts = np.array(
        [
            np.array(p) * np.where(np.arange(3) == i, 0.5, 0.44)
            for p in product([-1, 1], repeat=3)
            for i in range(3)
        ]
    )
    hull = ConvexHull(pts)
    return np.float32(
        [
            (*pts[v], *n[:3])
            for tri, n in zip(hull.simplices, hull.equations)
            for v in tri
        ]
    )


VERT = """#version 330
in vec3 p,n,o,u,v,w,col;
uniform mat4 vp;
out vec3 P,N,C,L;
void main(){
 mat3 m=mat3(u,v,w);
 P=o+m*p; N=normalize(m*n); C=col; L=p;
 gl_Position=vp*vec4(P,1.);
}"""
FRAG = """#version 330
in vec3 P,N,C,L;
out vec4 f;
uniform vec3 eye,light;
uniform float power,dawn;
float hash(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.54);}
void main(){
 vec3 V=normalize(eye-P);
 float d=distance(P,eye);
 vec3 fog=mix(vec3(.52,.31,.52),vec3(1.,.63,.38),dawn);
 vec3 c=C;
 if(C.r<0.){
  vec2 q=vec2(abs(N.x)>.6?P.z:P.x,P.y)*vec2(1.8,1.3);
  float lit=hash(floor(q)+floor(P.zx*.1));
  c=vec3(.055,.08,.18)+C.g;
  if(abs(N.y)<.1 && fract(q.x)<.48 && fract(q.y)<.5 && lit>.91-.65*dawn)
    c=mix(vec3(.19,.83,1.),vec3(1.6,.76,.22),step(.6,lit));
 }
 float rim=pow(max(0.,1.-abs(dot(N,V))),3.);
 vec3 sun=normalize(vec3(-.6,.8,-.45));
 float diffuse=max(dot(N,sun),0.);
 vec3 color=c*(vec3(.61,.64,.84)+vec3(.9,.6,.33)*diffuse+.21*N.y+.26*dawn);
 color+=rim*vec3(.24,.37,.6)*max(N.y+.45,0.);
 color+=vec3(1.,.43,.08)*power*(.24+.8*max(dot(N,normalize(light-P)),0.))/(.22+dot(light-P,light-P));
 if(max(c.r,max(c.g,c.b))>=.99) color=c;
 color=mix(color,fog,1.-exp(-.019*max(0.,d-6.)));
 vec3 ray=light-eye;
 float h=length(ray+V*dot(ray,V));
 color+=vec3(1.,.47,.09)*power*.06/(.085+h*h)*step(length(ray)-.5,d);
 f=vec4(color,1.);
}"""
SKY = """#version 330
out vec4 f;
uniform mat4 inv;
uniform vec2 size;
uniform float dawn;
void main(){
 vec4 p=inv*vec4(gl_FragCoord.xy/size*2.-1.,1.,1.);
 vec3 r=normalize(p.xyz);
 vec3 c=mix(mix(vec3(.91,.44,.54),vec3(1.,.78,.43),dawn),
 vec3(.055,.07,.24),smoothstep(-.14,.48,r.y));
 float d=distance(r,normalize(vec3(.38,.24,-1.)));
 c+=vec3(1.,.82,.48)*(.014/(d*d+.017)+1.-smoothstep(.095,.097,d));
 vec2 q=r.xy*95.;
 c+=step(.995,fract(sin(dot(floor(q),vec2(21.2,73.3)))*2173.))*step(length(fract(q)-.5),.12);
 f=vec4(c,1.);
}"""


class Stage:
    def __init__(self, width, height):
        self.aspect = width / height
        ctx = self.ctx = gl.create_standalone_context(
            **({"backend": "egl"} if __import__("sys").platform == "linux" else {})
        )
        self.frame = ctx.simple_framebuffer((width, height))
        self.frame.use()
        self.sky = ctx.program(
            vertex_shader="""#version 330
        void main(){gl_Position=vec4(vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.,0.,1.);}""",
            fragment_shader=SKY,
        )
        self.sky["size"].value = (width, height)
        self.bg = ctx.vertex_array(self.sky, [])
        self.shader = ctx.program(vertex_shader=VERT, fragment_shader=FRAG)
        self.buf = ctx.buffer(reserve=1500000)
        self.vao = ctx.vertex_array(
            self.shader,
            [
                (ctx.buffer(mesh()), "3f 3f", "p", "n"),
                (self.buf, "3f 3f 3f 3f 3f/i", "o", "u", "v", "w", "col"),
            ],
        )
        self.items = []

    def box(self, p, s, c, r=IDENTITY):
        self.items.append((*p, *(r * s).T.flat, *c))

    def draw(self, eye, target, lens, light, power, dawn):
        z = unit(np.subtract(eye, target))
        x = unit(np.cross([0, 1, 0], z))
        view = np.eye(4)
        view[:3, :3] = [x, np.cross(z, x), z]
        k = 1 / tan(radians(lens / 2))
        projection = np.array(
            [
                [k / self.aspect, 0, 0, 0],
                [0, k, 0, 0],
                [0, 0, -1.001, -0.16],
                [0, 0, -1, 0],
            ]
        )
        self.frame.clear()
        self.ctx.disable(gl.DEPTH_TEST)
        self.sky["inv"].write(np.float32(np.linalg.inv(projection @ view).T.copy()))
        self.sky["dawn"].value = dawn
        self.bg.render(vertices=3)
        self.ctx.enable(gl.DEPTH_TEST)
        view[:3, 3] = -view[:3, :3] @ eye
        self.shader["vp"].write(np.float32((projection @ view).T.copy()))
        for name, val in {
            "eye": eye,
            "light": light,
            "power": power,
            "dawn": dawn,
        }.items():
            self.shader[name].value = val
        self.buf.write(np.float32(self.items))
        self.vao.render(instances=len(self.items))
        self.items.clear()
        return self.frame.read()
