shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// Drawn crescent: white core, colour, dark inner edge, torn streaks as it fades. UV.x tail to head, UV.y inner to outer.
uniform vec4 color : source_color = vec4(1.0);
uniform float t = 0.5;
uniform float seed = 0.0;
float h1(float x) { return fract(sin(x * 91.7 + seed) * 4375.5); }
float n1(float x) { float i = floor(x), f = fract(x); return mix(h1(i), h1(i + 1.0), f * f * (3.0 - 2.0 * f)); }
void fragment() {
	float u = UV.x, v = UV.y; float head = t * 1.9; float k = (head - u) / 0.95;
	float w = pow(sin(3.14159 * clamp(u, 0.0, 1.0)), 0.55) * (1.0 - 0.72 * clamp(k, 0.0, 1.0));
	float x = (v - (1.0 - w)) / max(w, 0.001);
	float s = n1(v * 26.0) * 0.55 + n1(v * 61.0 + u * 2.0) * 0.45;
	float on = step(0.0, x) * step(0.0, k) * step(k * 1.15, 1.0 - s * 0.6);
	vec3 c = mix(color.rgb * vec3(0.42, 0.34, 0.55), color.rgb, smoothstep(0.02, 0.22, x));
	c = mix(c, vec3(1.0), smoothstep(0.62, 0.68, x) * (1.0 - smoothstep(0.88, 0.93, x)));
	ALBEDO = c * (1.0 + 0.5 * (1.0 - t)); ALPHA = on * smoothstep(1.0, 0.8, t);
}
