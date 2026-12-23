shader_type spatial;
// One material for every carved, plastered, wooden or cast thing. Vertex colour = palette colour, alpha = baked occlusion, UV.x = surface kind / 32.
// Scanned layers are projected on three axes in world space; dirt gathers in creases, convex edges are worn bright, moss and snow lie on top.
#include "world_common.gdshaderinc"
varying vec3 wp; varying vec3 wn; varying flat int kind; varying flat float own;
//                          0 stone  plaster terra  wood  metal  rock  pave  path  grass snow  ice   cloth woodh plain ashlar castle thatch moss slab  tile  bark  cobble
const float SC[22] = float[](0.42,   0.30,   0.80,  0.70, 0.80,  0.16, 0.33, 0.30, 0.25, 0.20, 0.25, 1.40, 0.70, 0.5,  0.42,  0.36,  0.50,  0.30, 0.30, 0.42, 0.60, 0.50);
const float LAY[22] = float[](0.0,   1.0,    2.0,   3.0,  4.0,   5.0,  6.0,  7.0,  8.0,  9.0,  10.0, 11.0, 3.0,  0.0,  14.0,  15.0,  16.0,  17.0, 18.0, 19.0, 20.0, 21.0);
const float DET[22] = float[](0.85,  0.62,   0.80,  0.90, 0.75,  1.00, 1.00, 1.00, 1.00, 1.00, 0.80, 0.55, 0.90, 0.12, 0.95,  0.95,  1.00,  1.00, 1.00, 0.90, 1.00, 1.00);
const float BUMP[22] = float[](0.75, 0.60,   0.80,  0.90, 0.45,  1.10, 1.00, 1.00, 1.00, 0.80, 0.70, 0.60, 0.90, 0.10, 1.10,  1.10,  1.00,  1.00, 0.80, 0.80, 1.10, 1.00);
const float PORE[22] = float[](0.85, 0.90,   0.80,  0.70, 0.0,   0.80, 0.80, 1.00, 1.00, 0.2,  0.1,  1.00, 0.70, 0.5,  0.90,  0.90,  1.00,  1.00, 0.10, 0.30, 0.90, 0.80);
uniform float moss_amount = 0.35;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); kind = int(floor(UV.x * 32.0)); own = hash21(floor(MODEL_MATRIX[3].xz * 2.0) + 0.5); }
void fragment() {
	int k = clamp(kind, 0, 21); vec3 n = normalize(wn); if (!FRONT_FACING) { n = -n; } float dist = distance(CAMERA_POSITION_WORLD, wp);
	vec3 gx = dFdx(wp), gy = dFdy(wp), nx = dFdx(n), ny = dFdy(n); float px2 = dot(gx, gx) + dot(gy, gy); float curv = (dot(nx, gx) + dot(ny, gy)) / max(px2, 1e-7);
	float s = SC[k]; vec3 p = wp * s + own * vec3(3.7, 0.0, 5.3); vec3 tint = COLOR.rgb; float ao = COLOR.a;
	Surf f = tri(LAY[k], p, n, gx * s, gy * s, vec3(1.0), 6.0, k == 12);
	// large soft variation so that no wall is one flat colour
	float m1 = fbm(wp.xz * 0.16 + wp.y * 0.11 + own * 9.0), m2 = vnoise(vec2(wp.x + wp.z, wp.y * 0.55) * 0.9 + own * 5.0); bool stone = k == 0 || k == 1 || k == 5 || k == 14 || k == 15 || k == 6 || k == 21;
	vec3 c = tint * mix(vec3(1.0), f.col, DET[k]); c *= mix(0.84, 1.14, m1); if (stone) { c *= mix(vec3(0.95, 0.99, 1.05), vec3(1.05, 1.0, 0.93), m2); }
	float rough = clamp(mix(0.75, f.rough, 0.9), 0.05, 1.0), metal = 0.0, spec = 0.5; if (k == 13) { rough = 0.62; } if (k == 11) { rough = 0.92; spec = 0.25; }
	float polish = k == 0 ? smoothstep(0.11, 0.05, dot(tint, vec3(0.3, 0.6, 0.1))) : 0.0; rough = mix(rough, 0.13 + 0.10 * m1, polish);   // dark stone is polished
	vec3 N = normalize(n + f.n * BUMP[k] * (1.0 - 0.85 * polish) * smoothstep(90.0, 25.0, dist));
	float grain = f.h - 0.5;
	// worn edges
	float wear = smoothstep(3.0, 16.0, curv) * smoothstep(-0.25, 0.25, grain + m2 - 0.5) * smoothstep(0.0025, 0.0004, px2);
	if (k == 4) {
		float lum = dot(tint, vec3(0.3, 0.6, 0.1)); metal = 1.0; float tar = smoothstep(0.35, 0.75, m1 * 0.6 + (1.0 - f.rough) * 0.3 + (1.0 - ao) * 0.6); float br = smoothstep(0.02, 0.10, tint.r - tint.b);   // bronze goes brown and green, iron stays dark
		c = mix(c, mix(c * 0.45, vec3(0.055, 0.085, 0.070), 0.45 * br), tar * 0.85); metal = mix(1.0, 0.55, tar); rough = mix(0.30, 0.62, clamp(tar + grain * 0.5, 0.0, 1.0)); c = mix(c, c * 1.9 + 0.05, wear * 0.7); rough = mix(rough, 0.26, wear * 0.6);
	} else { c = mix(c, c * 1.22 + 0.035, wear * 0.65); }
	// dirt in creases and running down
	float crease = clamp((1.0 - ao) * 1.15 + (m2 - 0.5) * 0.30 - grain * 0.30, 0.0, 1.0); float dirt = smoothstep(0.38, 1.05, crease); c = mix(c, c * vec3(0.40, 0.355, 0.30), dirt * (k == 4 ? 0.5 : 0.80)); rough = mix(rough, 0.92, dirt * 0.6);
	if (stone) { float run = vnoise(vec2((wp.x + wp.z) * 2.6, wp.y * 0.22 + own * 7.0)) * vnoise(vec2((wp.x - wp.z) * 0.7, 3.0)); c *= 1.0 - 0.22 * smoothstep(0.34, 0.66, run) * (1.0 - abs(n.y)); }
	// moss on tops and in damp corners
	if (stone || k == 2 || k == 20 || k == 16) { float up = smoothstep(0.15, 0.85, n.y); float mo = smoothstep(0.60, 0.80, vnoise(wp.xz * 0.35 + wp.y * 0.2) * 0.55 + up * 0.22 + (1.0 - ao) * 0.25 + grain * 0.18 + moss_amount * 0.35); mo *= smoothstep(0.0, 0.25, moss_amount); c = mix(c, vec3(0.085, 0.105, 0.030) * (0.7 + 0.8 * f.h), mo * 0.85); rough = mix(rough, 0.95, mo); }
	float wet = wetness * mix(0.55, 1.0, smoothstep(-0.2, 0.5, n.y)) * smoothstep(0.15, 0.6, ao); soak(c, rough, wet, PORE[k]); if (k == 4) { rough = mix(rough, 0.18, wet * 0.5); }
	float sn = snow_zone(wp) * smoothstep(0.42, 0.66, n.y + grain * 0.35) * smoothstep(0.15, 0.55, ao); if (k == 9) { sn = 0.0; }
	if (sn > 0.0) { c = mix(c, vec3(0.64, 0.67, 0.72), sn); rough = mix(rough, 0.72, sn); metal *= 1.0 - sn; N = normalize(mix(N, n, sn * 0.7)); }
	NORMAL = normalize((VIEW_MATRIX * vec4(N, 0.0)).xyz); ALBEDO = clamp(c, vec3(0.0), vec3(0.88)); ROUGHNESS = clamp(rough, 0.06, 1.0); METALLIC = metal; SPECULAR = spec; AO = mix(1.0, ao, 0.85) * mix(1.0, f.ao, 0.7); AO_LIGHT_AFFECT = 0.18;
}
