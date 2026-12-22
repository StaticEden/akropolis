shader_type canvas_item;
// Manga speed lines. mode 0: parallel streaks rushing along x; mode 1: focus lines around `center`.
uniform vec4 color_a : source_color = vec4(1.0, 0.45, 0.4, 1.0);
uniform vec4 color_b : source_color = vec4(0.16, 0.1, 0.35, 1.0);
uniform vec4 line : source_color = vec4(1.0);
uniform float amount = 0.5;
uniform float speed = 3.0;
uniform float aspect = 4.0;
uniform int mode = 0;
uniform vec2 center = vec2(0.5);
uniform float hole = 0.35;
uniform float time = 0.0;
uniform float alpha = 1.0;
uniform float base = 1.0; // 0 = lines only
float h(float n) { return fract(sin(n * 127.1) * 43758.5453); }
float streaks(vec2 p, float rows, float seed) {
	float r = floor(p.y * rows); float k = h(r + seed); float f = fract(p.y * rows);
	float x = fract(p.x * (0.35 + 0.5 * k) - time * speed * (0.5 + k) + k * 7.0);
	float len = 0.25 + 0.5 * h(r * 1.7 + seed);
	float body = smoothstep(0.0, 0.02, x) * (1.0 - smoothstep(len * 0.6, len, x));
	float thin = 0.5 * (1.0 - x / len);
	return step(1.0 - amount, h(r * 3.1 + seed)) * body * smoothstep(thin + 0.08, thin, abs(f - 0.5));
}
void fragment() {
	vec4 c;
	if (mode == 0) {
		float s = max(streaks(UV, 70.0, 1.0), max(streaks(UV + vec2(0.3, 0.013), 41.0, 9.0) * 0.85, streaks(UV + vec2(0.7, 0.03), 17.0, 23.0) * 0.45));
		float d = streaks(UV + vec2(0.1, 0.21), 29.0, 41.0);
		vec2 g = UV * vec2(aspect, 1.0) * 74.0; g = mat2(vec2(0.707, 0.707), vec2(-0.707, 0.707)) * g;
		float dots = smoothstep(0.02, -0.02, length(fract(g) - 0.5) - 0.62 * clamp((UV.y - 0.45) * 2.2, 0.0, 1.0));
		vec4 bg = mix(color_b, color_a, smoothstep(0.0, 1.0, 1.15 - UV.y * 0.9 - UV.x * 0.2));
		bg.rgb = mix(bg.rgb, color_b.rgb, dots * 0.55 + d * 0.5 * (1.0 - dots));
		c = mix(bg, line, s * line.a);
		c.a = mix(s * line.a, 1.0, base);
	} else {
		vec2 d = (UV - center) * vec2(aspect, 1.0); float a = atan(d.y, d.x) / 6.28318 + 0.5; float r = length(d);
		float t = floor(time * 14.0); float n = 90.0; float i = floor(a * n); float f = fract(a * n);
		float k = h(i + t * 13.0); float w = 0.5 * k; float start = hole + 0.3 * h(i * 2.3 + t);
		float s = step(1.0 - amount, h(i * 5.1 + t)) * smoothstep(start, start + 0.45, r) * smoothstep(w, w - 0.12, abs(f - 0.5));
		c = vec4(line.rgb, s * line.a);
	}
	c.a *= alpha; COLOR = c;
}
