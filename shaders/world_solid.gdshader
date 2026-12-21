shader_type spatial;
// One material for every carved, plastered, wooden or cast thing. Vertex colour = tint, alpha = baked AO,
// UV.x = surface kind / 16. Detail comes from generated texture layers, projected on three axes in world space.
#include "world_common.gdshaderinc"
varying vec3 wp; varying vec3 wn; varying flat int kind; varying flat float own;
const float SC[14] = float[](0.30, 0.27, 0.8, 0.8, 0.9, 0.16, 0.30, 0.4, 0.35, 0.22, 0.3, 1.2, 0.8, 0.5);
const float LAY[14] = float[](0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0, 11.0, 3.0, 11.0);
const float NS[14] = float[](0.55, 0.7, 0.7, 0.9, 0.5, 1.3, 1.0, 0.8, 0.6, 0.5, 0.4, 0.6, 0.9, 0.12);
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); kind = int(floor(UV.x * 16.0)); own = hash21(floor(MODEL_MATRIX[3].xz * 2.0) + 0.5); }
void fragment() {
	int k = clamp(kind, 0, 13); vec3 n = normalize(wn); vec3 w = pow(abs(n), vec3(6.0)); w /= w.x + w.y + w.z;
	float s = SC[k], l = LAY[k]; vec3 p = wp * s; vec4 a = vec4(0.0); vec3 dn = vec3(0.0); float ro = 0.0;
	vec3 dx = dFdx(p), dy = dFdy(p);
	bool hz = k == 12;
	if (w.x > 0.03) { vec2 u = hz ? p.yz : p.zy; vec2 gx = hz ? dx.yz : dx.zy, gy = hz ? dy.yz : dy.zy; a += textureGrad(tex_alb, vec3(u, l), gx, gy) * w.x; vec3 t = textureGrad(tex_nrm, vec3(u, l), gx, gy).xyz; ro += t.z * w.x; t.xy = t.xy * 2.0 - 1.0; dn += (hz ? vec3(0.0, t.x, t.y) : vec3(0.0, t.y, t.x)) * w.x; }
	if (w.y > 0.03) { vec2 u = hz ? p.zx : p.xz; vec2 gx = hz ? dx.zx : dx.xz, gy = hz ? dy.zx : dy.xz; a += textureGrad(tex_alb, vec3(u, l), gx, gy) * w.y; vec3 t = textureGrad(tex_nrm, vec3(u, l), gx, gy).xyz; ro += t.z * w.y; t.xy = t.xy * 2.0 - 1.0; dn += (hz ? vec3(t.y, 0.0, t.x) : vec3(t.x, 0.0, t.y)) * w.y; }
	if (w.z > 0.03) { vec2 u = hz ? p.yx : p.xy; vec2 gx = hz ? dx.yx : dx.xy, gy = hz ? dy.yx : dy.xy; a += textureGrad(tex_alb, vec3(u, l), gx, gy) * w.z; vec3 t = textureGrad(tex_nrm, vec3(u, l), gx, gy).xyz; ro += t.z * w.z; t.xy = t.xy * 2.0 - 1.0; dn += (hz ? vec3(t.y, t.x, 0.0) : vec3(t.x, t.y, 0.0)) * w.z; }
	vec3 c = COLOR.rgb; float ao = COLOR.a;
	vec3 det = a.rgb * 2.0; if (k == 13) { det = vec3(1.0); ro = 0.7; } else { det = mix(vec3(1.0), det, k == 0 ? 1.35 : 1.15); }
	if (k == 1) { c *= mix(vec3(0.90, 0.84, 0.78), vec3(1.08, 1.03, 1.0), own); }  // neighbours never share exactly the same plaster
	c *= max(det, vec3(0.0));
	// large scale weathering: rain streaks and warm dust low down, darker in the baked creases
	float m = vnoise(wp.xz * 0.35 + wp.y * 0.13) * 0.6 + vnoise(vec2(wp.x + wp.z, wp.y * 0.22) * 1.6) * 0.4;
	c *= mix(0.90, 1.07, m); c = mix(c * vec3(0.60, 0.50, 0.44), c, smoothstep(0.05, 0.85, ao + (a.a - 0.5) * 0.35));
	float sn = snow_zone(wp) * smoothstep(0.45, 0.80, n.y + (a.a - 0.5) * 0.5 + dn.y * 0.2) * smoothstep(0.2, 0.55, ao);
	if (k != 9) { c = mix(c, vec3(0.80, 0.86, 0.95), sn); }
	vec3 N = normalize(n + dn * NS[k] * mix(1.0, 0.3, sn));
	NORMAL = normalize((VIEW_MATRIX * vec4(N, 0.0)).xyz);
	ALBEDO = clamp(c, vec3(0.0), vec3(0.94)); METALLIC = k == 4 ? 0.80 * (1.0 - sn) : 0.0; ROUGHNESS = clamp(mix(ro, 0.8, sn), 0.12, 1.0); SPECULAR = k == 0 ? 0.5 : 0.35;
	AO = mix(1.0, ao, 0.85); AO_LIGHT_AFFECT = 0.25;
}
