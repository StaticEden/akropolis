shader_type spatial;
// Pale marble with grey veins and thin gold repairs. World-space, so any mesh can use it.
uniform vec3 base : source_color = vec3(0.86, 0.82, 0.75);
uniform vec3 vein : source_color = vec3(0.50, 0.46, 0.50);
uniform vec3 gold : source_color = vec3(0.90, 0.62, 0.25);
uniform float gold_amount = 0.0;
uniform float scale = 1.0;
varying vec3 wp;

float h31(vec3 p) { p = fract(p * 0.3183099 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vn(vec3 x) {
	vec3 i = floor(x); vec3 f = fract(x); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h31(i), h31(i + vec3(1, 0, 0)), f.x), mix(h31(i + vec3(0, 1, 0)), h31(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(h31(i + vec3(0, 0, 1)), h31(i + vec3(1, 0, 1)), f.x), mix(h31(i + vec3(0, 1, 1)), h31(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
float fbm(vec3 p) { float a = 0.5; float s = 0.0; for (int i = 0; i < 4; i++) { s += a * vn(p); p = p * 2.07 + 5.3; a *= 0.5; } return s; }

void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }

void fragment() {
	vec3 p = wp * scale;
	float n = fbm(p * 1.3);
	float v = 1.0 - abs(sin((p.x + p.z * 0.6 + p.y * 0.8) * 1.7 + n * 7.5));
	v = pow(v, 9.0);
	float cloud = fbm(p * 0.7 + 9.0);
	vec3 c = mix(base, base * vec3(0.84, 0.84, 0.90), smoothstep(0.35, 0.75, cloud));
	c = mix(c, vein, v * 0.55);
	float g = pow(1.0 - abs(sin((p.x * 0.7 - p.z) * 1.1 + fbm(p * 0.9 + 3.0) * 9.0)), 60.0) * gold_amount;
	ALBEDO = mix(c, gold, g);
	METALLIC = g;
	ROUGHNESS = mix(0.32 + cloud * 0.18, 0.25, g);
	SPECULAR = 0.55;
}
