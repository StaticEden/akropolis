shader_type spatial;
render_mode cull_disabled, shadows_disabled, depth_draw_never;
// A still sheet of dark water standing upright, stars far behind it, light only at the rim.
uniform vec3 col_a : source_color = vec3(0.10, 0.32, 0.46); uniform vec3 col_b : source_color = vec3(0.36, 0.72, 0.86); uniform float open = 1.0;
float h(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p); if (r > 1.0) { discard; } float a = atan(p.y, p.x); float w = n(p * 3.0 + TIME * 0.12) * 0.55 + n(p * 7.0 - TIME * 0.17) * 0.30 + n(p * 15.0 + TIME * 0.2) * 0.15; float rip = sin(r * 34.0 - TIME * 1.6 + w * 5.0) * 0.5 + 0.5; float rim = smoothstep(0.72, 1.0, r + (w - 0.5) * 0.16);
	vec2 q = (p + VIEW.xy * 0.4) * 9.0; float st = step(0.965, h(floor(q))) * smoothstep(0.35, 0.0, length(fract(q) - 0.5)); vec3 c = col_a * (0.10 + 0.55 * w * w) + col_b * (rim * rim * 1.6 + rip * 0.05 * (0.3 + r)) + vec3(0.8, 0.9, 1.0) * st * 0.7;
	ALBEDO = vec3(0.01); EMISSION = c * open; ROUGHNESS = 0.06; SPECULAR = 0.6; NORMAL = normalize(NORMAL + vec3(w - 0.5, rip - 0.5, 0.0) * 0.12); ALPHA = mix(0.90, 1.0, rim) * open;
}
