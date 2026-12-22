shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
#include "world_common.gdshaderinc"
varying vec3 wp; varying vec3 wn;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() {
	vec3 V = normalize(CAMERA_POSITION_WORLD - wp); vec3 n = normalize(wn); vec3 w = abs(n); vec2 u = w.y > 0.7 ? wp.xz : (w.x > w.z ? wp.zy : wp.xy);
	vec3 t = texture(tex_alb, vec3(u * 0.12, 10.0)).rgb; float fr = 1.0 - clamp(dot(n, V), 0.0, 1.0); vec3 c = mix(vec3(0.16, 0.52, 0.86), vec3(0.62, 0.90, 1.0), smoothstep(0.25, 0.32, n.y * 0.5 + 0.5)) * mix(vec3(1.0), COLOR.rgb + 0.35, 0.4) * t * 2.0;
	ALBEDO = clamp(c, vec3(0.0), vec3(0.96)); EMISSION = ALBEDO * shade(n, 1.0) * 1.05 + vec3(0.45, 0.85, 1.0) * (smoothstep(0.62, 0.66, fr) * 0.35) + vec3(0.8, 0.95, 1.0) * smoothstep(0.985, 0.99, sin(dot(wp, vec3(1.3, 2.1, 0.9)) * 0.9)) * 0.35;
}
void light() { float s = toon_ramp(dot(NORMAL, LIGHT), ATTENUATION, 0.10, 0.02, LIGHT_IS_DIRECTIONAL); vec3 h = normalize(LIGHT + VIEW); DIFFUSE_LIGHT += LIGHT_COLOR / PI * (s * LIT + smoothstep(0.93, 0.94, dot(NORMAL, h)) * 0.8 * step(0.3, ATTENUATION)); }
