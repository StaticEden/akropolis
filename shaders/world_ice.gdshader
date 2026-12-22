shader_type spatial;
// Old glacier ice: cloudy blue depth, cracks, a wet skin, snow on top.
#include "world_common.gdshaderinc"
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() {
	vec3 V = normalize(CAMERA_POSITION_WORLD - wp), n = normalize(wn); if (!FRONT_FACING) { n = -n; } vec3 gx = dFdx(wp) * 0.22, gy = dFdy(wp) * 0.22; Surf a = tri(L_ICE, wp * 0.22, n, gx, gy, vec3(1.0), 5.0, false); vec3 in_ = wp - V * 0.5; Surf b = tri(L_ROCK, in_ * 0.16 + 0.4, n, gx * 0.7, gy * 0.7, vec3(1.0), 5.0, false);
	float fr = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 2.5), veins = smoothstep(0.50, 0.85, b.h); vec3 c = mix(vec3(0.050, 0.19, 0.27), vec3(0.42, 0.60, 0.66), clamp(0.25 + n.y * 0.25 + veins * 0.45 + (a.h - 0.5) * 0.4, 0.0, 1.0)) * mix(vec3(1.0), COLOR.rgb * 1.6, 0.35); vec3 N = normalize(n + a.n * 0.35);
	float sn = smoothstep(0.35, 0.62, n.y + (a.h - 0.5) * 0.5) * (map_kind > 0.5 ? 0.0 : 1.0); c = mix(c, vec3(0.80, 0.84, 0.90), sn); NORMAL = normalize((VIEW_MATRIX * vec4(N, 0.0)).xyz); ALBEDO = c; ROUGHNESS = mix(0.10 + 0.25 * (1.0 - veins), 0.75, sn); SPECULAR = 0.5; BACKLIGHT = vec3(0.10, 0.32, 0.40) * (1.0 - sn); EMISSION = vec3(0.01, 0.045, 0.06) * (1.0 - sn) * (0.4 + fr);
}
