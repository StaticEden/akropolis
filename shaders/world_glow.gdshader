shader_type spatial;
uniform float lamp = 0.6;   // 0 noon, 1 night
varying vec3 wp;
void vertex() { wp = MODEL_MATRIX[3].xyz; }
void fragment() { float f = UV.y; float fl = f > 1.9 ? 0.88 + 0.12 * sin(TIME * 9.0 + wp.x * 3.0) * sin(TIME * 5.3 + wp.z) : 1.0; ALBEDO = COLOR.rgb * 0.7; ROUGHNESS = 0.35; EMISSION = COLOR.rgb * f * fl * mix(0.35, 2.4, lamp); }
