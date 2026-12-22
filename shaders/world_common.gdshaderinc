// Shared by the world shaders: scanned layers, wetness, snow, wind. Physically based, lit by the engine.
global uniform float wetness;            // 0 dry .. 1 soaked (rain), set by MapBase.set_weather
global uniform float world_wind;         // 0 calm .. 1 storm
uniform sampler2DArray pbr_a : filter_linear_mipmap_anisotropic, repeat_enable;   // sqrt(colour / mean / 4), height
uniform sampler2DArray pbr_n : filter_linear_mipmap_anisotropic, repeat_enable;   // normal xy, roughness, occlusion
uniform float map_kind = 0.0;            // 0 Akropolis, 1 Skylands, 2 Eclipse Palace
const float L_LIME = 0.0, L_PLASTER = 1.0, L_TERRA = 2.0, L_WOOD = 3.0, L_METAL = 4.0, L_ROCK = 5.0, L_PAVE = 6.0, L_PATH = 7.0, L_GRASS = 8.0, L_SNOW = 9.0, L_ICE = 10.0, L_CLOTH = 11.0, L_LITTER = 12.0, L_SAND = 13.0, L_ASHLAR = 14.0, L_CASTLE = 15.0, L_THATCH = 16.0, L_MOSS = 17.0, L_SLAB = 18.0, L_TILE = 19.0, L_BARK = 20.0, L_COBBLE = 21.0, L_PALM = 22.0, L_RIPPLE = 23.0;
float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x), mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y); }
float fbm(vec2 p) { return vnoise(p) * 0.5 + vnoise(p * 2.13 + 7.1) * 0.3 + vnoise(p * 4.7 + 3.3) * 0.2; }
// snow lying on top of things: north of the city, more with height; the high isles get a dusting only on their tops
float snow_zone(vec3 w) { if (map_kind > 0.5) { return 0.0; } return clamp(smoothstep(-104.0, -170.0, w.z + (vnoise(w.xz * 0.05) - 0.5) * 34.0) + smoothstep(66.0, 90.0, w.y) * smoothstep(80.0, 20.0, w.z), 0.0, 1.0); }
vec2 wind_at(vec3 w, float t) { float g = 0.45 + 0.40 * sin(t * 0.7 + w.x * 0.05 + w.z * 0.035) + 0.30 * sin(t * 1.9 + w.x * 0.21 - w.z * 0.16); return vec2(0.85, 0.40) * g * (0.45 + 1.9 * world_wind); }
vec3 unpack_col(vec3 c) { return c * c * 4.0; }
struct Surf { vec3 col; float h; vec3 n; float rough; float ao; };
// one planar layer. uv in tiles, dx/dy its derivatives. n is an offset for the world normal: x along u, y against v
Surf layer(float l, vec2 uv, vec2 dx, vec2 dy, vec3 tint) { vec4 a = textureGrad(pbr_a, vec3(uv, l), dx, dy), b = textureGrad(pbr_n, vec3(uv, l), dx, dy); Surf s; s.col = unpack_col(a.rgb) * tint; s.h = a.a; s.n = vec3(b.rg * 2.0 - 1.0, 0.0); s.rough = b.b; s.ao = b.a; return s; }
// triplanar layer in world space, walls keep their up direction
Surf tri(float l, vec3 p, vec3 n, vec3 dx, vec3 dy, vec3 tint, float sharp, bool lay) {
	vec3 w = pow(abs(n), vec3(sharp)); w /= w.x + w.y + w.z; w = max(w - 0.04, 0.0); w /= w.x + w.y + w.z; Surf s; s.col = vec3(0.0); s.h = 0.0; s.n = vec3(0.0); s.rough = 0.0; s.ao = 0.0; vec4 a, b; vec2 q;
	if (w.x > 0.0) { vec3 u = lay ? vec3(p.y, p.z, l) : vec3(p.z, -p.y, l); vec2 ux = lay ? dx.yz : vec2(dx.z, -dx.y), uy = lay ? dy.yz : vec2(dy.z, -dy.y); a = textureGrad(pbr_a, u, ux, uy); b = textureGrad(pbr_n, u, ux, uy); q = b.rg * 2.0 - 1.0; s.col += a.rgb * a.rgb * w.x; s.h += a.a * w.x; s.rough += b.b * w.x; s.ao += b.a * w.x; s.n += (lay ? vec3(0.0, q.x, -q.y) : vec3(0.0, q.y, q.x)) * w.x; }
	if (w.y > 0.0) { vec3 u = lay ? vec3(p.z, p.x, l) : vec3(p.x, p.z, l); vec2 ux = lay ? dx.zx : dx.xz, uy = lay ? dy.zx : dy.xz; a = textureGrad(pbr_a, u, ux, uy); b = textureGrad(pbr_n, u, ux, uy); q = b.rg * 2.0 - 1.0; s.col += a.rgb * a.rgb * w.y; s.h += a.a * w.y; s.rough += b.b * w.y; s.ao += b.a * w.y; s.n += (lay ? vec3(-q.y, 0.0, q.x) : vec3(q.x, 0.0, -q.y)) * w.y; }
	if (w.z > 0.0) { vec3 u = lay ? vec3(p.y, p.x, l) : vec3(p.x, -p.y, l); vec2 ux = lay ? dx.yx : vec2(dx.x, -dx.y), uy = lay ? dy.yx : vec2(dy.x, -dy.y); a = textureGrad(pbr_a, u, ux, uy); b = textureGrad(pbr_n, u, ux, uy); q = b.rg * 2.0 - 1.0; s.col += a.rgb * a.rgb * w.z; s.h += a.a * w.z; s.rough += b.b * w.z; s.ao += b.a * w.z; s.n += (lay ? vec3(-q.y, q.x, 0.0) : vec3(q.x, q.y, 0.0)) * w.z; }
	s.col *= 4.0 * tint; return s;
}
// soaked surfaces: darker where they drink water, glossier everywhere
void soak(inout vec3 c, inout float r, float wet, float porous) { c *= mix(1.0, mix(0.86, 0.50, porous), wet); r = mix(r, mix(0.10, 0.34, porous), wet * 0.85); }
