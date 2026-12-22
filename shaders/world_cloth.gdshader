shader_type spatial;
render_mode cull_disabled;
// Heavy cloth: banners, awnings, sails, tents. UV.y = how loose it hangs.
#include "world_common.gdshaderinc"
varying vec3 wn; varying vec3 lp; varying float loose;
void vertex() { vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float s = 1.0 - UV.y; loose = s; vec2 g = wind_at(w, TIME); float r = sin(TIME * (1.9 + world_wind * 2.5) + w.y * 1.7 + w.x * 1.1 + w.z * 0.9) + 0.5 * sin(TIME * 4.3 + w.y * 3.1 - w.x * 1.9); vec3 d = vec3(g.x * 0.12 + r * 0.045, r * 0.015, g.y * 0.12 + r * 0.045) * s * (0.8 + world_wind); lp = VERTEX; VERTEX += d * mat3(MODEL_MATRIX) / dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz); wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() {
	vec3 n = abs(normalize(cross(dFdx(lp), dFdy(lp)) + 1e-9)); vec2 u = n.y > 0.75 ? lp.xz : (n.x > n.z ? lp.zy : lp.xy); u.y = -u.y; vec2 dx = dFdx(u) * 1.6, dy = dFdy(u) * 1.6; Surf s = layer(L_CLOTH, u * 1.6, dx, dy, vec3(1.0));
	float fade = vnoise(u * 0.9 + 3.0) * 0.6 + vnoise(u * 3.1) * 0.4; vec3 c = COLOR.rgb * mix(vec3(1.0), s.col, 0.5) * mix(0.78, 1.12, fade); c = mix(c, c * vec3(0.62, 0.55, 0.47), smoothstep(0.55, 0.85, vnoise(u * vec2(1.7, 0.6) + 9.0)) * 0.5); float r = 0.88; soak(c, r, wetness * 0.8, 0.8);
	vec3 T = normalize(dFdx(VERTEX)), B = normalize(dFdy(VERTEX)); NORMAL = normalize(NORMAL + (T * s.n.x - B * s.n.y) * 0.25); ALBEDO = c; ROUGHNESS = r; SPECULAR = 0.2; AO = mix(0.45, 1.0, COLOR.a); BACKLIGHT = c * 0.45;
}
