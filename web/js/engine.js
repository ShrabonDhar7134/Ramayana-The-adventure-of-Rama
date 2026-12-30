// Renderer, lighting presets, sky, atmospheric fog and the post chain (AO, bloom, sun shafts, depth of field, grading).
import * as T from 'three';
import { wind, windAmp } from './character.js';
const V = (x = 0, y = 0, z = 0) => ({ x, y, z });
// Shared by every fogged material. Plain {x,y,z} objects survive UniformsUtils.clone by reference, so one write reaches all shaders.
export const FX = { uSunDir: { value: V(.4, .5, .6) }, uFogSun: { value: V(1, .8, .5) }, uFogP: { value: V(.12, 0, 0) }, uTime: wind };
T.ShaderChunk.fog_pars_vertex = `\n#ifdef USE_FOG\nvarying vec3 vFogW;\n#endif\n`;
T.ShaderChunk.fog_vertex = `\n#ifdef USE_FOG\nvFogW=mvPosition.xyz*mat3(viewMatrix);\n#endif\n`;
T.ShaderChunk.fog_pars_fragment = `\n#ifdef USE_FOG
uniform vec3 fogColor,uSunDir,uFogSun,uFogP; varying vec3 vFogW; uniform float fogDensity;
vec3 applyFog(vec3 c,vec3 v){float d=length(v);vec3 r=v/max(d,.001);float k=uFogP.x,ry=r.y*k;ry=abs(ry)<1e-4?1e-4:ry;
 float o=fogDensity*exp(-k*max(cameraPosition.y-uFogP.y,-6.))*(1.-exp(-min(ry*d,60.)))/ry; o=clamp(o,0.,14.)+uFogP.z*d;
 float s=pow(max(dot(r,normalize(uSunDir)),0.),6.); return mix(mix(fogColor,uFogSun,s),c,exp(-o));}
#endif\n`;
T.ShaderChunk.fog_fragment = `\n#ifdef USE_FOG\ngl_FragColor.rgb=applyFog(gl_FragColor.rgb,vFogW);\n#endif\n`;
for (const k in T.ShaderLib) { const u = T.ShaderLib[k].uniforms; if (u && u.fogColor) Object.assign(u, { uSunDir: FX.uSunDir, uFogSun: FX.uFogSun, uFogP: FX.uFogP }); }
export const fogUniforms = () => ({ fogColor: { value: new T.Color() }, fogDensity: { value: 0 }, fogNear: { value: 0 }, fogFar: { value: 0 }, uSunDir: FX.uSunDir, uFogSun: FX.uFogSun, uFogP: FX.uFogP });
export const NOISE = `float hs(vec2 p){vec3 q=fract(vec3(p.xyx)*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(hs(i),hs(i+vec2(1,0)),f.x),mix(hs(i+vec2(0,1)),hs(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*ns(p);p=mat2(1.6,1.2,-1.2,1.6)*p+7.1;a*=.5;}return s;}`;
// ---------------------------------------------------------------- light presets
export const LIGHT = {
  morning: { key: 2.4, el: 32, az: 52, sun: [1, .78, .50], si: 7.5, amb: .95, zen: [.12, .27, .58], hor: [.86, .76, .52], fog: [.33, .43, .29], fogSun: [1.5, 1.15, .55], fd: .0095, fk: .10, cloud: .42, exp: 1.18, sat: 1.10, con: 1.06, tint: [1.0, 1.02, .95], rays: .95, bloom: .55 },
  noon: { key: 2.4, el: 58, az: 40, sun: [1, .90, .72], si: 6.0, amb: .95, zen: [.10, .28, .62], hor: [.72, .82, .90], fog: [.50, .58, .60], fogSun: [1.0, .9, .7], fd: .006, fk: .10, cloud: .40, exp: .95, sat: 1.06, con: 1.05, tint: [1, 1, .99], rays: .35, bloom: .42 },
  deep: { key: 4, el: 34, az: -30, sun: [1, .80, .50], si: 7.2, amb: 1.0, zen: [.14, .28, .5], hor: [.80, .80, .60], fog: [.27, .42, .26], fogSun: [1.4, 1.15, .6], fd: .0125, fk: .09, cloud: .5, exp: 1.18, sat: 1.02, con: 1.10, tint: [.99, 1.02, .96], rays: .85, bloom: .55 },
  afternoon: { key: 3, el: 22, az: 118, sun: [1, .66, .34], si: 6.8, amb: .85, zen: [.13, .24, .48], hor: [.98, .64, .38], fog: [.48, .38, .27], fogSun: [1.5, .8, .35], fd: .0085, fk: .11, cloud: .5, exp: 1.3, sat: 1.05, con: 1.06, tint: [1.04, .99, .92], rays: .6, bloom: .55 },
  hush: { key: 3.5, el: 20, az: 118, sun: [.95, .72, .52], si: 3.4, amb: .85, zen: [.17, .20, .25], hor: [.55, .47, .40], fog: [.30, .29, .27], fogSun: [.75, .55, .38], fd: .020, fk: .08, cloud: .8, exp: 1.02, sat: .72, con: 1.10, tint: [1.0, .98, .97], rays: .3, bloom: .4 },
  dread: { key: 4, el: 14, az: 118, sun: [1, .46, .26], si: 4.6, amb: .55, zen: [.07, .05, .07], hor: [.42, .19, .13], fog: [.13, .08, .08], fogSun: [1.2, .28, .08], fd: .022, fk: .07, cloud: .9, exp: 1.05, sat: .82, con: 1.16, tint: [1.08, .93, .90], rays: .7, bloom: .8 },
  dusk: { key: 4, el: 11, az: 150, sun: [1, .50, .22], si: 6.5, amb: .8, zen: [.10, .15, .36], hor: [1.15, .48, .20], fog: [.46, .28, .24], fogSun: [1.7, .70, .25], fd: .0060, fk: .022, fy: -62, cloud: .55, exp: .95, sat: 1.12, con: 1.08, tint: [1.04, .98, .96], rays: .55, bloom: .6 },
  sea: { key: 9, el: 17, az: -62, sun: [1, .62, .34], si: 4.6, amb: .62, zen: [.13, .24, .46], hor: [1.0, .66, .42], fog: [.50, .43, .38], fogSun: [1.6, .85, .4], fd: .0045, fk: .05, cloud: .55, exp: 1.0, sat: 1.05, con: 1.07, tint: [1.02, 1, .97], rays: .5, bloom: .5 },
  night: { key: 4, el: 42, az: -40, sun: [.52, .66, 1], si: 2.6, amb: .8, zen: [.016, .022, .06], hor: [.05, .075, .13], fog: [.030, .045, .075], fogSun: [.16, .20, .30], fd: .012, fk: .09, cloud: .45, exp: 1.7, sat: .92, con: 1.06, tint: [.95, .99, 1.08], rays: .35, bloom: .9, night: 1 },
  hall: { key: 8, el: 48, az: 30, sun: [.50, .64, 1], si: 1.4, amb: .55, zen: [.012, .020, .05], hor: [.05, .07, .12], fog: [.055, .032, .022], fogSun: [.12, .10, .11], fd: .011, fk: .03, cloud: .4, exp: 1.15, sat: 1.05, con: 1.10, tint: [1.05, .99, .93], rays: .0, bloom: .95, night: 1 },
};
const QUAD = new T.PlaneGeometry(2, 2), VS = 'varying vec2 u;void main(){u=uv;gl_Position=vec4(position.xy,0.,1.);}';
const sm = (fs, un, d) => new T.ShaderMaterial({ vertexShader: VS, fragmentShader: fs, uniforms: un, depthTest: false, depthWrite: false, defines: d || {} });
export const QUALITY = { low: { px: .75, shadow: 1024, sr: 24, msaa: 0, ao: 0, grass: .25, lod: .55, dof: 0, alt: 1 }, medium: { px: .9, shadow: 2048, sr: 28, msaa: 2, ao: 1, grass: .5, lod: .72, dof: 1, alt: 1 }, high: { px: 1.5, shadow: 4096, sr: 42, msaa: 4, ao: 1, grass: 1, lod: 1, dof: 1 } };
export class Engine {
  constructor(canvas, q = 'high') {
    const r = this.r = new T.WebGLRenderer({ canvas, antialias: false, powerPreference: 'high-performance', preserveDrawingBuffer: false }); r.shadowMap.enabled = true; r.shadowMap.type = T.PCFShadowMap; r.info.autoReset = false;
    this.scene = new T.Scene(); this.scene.fog = new T.FogExp2(0, .01); this.cam = new T.PerspectiveCamera(42, 1, .08, 2600); this.time = 0; this.focus = 0; this.aperture = 0; this.fade = 1; this.fadeCol = new T.Color(0); this.narrow = 0; this.pulse = 0; this.blur = 0; this.centre = new T.Vector3(); this.scaleAuto = 1; this.hooks = new Set();
    this.sun = new T.DirectionalLight(0xffffff, 4); this.sun.castShadow = true; this.sun.shadow.bias = -.0003; this.sun.shadow.normalBias = .035; this.scene.add(this.sun, this.sun.target);
    this.key = new T.PointLight(0xffe2c4, 0, 5.5, 1.6); this.scene.add(this.key); this.rim = new T.DirectionalLight(0xffffff, 0); this.scene.add(this.rim, this.rim.target); this.dbs = new T.Vector2();
    this._sky(); this._post(); this.setQuality(q); this.L = {}; this.setLight('morning'); this.envT = 0;
    addEventListener('resize', () => this.resize()); this.resize();
  }
  setQuality(q) { this.q = QUALITY[q]; this.qn = q; const s = this.sun.shadow; s.mapSize.set(this.q.shadow, this.q.shadow); if (s.map) { s.map.dispose(); s.map = null; } const R = this.shadowR || this.q.sr; s.camera.left = s.camera.bottom = -R; s.camera.right = s.camera.top = R; s.camera.near = 1; s.camera.far = 220; s.camera.updateProjectionMatrix(); this._alloc = null; if (this.W) this.resize(); }
  setShadowRadius(R) { this.shadowR = R; const c = this.sun.shadow.camera; R = R || this.q.sr; c.left = c.bottom = -R; c.right = c.top = R; c.updateProjectionMatrix(); }
  resize() {
    const w = this.W = innerWidth, h = this.H = innerHeight, p = Math.min(devicePixelRatio || 1, this.q.px) * (this.q.px < 1 ? 1 : 1) * this.scaleAuto; this.r.setPixelRatio(1); this.r.setSize(Math.round(w * Math.min(devicePixelRatio || 1, 2)), Math.round(h * Math.min(devicePixelRatio || 1, 2)), false);
    const x = Math.max(320, Math.round(w * p)), y = Math.max(180, Math.round(h * p)); if (this._alloc === x + 'x' + y) return; this._alloc = x + 'x' + y; this.rw = x; this.rh = y;
    for (const t of this.targets || []) t.dispose(); const H = T.HalfFloatType, mk = (a, b, o = {}) => new T.WebGLRenderTarget(Math.max(2, a | 0), Math.max(2, b | 0), { type: H, depthBuffer: false, ...o });
    this.rt = mk(x, y, { depthBuffer: true, samples: this.q.msaa }); this.rt.depthTexture = new T.DepthTexture(x, y, T.UnsignedIntType);
    this.ao1 = mk(x / 2, y / 2, { type: T.UnsignedByteType }); this.ao2 = mk(x / 2, y / 2, { type: T.UnsignedByteType }); this.bl = []; for (let i = 1; i <= 6; i++) this.bl.push(mk(x >> i, y >> i)); this.ray = mk(x / 4, y / 4); this.ray2 = mk(x / 4, y / 4);
    this.targets = [this.rt, this.ao1, this.ao2, ...this.bl, this.ray, this.ray2]; this.cam.aspect = w / h; this.cam.updateProjectionMatrix();
  }
  // ---- sky dome, also used to light the scene
  _sky() {
    this.skyU = { zen: { value: V() }, hor: { value: V() }, sunc: { value: V() }, sd: FX.uSunDir, t: wind, cl: { value: .5 }, nt: { value: 0 }, fogc: { value: V() }, env: { value: 0 }, gnd: { value: V(.10, .09, .04) }, fogs: FX.uFogSun };
    const m = new T.ShaderMaterial({ side: T.BackSide, depthWrite: false, fog: false, uniforms: this.skyU, vertexShader: 'varying vec3 d;void main(){d=position;vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.);gl_Position=p.xyww;}',
      fragmentShader: NOISE + `varying vec3 d;uniform vec3 zen,hor,sunc,sd,fogc,gnd,fogs;uniform float t,cl,nt,env;void main(){vec3 r=normalize(d),s=normalize(sd);float h=max(r.y,0.);float mu=dot(r,s);
      vec3 c=mix(hor,zen,pow(smoothstep(0.,.75,h),.55));c+=sunc*(.35*pow(max(mu,0.),5.)*(1.-nt*.7)+.7*pow(max(mu,0.),60.));
      float disc=smoothstep(nt>.5?.9994:.99985,nt>.5?.99955:.99992,mu);c+=sunc*disc*(env>.5?0.:(nt>.5?3.:40.));c+=sunc*pow(max(mu,0.),1200.)*(env>.5?0.:3.*(1.-nt*.8));
      if(r.y>.015){vec2 p=r.xz/(r.y+.12)*1.15+t*.004;float n=fb(p*1.2+fb(p*2.+3.)*.7);float n2=fb((p+s.xz*.10)*1.2+fb((p+s.xz*.10)*2.+3.)*.7);float a=smoothstep(1.-cl*1.02,1.30-cl*.95,n+.22)*smoothstep(.015,.20,r.y);
       float lit=clamp(.55+(n-n2)*3.2,0.,1.);vec3 cc=mix(mix(hor,zen,.45)*.75,hor*.55+sunc*(.75+.8*pow(max(mu,0.),4.)),lit);cc*=nt>.5?.6:1.;c=mix(c,cc,a*.88);
       if(nt>.5&&env<.5){vec2 q=r.xz/(r.y+.6)*170.;vec2 i=floor(q);float z=hs(i);float st=step(.985,z)*smoothstep(.45,.0,length(fract(q)-.5));c+=st*(1.-a)*(.5+.5*sin(t*2.+z*900.))*vec3(.8,.9,1.)*1.3;}}
      float hz=exp(-max(r.y,0.)*9.);float ss=pow(max(mu,0.),6.);c=mix(c,mix(fogc,fogs,ss),hz*.85);
      if(env>.5)c=mix(c,gnd,smoothstep(.02,-.12,r.y));else c=mix(c,mix(fogc,fogs,ss),smoothstep(.0,-.06,r.y));gl_FragColor=vec4(c,1.);}` });
    this.sky = new T.Mesh(new T.SphereGeometry(1, 48, 32), m); this.sky.frustumCulled = false; this.sky.renderOrder = -10; this.scene.add(this.sky);
    this.envScene = new T.Scene(); const m2 = m.clone(); m2.uniforms = { ...this.skyU, env: { value: 1 } }; const e = new T.Mesh(new T.SphereGeometry(10, 32, 24), m2); this.envScene.add(e); this.pm = new T.PMREMGenerator(this.r);
  }
  setLight(n, over = 0) { const a = typeof n === 'string' ? { ...LIGHT[n] } : n; if (typeof n === 'string') this.lightName = n; if (!over || !this.L.sun) { this.L = structuredClone(a); this._from = null; this._applyLight(true); } else { this._from = structuredClone(this.L); this._to = a; this._lt = 0; this._ld = over; } }
  _applyLight(env) {
    const L = this.L, el = L.el * Math.PI / 180, az = L.az * Math.PI / 180, set = (o, a, k = 1) => { o.x = a[0] * k; o.y = a[1] * k; o.z = a[2] * k; };
    set(FX.uSunDir.value, [Math.cos(el) * Math.sin(az), Math.sin(el), Math.cos(el) * Math.cos(az)]); set(FX.uFogSun.value, L.fogSun); FX.uFogP.value.x = L.fk; FX.uFogP.value.y = L.fy || 0; FX.uFogP.value.z = L.fl || 0;
    this.scene.fog.color.setRGB(...L.fog); this.scene.fog.density = L.fd; this.sun.color.setRGB(...L.sun); this.sun.intensity = L.si; const u = this.skyU; set(u.zen.value, L.zen); set(u.hor.value, L.hor); set(u.sunc.value, L.sun); set(u.fogc.value, L.fog); u.cl.value = L.cloud; u.nt.value = L.night || 0; if (L.gnd) set(u.gnd.value, L.gnd);
    if (env) { const old = this.envRT; this.envRT = this.pm.fromScene(this.envScene, 0, .1, 20); this.scene.environment = this.envOverride || this.envRT.texture; old && old.dispose(); } this.scene.environmentIntensity = L.amb;
  }
  _post() {
    this.fs = new T.Mesh(QUAD, null); this.fs.frustumCulled = false; this.ps = new T.Scene(); this.ps.add(this.fs); this.pc = new T.Camera(); const t = () => ({ value: null });
    this.mAO = sm(`varying vec2 u;uniform sampler2D dT;uniform mat4 iP,P;uniform vec2 res;uniform float near,far;vec3 vp(vec2 q){float z=texture2D(dT,q).x;vec4 p=iP*vec4(vec3(q,z)*2.-1.,1.);return p.xyz/p.w;}
      void main(){float z0=texture2D(dT,u).x;if(z0>.99999){gl_FragColor=vec4(1.);return;}vec3 p=vp(u);if(-p.z>70.){gl_FragColor=vec4(1.);return;}vec2 e=1./res;vec3 dx1=vp(u+vec2(e.x,0.))-p,dx2=p-vp(u-vec2(e.x,0.)),dy1=vp(u+vec2(0.,e.y))-p,dy2=p-vp(u-vec2(0.,e.y));vec3 n=normalize(cross(abs(dx1.z)<abs(dx2.z)?dx1:dx2,abs(dy1.z)<abs(dy2.z)?dy1:dy2));
      float a0=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))))*6.283;float R=clamp(.55*P[1][1]*.5/-p.z,4.*e.y,.16);float o=0.;for(int i=0;i<10;i++){float f=(float(i)+.6)/10.;float a=a0+float(i)*2.399;vec2 q=u+vec2(cos(a)*res.y/res.x,sin(a))*R*f;vec3 v=vp(q)-p;float d2=dot(v,v);o+=max(0.,dot(n,v)/sqrt(d2+1e-5)-.12)*smoothstep(.75,.0,d2);}
      gl_FragColor=vec4(vec3(pow(clamp(1.-o/10.*2.4,0.,1.),1.25)),1.);}`, { dT: t(), iP: { value: new T.Matrix4() }, P: { value: new T.Matrix4() }, res: { value: new T.Vector2() }, near: { value: .1 }, far: { value: 1 } });
    this.mAB = sm(`varying vec2 u;uniform sampler2D a,dT;uniform vec2 e;uniform vec2 nf;float lz(vec2 q){float z=texture2D(dT,q).x;return nf.x*nf.y/(nf.y-z*(nf.y-nf.x));}void main(){float z=lz(u),s=0.,w=0.;for(int x=-2;x<=2;x++)for(int y=-2;y<=2;y++){vec2 q=u+vec2(x,y)*e;float k=exp(-abs(lz(q)-z)*8./(1.+z*.15));s+=texture2D(a,q).r*k;w+=k;}gl_FragColor=vec4(vec3(s/w),1.);}`, { a: t(), dT: t(), e: { value: new T.Vector2() }, nf: { value: new T.Vector2() } });
    this.mDn = sm(`varying vec2 u;uniform sampler2D a;uniform vec2 e;uniform float first;vec3 g(vec2 o){vec3 c=min(texture2D(a,u+o*e).rgb,vec3(40.));return first>.5?c/(1.+max(c.r,max(c.g,c.b))*.25):c;}void main(){vec3 c=g(vec2(0.))*4.;c+=g(vec2(-1.,-1.))*2.+g(vec2(1.,-1.))*2.+g(vec2(-1.,1.))*2.+g(vec2(1.,1.))*2.;c+=g(vec2(2.,0.))+g(vec2(-2.,0.))+g(vec2(0.,2.))+g(vec2(0.,-2.));c/=16.;if(first>.5){float l=max(c.r,max(c.g,c.b));c*=smoothstep(.55,1.9,l);}gl_FragColor=vec4(max(c,0.),1.);}`, { a: t(), e: { value: new T.Vector2() }, first: { value: 0 } });
    this.mUp = sm(`varying vec2 u;uniform sampler2D a;uniform vec2 e;void main(){vec3 c=texture2D(a,u).rgb*4.;c+=(texture2D(a,u+e*vec2(1.,0.)).rgb+texture2D(a,u-e*vec2(1.,0.)).rgb+texture2D(a,u+e*vec2(0.,1.)).rgb+texture2D(a,u-e*vec2(0.,1.)).rgb)*2.;c+=texture2D(a,u+e).rgb+texture2D(a,u-e).rgb+texture2D(a,u+e*vec2(1.,-1.)).rgb+texture2D(a,u+e*vec2(-1.,1.)).rgb;gl_FragColor=vec4(c/16.*.85,1.);}`, { a: t(), e: { value: new T.Vector2() } }); this.mUp.blending = T.AdditiveBlending; this.mUp.transparent = true;
    this.mRM = sm(`varying vec2 u;uniform sampler2D a,dT;uniform vec2 s;uniform float asp;void main(){float z=texture2D(dT,u).x;vec3 c=min(texture2D(a,u).rgb,vec3(6.));vec2 d=(u-s)*vec2(asp,1.);gl_FragColor=vec4(z>.99999?c*exp(-dot(d,d)*5.):vec3(0.),1.);}`, { a: t(), dT: t(), s: { value: new T.Vector2() }, asp: { value: 1 } });
    this.mRB = sm(`varying vec2 u;uniform sampler2D a;uniform vec2 s;uniform float st;void main(){vec2 d=(s-u)*st;vec3 c=vec3(0.);float w=1.,W=0.;float j=st>.02?fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584)))):0.;for(int i=0;i<12;i++){c+=texture2D(a,u+d*(float(i)+j)).rgb*w;W+=w;w*=.93;}gl_FragColor=vec4(c/W,1.);}`, { a: t(), s: { value: new T.Vector2() }, st: { value: 1 } });
    this.mF = sm(`varying vec2 u;uniform sampler2D a,dT,ao,bl,ry;uniform vec2 res,nf;uniform float time,exp_,sat,con,rays,bloom,fade,focus,ap,aoOn,narrow,blur,pulse;uniform vec3 tint,fadeCol,rayCol;
      float lz(vec2 q){float z=texture2D(dT,q).x;return nf.x*nf.y/(nf.y-z*(nf.y-nf.x));}
      vec3 aces(vec3 v){v=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777)*v;vec3 x=v*(v+.0245786)-.000090537,y=v*(.983729*v+.4329510)+.238081;v=x/y;return clamp(mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602)*v,0.,1.);}
      vec3 px(vec2 q){return min(texture2D(a,q).rgb,vec3(60.));}
      void main(){vec2 q=u;float asp=res.x/res.y;vec2 cc=(u-.5)*vec2(asp,1.);if(pulse>.001){q+=(u-.5)*-.02*pulse*smoothstep(.1,.8,length(cc));}
       vec3 c=px(q);float z=lz(q);
       if(ap>.0005||blur>.001){float co=clamp(abs(z-focus)/max(z,.1)*ap,0.,.022)+blur*.016;if(z<focus)co=clamp((focus-z)/max(z,.1)*ap*.7,0.,.020)+blur*.016;if(co>.0008){vec3 s=c;float w=1.;float j=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.0671,.00584))))*6.28;for(int i=0;i<28;i++){float f=sqrt((float(i)+.5)/28.);float an=float(i)*2.39996+j*.35;vec2 o=vec2(cos(an)/asp,sin(an))*f*co;float z2=lz(q+o);float c2=clamp(abs(z2-focus)/max(z2,.1)*ap,0.,.022)+blur*.016;float k=z2>z-.4?1.:smoothstep(f*co*.6,f*co,c2);vec3 b=px(q+o);k*=1.+min(max(b.r,b.g),6.)*.35;s+=b*k;w+=k;}c=s/w;}}
       float A=1.;if(aoOn>.5){A=texture2D(ao,q).r;A=mix(A,1.,smoothstep(40.,70.,z));float l=dot(c,vec3(.3,.6,.1));A=mix(A,1.,smoothstep(1.,5.,l));}
       c*=mix(vec3(1.),vec3(A),.9)+(1.-A)*vec3(.05,.02,.0);
       c+=texture2D(bl,q).rgb*bloom*.16;c+=texture2D(ry,q).rgb*rays*rayCol*.42;c*=exp_*tint;
       float vg=smoothstep(1.35,.25,length(cc*vec2(.85,1.)));c*=mix(.42,1.,vg);
       if(narrow>.001){float d=length(cc);c*=mix(1.,smoothstep(.62,.12,d),narrow);}
       c=aces(c*1.15);c=pow(c,vec3(1./2.2));float l=dot(c,vec3(.299,.587,.114));c=mix(vec3(l),c,sat);c=mix(vec3(.45),c,con);
       c+=vec3(-.006,.0,.012)*(1.-smoothstep(0.,.35,l))+vec3(.010,.004,-.010)*smoothstep(.5,1.,l);
       float g=fract(sin(dot(gl_FragCoord.xy+fract(time)*vec2(61.,37.),vec2(12.9898,78.233)))*43758.5453);c+=(g-.5)*.022*(1.-l*.6);
       c=mix(fadeCol,c,fade);gl_FragColor=vec4(clamp(c,0.,1.),1.);}`, { a: t(), dT: t(), ao: t(), bl: t(), ry: t(), res: { value: new T.Vector2() }, nf: { value: new T.Vector2() }, time: { value: 0 }, exp_: { value: 1 }, sat: { value: 1 }, con: { value: 1 }, rays: { value: 0 }, bloom: { value: 0 }, fade: { value: 1 }, focus: { value: 5 }, ap: { value: 0 }, aoOn: { value: 1 }, narrow: { value: 0 }, blur: { value: 0 }, pulse: { value: 0 }, tint: { value: V(1, 1, 1) }, fadeCol: { value: this.fadeCol }, rayCol: { value: V(1, 1, 1) } });
  }
  _pass(m, rt) { this.fs.material = m; this.r.setRenderTarget(rt); this.r.render(this.ps, this.pc); }
  update(dt) {
    this.time += dt; wind.value += dt; if (this._from) { this._lt += dt / this._ld; const k = Math.min(1, this._lt), s = k * k * (3 - 2 * k), a = this._from, b = this._to; for (const n in b) { const x = a[n] ?? b[n]; this.L[n] = Array.isArray(b[n]) ? b[n].map((v, i) => x[i] + (v - x[i]) * s) : typeof b[n] === 'number' ? x + (b[n] - x) * s : b[n]; } if (!('fl' in b)) this.L.fl = (a.fl || 0) * (1 - s); if (!b.night) this.L.night = 0; this.envT += dt; const e = this.envT > .5 || k >= 1; if (e) this.envT = 0; this._applyLight(e); if (k >= 1) this._from = null; }
  }
  render() {
    const r = this.r, c = this.cam, L = this.L, S = this.sun, d = FX.uSunDir.value; r.info.reset();
    // shadow camera follows the focus and snaps to texels so edges do not crawl
    const R = S.shadow.camera.right, tx = 2 * R / this.q.shadow, dir = new T.Vector3(d.x, d.y, d.z).normalize(), rt = new T.Vector3(0, 1, 0).cross(dir).normalize(), up = dir.clone().cross(rt), p = this.centre.clone(); const a = Math.round(p.dot(rt) / tx) * tx, b = Math.round(p.dot(up) / tx) * tx, e = p.dot(dir); p.set(0, 0, 0).addScaledVector(rt, a).addScaledVector(up, b).addScaledVector(dir, e); S.target.position.copy(p); S.position.copy(p).addScaledVector(dir, 110);
    r.shadowMap.autoUpdate = false; if (!this.q.alt || (this._sf = !this._sf)) r.shadowMap.needsUpdate = true; c.updateMatrixWorld(); r.setRenderTarget(this.rt); r.toneMapping = T.NoToneMapping; r.render(this.scene, c);
    const dT = this.rt.depthTexture, nf = [c.near, c.far];
    if (this.q.ao) { const u = this.mAO.uniforms; u.dT.value = dT; u.iP.value.copy(c.projectionMatrixInverse); u.P.value.copy(c.projectionMatrix); u.res.value.set(this.ao1.width, this.ao1.height); this._pass(this.mAO, this.ao1); const w = this.mAB.uniforms; w.a.value = this.ao1.texture; w.dT.value = dT; w.e.value.set(1 / this.ao1.width, 1 / this.ao1.height); w.nf.value.set(...nf); this._pass(this.mAB, this.ao2); }
    let src = this.rt; this.bl.forEach((t, i) => { const u = this.mDn.uniforms; u.a.value = src.texture; u.e.value.set(1 / src.width, 1 / src.height); u.first.value = i ? 0 : 1; this._pass(this.mDn, t); src = t; });
    r.autoClear = false; for (let i = this.bl.length - 1; i > 0; i--) { const u = this.mUp.uniforms; u.a.value = this.bl[i].texture; u.e.value.set(1 / this.bl[i].width, 1 / this.bl[i].height); this._pass(this.mUp, this.bl[i - 1]); } r.autoClear = true;
    // sun shafts
    const sp = new T.Vector3(d.x, d.y, d.z).normalize().multiplyScalar(500).add(c.position).project(c), f = c.getWorldDirection(new T.Vector3()).dot(dir), rk = L.rays * T.MathUtils.smoothstep(f, .15, .6), sv = [sp.x * .5 + .5, sp.y * .5 + .5];
    if (rk > .01) { const u = this.mRM.uniforms; u.a.value = this.rt.texture; u.dT.value = dT; u.s.value.set(...sv); u.asp.value = c.aspect; this._pass(this.mRM, this.ray); const w = this.mRB.uniforms; w.s.value.set(...sv); w.a.value = this.ray.texture; w.st.value = .075; this._pass(this.mRB, this.ray2); w.a.value = this.ray2.texture; w.st.value = .012; this._pass(this.mRB, this.ray); }
    const u = this.mF.uniforms; u.a.value = this.rt.texture; u.dT.value = dT; u.ao.value = this.ao2.texture; u.aoOn.value = this.q.ao; u.bl.value = this.bl[0].texture; u.ry.value = this.ray.texture; u.rays.value = rk > .01 ? rk : 0; Object.assign(u.rayCol.value, { x: L.sun[0], y: L.sun[1], z: L.sun[2] }); u.res.value.set(this.rw, this.rh); u.nf.value.set(...nf); u.time.value = this.time; u.exp_.value = L.exp; u.sat.value = L.sat; u.con.value = L.con; Object.assign(u.tint.value, { x: L.tint[0], y: L.tint[1], z: L.tint[2] }); u.bloom.value = L.bloom; u.fade.value = this.fade; u.focus.value = this.focus; u.ap.value = this.q.dof ? this.aperture : 0; u.narrow.value = this.narrow; u.blur.value = this.blur; u.pulse.value = this.pulse;
    this._pass(this.mF, null);
  }
}
