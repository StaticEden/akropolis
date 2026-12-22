shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled, depth_draw_never;
// A window of sky: turning petals of light with a bright rim. UV 0..1 across the disc.
uniform vec3 col_a : source_color = vec3(0.30, 0.75, 1.0); uniform vec3 col_b : source_color = vec3(1.0, 0.62, 0.86); uniform float open = 1.0;
float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p), a = atan(p.y, p.x); if (r > 1.0) { discard; } float sw = a + r * 3.2 - TIME * 0.5; float arm = sin(sw * 5.0) * 0.5 + 0.5; float nn = n(vec2(cos(sw), sin(sw)) * 2.0 + r * 3.0 - TIME * 0.3);
	vec3 c = mix(col_a, col_b, smoothstep(0.45, 0.55, arm * 0.6 + nn * 0.4)); c = mix(c, vec3(1.0), smoothstep(0.60, 0.64, nn * 0.6 + (1.0 - r) * 0.55)); c = mix(c, vec3(1.0), smoothstep(0.90, 0.93, r)); float star = step(0.985, h(floor(p * 14.0 + TIME * 0.4))) * step(0.2, 1.0 - r); c += star;
	ALBEDO = c * 1.15; ALPHA = mix(0.72, 1.0, smoothstep(0.86, 0.92, r)) * open;
}
