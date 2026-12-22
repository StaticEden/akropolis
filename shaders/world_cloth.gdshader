shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
#include "world_common.gdshaderinc"
varying vec3 wn;
void vertex() { vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float s = 1.0 - UV.y;   // glTF stores v upside down
	 vec2 g = wind_at(w, TIME); float r = sin(TIME * 2.6 + w.y * 1.7 + w.x * 1.1 + w.z * 0.9) + 0.5 * sin(TIME * 5.3 + w.y * 3.1 - w.x * 1.9); vec3 d = vec3(g.x * 0.14 + r * 0.06, r * 0.02, g.y * 0.14 + r * 0.06) * s; VERTEX += d * mat3(MODEL_MATRIX) / dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz); wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); }
void fragment() { vec3 c = COLOR.rgb; c = max(mix(vec3(dot(c, vec3(0.3, 0.6, 0.1))), c, 1.25), vec3(0.0)); ALBEDO = clamp(c * 1.04, vec3(0.0), vec3(0.96)); EMISSION = ALBEDO * shade(wn, mix(0.4, 1.0, COLOR.a)) * 1.08; ROUGHNESS = 1.0; SPECULAR = 0.0; }
void light() { float s = toon_ramp(abs(dot(NORMAL, LIGHT)) * 0.75 + 0.10, ATTENUATION, 0.22, 0.03, LIGHT_IS_DIRECTIONAL); DIFFUSE_LIGHT += LIGHT_COLOR / PI * s * LIT; }
