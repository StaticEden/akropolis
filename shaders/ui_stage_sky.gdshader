shader_type sky;
// Golden dusk with a flat sea below the horizon, for the character creation stage.
void sky() {
	vec3 d = EYEDIR;
	float t = clamp(d.y, 0.0, 1.0);
	vec3 c = mix(vec3(1.0, 0.70, 0.42), vec3(0.80, 0.42, 0.34), smoothstep(0.0, 0.13, t));
	c = mix(c, vec3(0.36, 0.23, 0.42), smoothstep(0.09, 0.38, t));
	c = mix(c, vec3(0.10, 0.10, 0.24), smoothstep(0.32, 0.9, t));
	if (d.y < 0.0) {
		float k = clamp(-d.y * 5.0, 0.0, 1.0);
		c = mix(vec3(0.66, 0.42, 0.36), vec3(0.03, 0.13, 0.19), sqrt(k));
		float gx = d.x / max(-d.z, 0.05) - 0.19;
		c += vec3(1.0, 0.62, 0.34) * exp(-gx * gx * 160.0) * (0.55 + 0.45 * sin(d.y * 900.0 + sin(d.x * 160.0) * 3.0)) * exp(d.y * 9.0) * 0.8;
	}
	vec3 s = normalize(vec3(0.19, 0.075, -1.0));
	float a = max(dot(d, s), 0.0);
	c += vec3(1.0, 0.70, 0.40) * (smoothstep(0.9988, 0.9992, a) * 2.0 + pow(a, 60.0) * 0.40 + pow(a, 8.0) * 0.12);
	COLOR = c;
}
