shader_type spatial;
render_mode shadows_disabled;
// Lamp glass, embers, windows. 1-UV.y = brightness, above 1.9 it flickers like fire.
uniform float lamp = 0.6;   // 0 noon, 1 night
varying vec3 wp;
void vertex() { wp = MODEL_MATRIX[3].xyz; }
void fragment() {
	float f = 1.0 - UV.y; float fl = f > 1.9 ? 0.80 + 0.20 * sin(TIME * 9.0 + wp.x * 3.0) * sin(TIME * 5.3 + wp.z) : 1.0; vec3 c = COLOR.rgb / max(max(COLOR.r, COLOR.g), max(COLOR.b, 0.05)); c *= c;
	float core = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 1.5); float e = mix(0.02, 5.5, lamp) * min(f, 2.2) * fl; ALBEDO = mix(vec3(0.045, 0.045, 0.045), c * 0.25, 0.25); EMISSION = mix(c, vec3(1.0, 0.85, 0.62), core * 0.4) * e * (0.35 + 0.65 * core); ROUGHNESS = 0.18; SPECULAR = 0.5;
}
