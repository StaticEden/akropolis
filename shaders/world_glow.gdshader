shader_type spatial;
render_mode ambient_light_disabled, specular_disabled, shadows_disabled;
uniform float lamp = 0.6;   // 0 noon, 1 night
varying vec3 wp;
void vertex() { wp = MODEL_MATRIX[3].xyz; }
void fragment() {
	float f = 1.0 - UV.y;   // glTF stores v upside down
	 float fl = f > 1.9 ? 0.88 + 0.12 * sin(TIME * 9.0 + wp.x * 3.0) * sin(TIME * 5.3 + wp.z) : 1.0;
	vec3 c = COLOR.rgb / max(max(COLOR.r, COLOR.g), max(COLOR.b, 0.05));   // keep the hue: brightness may never push a channel past the others
	float e = mix(1.02, 1.45, lamp) * min(f, 1.4) * fl; float core = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0) * 0.45 * lamp; ALBEDO = vec3(0.0); EMISSION = mix(c, vec3(1.0), core) * max(e, 0.60); ROUGHNESS = 1.0;
}
