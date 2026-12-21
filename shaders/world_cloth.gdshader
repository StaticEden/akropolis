shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
#include "world_common.gdshaderinc"
void vertex() { vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float s = UV.y; vec2 g = wind_at(w, TIME); float r = sin(TIME * 2.6 + w.y * 1.7 + w.x * 1.1 + w.z * 0.9) + 0.5 * sin(TIME * 5.3 + w.y * 3.1 - w.x * 1.9); vec3 d = vec3(g.x * 0.12 + r * 0.05, r * 0.02, g.y * 0.12 + r * 0.05) * s; VERTEX += d * mat3(MODEL_MATRIX) / dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz); }
void fragment() { vec3 c = COLOR.rgb * mix(0.72, 1.0, COLOR.a); ALBEDO = c * 1.02; ROUGHNESS = 0.92; SPECULAR = 0.15; BACKLIGHT = c * 0.45; AO = mix(1.0, COLOR.a, 0.6); }
