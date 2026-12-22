shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
// One material for every carved, plastered, wooden or cast thing. Vertex colour = tint, alpha = baked AO,
// UV.x = surface kind / 16. Painted layers are projected on three axes in world space.
#include "world_common.gdshaderinc"
uniform float lamp = 0.5;
varying vec3 wp; varying vec3 wn; varying flat int kind; varying flat float own; varying float br;
const float SC[14] = float[](0.22, 0.20, 0.55, 0.55, 0.6, 0.13, 0.30, 0.3, 0.25, 0.16, 0.3, 0.5, 0.55, 0.5);
const float LAY[14] = float[](0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 3.0, 11.0);
const float DET[14] = float[](0.9, 1.0, 1.25, 0.9, 0.8, 1.15, 1.1, 1.0, 1.0, 1.0, 1.0, 0.7, 0.9, 0.0);
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); kind = int(floor(UV.x * 16.0)); own = hash21(floor(MODEL_MATRIX[3].xz * 2.0) + 0.5); }
void fragment() {
	int k = clamp(kind, 0, 13); vec3 n = normalize(wn); vec3 w = pow(abs(n), vec3(8.0)); w /= w.x + w.y + w.z;
	float s = SC[k], l = LAY[k]; vec3 p = wp * s; vec4 a = vec4(0.0); vec3 dx = dFdx(p), dy = dFdy(p); bool hz = k == 12;
	if (w.x > 0.03) { a += textureGrad(tex_alb, vec3(hz ? p.yz : p.zy, l), hz ? dx.yz : dx.zy, hz ? dy.yz : dy.zy) * w.x; }
	if (w.y > 0.03) { a += textureGrad(tex_alb, vec3(hz ? p.zx : p.xz, l), hz ? dx.zx : dx.xz, hz ? dy.zx : dy.xz) * w.y; }
	if (w.z > 0.03) { a += textureGrad(tex_alb, vec3(hz ? p.yx : p.xy, l), hz ? dx.yx : dx.xy, hz ? dy.yx : dy.xy) * w.z; }
	a /= max(a.a * 0.0 + (w.x > 0.03 ? w.x : 0.0) + (w.y > 0.03 ? w.y : 0.0) + (w.z > 0.03 ? w.z : 0.0), 0.01);
	vec3 c = COLOR.rgb; float ao = COLOR.a; br = a.a - 0.5;
	c = pow(max(mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, 1.12), vec3(0.0)), vec3(0.84));   // clean, light anime palette: lifts the darks
	if (k == 0) { c *= vec3(1.0, 0.965, 0.90); }
	if (k == 5) { c = to_lin(cliff_col(wp, br)) * mix(vec3(1.0), c / max(max(c.r, max(c.g, c.b)), 0.01), 0.25); }
	if (k == 3 || k == 12) { c = pow(c, vec3(0.70)) * vec3(1.08, 1.0, 0.98); }   // wood never goes near black
	if (k == 1) { c = pow(c, vec3(0.62)) * vec3(1.0, 0.96, 0.94); c *= mix(vec3(0.95, 0.90, 0.90), vec3(1.10, 1.05, 1.0), own); }
	c *= mix(vec3(1.0), a.rgb * 2.0, DET[k] * mix(1.0, 0.55, smoothstep(25.0, 110.0, distance(CAMERA_POSITION_WORLD, wp))));
	// one soft wash per surface: warm high up, cooler and deeper near the ground
	float m = vnoise(wp.xz * 0.22 + wp.y * 0.10); c *= mix(vec3(0.94, 0.95, 1.02), vec3(1.05, 1.02, 0.97), smoothstep(0.42, 0.58, m + br * 0.25));
	float crease = smoothstep(0.30, 0.42, ao + br * 0.18); c *= mix(vec3(0.74, 0.62, 0.74), vec3(1.0), crease);
	float sn = snow_zone(wp) * smoothstep(0.50, 0.62, n.y + br * 0.35) * smoothstep(0.2, 0.55, ao); if (k == 9) { sn = 0.0; }
	c = mix(c, vec3(0.90, 0.94, 1.0), sn);
	if (map_kind > 0.5 && map_kind < 1.5 && k == 5) { float g = smoothstep(0.62, 0.72, n.y + br * 0.4); c = mix(c, meadow(wp.xz, br), g); }
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); ALBEDO = clamp(c * 0.90, vec3(0.0), vec3(0.84, 0.81, 0.76) + sn * vec3(0.0, 0.05, 0.12));
	EMISSION = ALBEDO * shade(n, ao);
	METALLIC = k == 4 ? 1.0 - sn : 0.0; ROUGHNESS = 0.9; SPECULAR = 0.0;
}
void light() {
	float s = toon_ramp(dot(NORMAL, LIGHT) + br * 0.10, ATTENUATION, 0.10, 0.03, LIGHT_IS_DIRECTIONAL); vec3 L = LIGHT_COLOR / PI; DIFFUSE_LIGHT += L * s * LIT;
	if (METALLIC > 0.5) { vec3 h = normalize(LIGHT + VIEW); float nh = clamp(dot(NORMAL, h), 0.0, 1.0); DIFFUSE_LIGHT += L * (smoothstep(0.90, 0.92, nh) * 0.9 + smoothstep(0.60, 0.64, nh) * (1.0 - smoothstep(0.74, 0.78, nh)) * 0.35) * step(0.3, ATTENUATION); }
}
