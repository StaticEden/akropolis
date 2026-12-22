shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
// Blade trail: a hot thin edge, streaming energy behind it that breaks into wisps. UV.x tail to head, UV.y inner to outer.
uniform vec4 color : source_color = vec4(1.0);
uniform float t = 0.5; uniform float seed = 0.0;
float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45) + seed * 0.013); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	float u = UV.x, v = UV.y; float head = t * 1.8; float k = (head - u) / 0.85; float on = step(0.0, k) * smoothstep(1.0, 0.25, k);
	float w = pow(max(sin(3.14159 * clamp(u, 0.0, 1.0)), 0.0), 0.6); float x = clamp((v - (1.0 - w)) / max(w, 0.001), 0.0, 1.0) * step(1.0 - w, v);
	float s = n2(vec2(u * 5.0 - t * 3.0, v * 26.0)) * 0.6 + n2(vec2(u * 12.0 - t * 6.0, v * 60.0)) * 0.4; float body = smoothstep(k * 0.9, k * 0.9 + 0.35, s) * pow(x, 1.7);
	float edge = smoothstep(0.90, 0.985, x) * smoothstep(1.0, 0.99, x) * (1.0 - k * 0.7);
	ALBEDO = color.rgb * body * 1.5 + mix(color.rgb, vec3(1.0), 0.75) * edge * 3.0; ALPHA = on * smoothstep(1.0, 0.65, t);
}
