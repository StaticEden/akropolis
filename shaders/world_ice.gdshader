shader_type spatial;
#include "world_common.gdshaderinc"
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() {
	vec3 V = normalize(CAMERA_POSITION_WORLD - wp); vec3 n = normalize(wn); vec3 w = abs(n); vec2 u = w.x > w.z ? wp.zy : wp.xy; vec3 par = wp - V * 0.5; vec2 u2 = w.x > w.z ? par.zy : par.xy;
	vec3 t = texture(tex_alb, vec3(u * 0.35, 10.0)).rgb, t2 = texture(tex_alb, vec3(u2 * 0.22, 10.0)).rgb; vec3 nn = texture(tex_nrm, vec3(u * 0.35, 10.0)).xyz * 2.0 - 1.0;
	float fr = pow(1.0 - clamp(dot(n, V), 0.0, 1.0), 2.5); vec3 c = COLOR.rgb * (0.5 + t * 0.7 + t2 * 0.5);
	NORMAL = normalize((VIEW_MATRIX * vec4(normalize(n + vec3(nn.x, nn.y, nn.x) * 0.15), 0.0)).xyz); ALBEDO = c * 0.8; ROUGHNESS = 0.14; SPECULAR = 0.7; EMISSION = COLOR.rgb * (0.10 + 0.30 * t2.b * t2.b) + vec3(0.35, 0.65, 0.85) * fr * 0.45; RIM = 0.4;
}
