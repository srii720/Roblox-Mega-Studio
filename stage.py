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
    # Qhull assigns normals but leaves winding mixed. Orient faces for culling.
    for tri, n in zip(hull.simplices, hull.equations):
        a, b, c = pts[tri]
        if np.dot(np.cross(b - a, c - a), n[:3]) < 0:
            tri[0], tri[1] = tri[1], tri[0]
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
 P=o+m*p; N=normalize(m*(n/vec3(dot(u,u),dot(v,v),dot(w,w)))); C=col; L=p;
 gl_Position=vp*vec4(P,1.);
}"""
# Depth is rendered from the warm rim light, aligned to the action.
DEPTH = """#version 330
in vec3 p,o,u,v,w;
uniform mat4 lamp;
void main(){ gl_Position=lamp*vec4(o+mat3(u,v,w)*p,1.); }
"""
QUAD = """#version 330
void main(){gl_Position=vec4(vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.,0.,1.);}
"""
FRAG = """#version 330
in vec3 P,N,C,L;
out vec4 f;
uniform vec3 eye,light,hero;
uniform mat4 lamp;
uniform sampler2DShadow depthmap;
uniform float power,dawn,seconds;
float hash(vec2 p){return fract(sin(dot(p,vec2(41.3,289.1)))*43758.54);}
float shadow(){
 vec3 s=(lamp*vec4(P+N*.016,1.)).xyz*.5+.5;
 if(any(greaterThan(abs(s-.5),vec3(.495))))return 1.;
 float sum=0.;
 for(int i=-1;i<=1;i+=2)for(int j=-1;j<=1;j+=2)
  sum+=texture(depthmap,s+vec3(vec2(i,j)*.0013,-.00067));
 return sum/4.;
}
void main(){
 vec3 V=normalize(eye-P);
 float d=distance(P,eye);
 vec3 fog=mix(vec3(.365,.238,.436),vec3(.8,.48,.395),dawn);
 vec3 c=C;
 float wave=seconds-21.79-length(P.xz-vec2(1.,0.))*.069;
 float charge=smoothstep(.0,.38,wave);
 if(C.r<0.){
  vec2 q=vec2(abs(N.x)>.6?P.z:P.x,P.y)*vec2(1.95,1.24);
  float lit=hash(floor(q)+floor(P.zx*.1));
  c=vec3(.048,.072,.157)+C.g;
  vec2 pane=abs(fract(q)-.5);
  if(abs(N.y)<.1 && pane.x<.29 && pane.y<.28 && lit>.946-.81*charge)
    c=mix(vec3(.29,.74,1.3),vec3(1.65,.76,.26),step(.47,lit)+.4*charge);
  else c+=vec3(.45,.2,.032)*charge*exp(-max(wave,0.)*1.52);
 }
 float rim=pow(max(0.,1.-abs(dot(N,V))),3.);
 vec3 sun=normalize(vec3(-.64,.8,-.54));
 float diffuse=max(dot(N,sun),0.);
 float lit=diffuse>0.?shadow():0.;
 vec3 color=c*(vec3(.56,.58,.76)+vec3(1.02,.61,.34)*diffuse*lit+.09*N.y+.17*dawn);
 color+=rim*vec3(.19,.29,.5)*max(N.y+.57,0.);
 color+=vec3(.32,.62,.98)*max(0.,N.x)*.19;
 vec3 delta=light-P;
 color+=vec3(1.,.51,.16)*power*(.145+.83*max(dot(N,normalize(delta)),0.))/(.38+dot(delta,delta));
 if(max(c.r,max(c.g,c.b))>=.99) color=c;
 // Reflected skylight and local contact darkening on roof tiles.
 if(abs(P.y)<.004 && N.y>.97){
   vec2 q=P.xz-hero.xz;
   vec2 m=P.xz-vec2(1.22,0.);
   float ao=max(exp(-dot(m,m)*2.7),exp(-dot(q,q)*1.8-hero.y*4.));
   float seams=min(.5-abs(L.x),.5-abs(L.z));
   color+=vec3(.18,.18,.32)*pow(1.-V.y,3.)+.03*hash(floor(P.xz*vec2(15.,65.)));
   color+=vec3(.9,.42,.13)*power*exp(-abs(P.x-light.x)*3.)*.19;
   color*= (.6+.4*smoothstep(0.,.14,seams))*(1.-.84*ao);
 }
 color=mix(color,fog,1.-exp(-.022*max(0.,d-5.)));
 vec3 ray=light-eye;
 float h=length(ray+V*dot(ray,V));
 color+=vec3(1.,.48,.09)*power*.075/(.11+h*h)*step(length(ray)-.5,d);
 f=vec4(color,1.);
}"""
SKY = """#version 330
out vec4 f;
uniform mat4 inv;
uniform vec2 size;
uniform float dawn,seconds;
float hash(vec2 p){return fract(sin(dot(p,vec2(21.2,73.3)))*2173.);}
float noise(vec2 p){
 vec2 a=floor(p), u=smoothstep(vec2(0.),vec2(1.),fract(p));
 return mix(mix(hash(a),hash(a+vec2(1,0)),u.x),
            mix(hash(a+vec2(0,1)),hash(a+vec2(1)),u.x),u.y);
}
void main(){
 vec4 p=inv*vec4(gl_FragCoord.xy/size*2.-1.,1.,1.);
 vec3 r=normalize(p.xyz);
 vec3 c=mix(mix(vec3(.87,.325,.39),vec3(1.,.74,.34),dawn),
 vec3(.048,.048,.18),smoothstep(-.12,.42,r.y));
 float d=distance(r,normalize(vec3(.38,.24,-1.)));
 c+=vec3(1.,.67,.31)*(.007/(d*d+.016)+1.-smoothstep(.081,.083,d));
 vec2 q=r.xy*91.;
 c+=step(.99,hash(floor(q)))*step(length(fract(q)-.5),.107)*smoothstep(.11,.4,r.y);
 vec2 st=r.xy*vec2(5.,27.)+seconds*vec2(.022,0.);
 float haze=noise(st)+.46*noise(st*2.2)+.27*noise(st*5.);
 c=mix(c,vec3(.92,.45,.46)+dawn*.19,smoothstep(.99,1.44,haze)*.35);
 f=vec4(c,1.);
}"""

GRADE = """#version 330
out vec4 f;
uniform sampler2D picture;
void main(){
 vec2 uv=gl_FragCoord.xy/vec2(textureSize(picture,0));
 vec3 c=textureLod(picture,uv,0.).rgb;
 vec3 haze=textureLod(picture,uv,3.).rgb*.7+textureLod(picture,uv,5.).rgb*.3;
 c+=.39*max(vec3(0.),haze-.52);
 c=(c-.27)*1.07+.27;
 c*=1.-.31*dot(uv-.5,uv-.5);
 f=vec4(c,1.);
}"""


class Stage:
    def __init__(self, width, height):
        self.aspect = width / height
        ctx = self.ctx = gl.create_standalone_context(
            **({"backend": "egl"} if __import__("sys").platform == "linux" else {})
        )
        self.frame = ctx.simple_framebuffer((width, height))
        self.picture = ctx.texture((width, height), 4)
        self.raw = ctx.framebuffer(
            [self.picture], ctx.depth_renderbuffer((width, height))
        )
        self.depth = ctx.depth_texture((1024, 1024))
        self.shadow = ctx.framebuffer(depth_attachment=self.depth)
        self.caster = ctx.program(
            vertex_shader=DEPTH, fragment_shader="#version 330\nvoid main(){}"
        )
        self.grade = ctx.vertex_array(
            ctx.program(vertex_shader=QUAD, fragment_shader=GRADE), []
        )
        self.sky = ctx.program(vertex_shader=QUAD, fragment_shader=SKY)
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
        self.shadow_vao = ctx.vertex_array(
            self.caster,
            [
                (ctx.buffer(mesh()[:, :3].copy()), "3f", "p"),
                (self.buf, "3f 3f 3f 3f 12x/i", "o", "u", "v", "w"),
            ],
        )
        self.items = []

    def box(self, p, s, c, r=IDENTITY):
        self.items.append((*p, *(r * s).T.flat, *c))

    def draw(self, eye, target, lens, light, power, dawn, seconds=0, hero=(0, 0, 0)):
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
        instances = np.float32(self.items)
        # Front-to-back for early depth rejection on software GL.
        depths = (instances[:, :3] - eye) @ (-z)
        self.buf.write(instances[np.argsort(depths, kind="stable")])
        sun = unit(np.array([-0.64, 0.8, -0.54]))
        right = unit(np.cross([0, 1, 0], sun))
        lamp = np.eye(4)
        lamp[:3, :3] = [right / 8, np.cross(sun, right) / 8, -sun / 28]
        lamp[:3, 3] = -lamp[:3, :3] @ np.round(target, 1)
        for program in (self.caster, self.shader):
            program["lamp"].write(lamp.T.astype("f4").tobytes())
        self.shadow.use()
        self.shadow.clear()
        self.ctx.enable(gl.DEPTH_TEST)
        self.shadow_vao.render(instances=len(self.items))
        self.raw.use()
        self.raw.clear()
        self.sky["seconds"].value = seconds
        self.ctx.disable(gl.DEPTH_TEST)
        self.sky["inv"].write(np.float32(np.linalg.inv(projection @ view).T.copy()))
        self.sky["dawn"].value = dawn
        self.bg.render(vertices=3)
        self.ctx.enable(gl.DEPTH_TEST)
        view[:3, 3] = -view[:3, :3] @ eye
        self.shader["vp"].write(np.float32((projection @ view).T.copy()))
        for name, val in {
            "eye": eye,
            "hero": hero,
            "seconds": seconds,
            "light": light,
            "power": power,
            "dawn": dawn,
        }.items():
            self.shader[name].value = val
        self.depth.use(0)
        self.ctx.enable(gl.CULL_FACE)
        self.vao.render(instances=len(self.items))
        self.ctx.disable(gl.CULL_FACE)
        self.items.clear()
        self.frame.use()
        self.ctx.disable(gl.DEPTH_TEST)
        self.picture.use(0)
        self.picture.build_mipmaps(0, 5)
        self.grade.render(vertices=3)
        return self.frame.read()
