shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
// A thin magic circle that opens on the ground: two hairlines, a meander band, turning ticks, a soft shock front.
uniform vec4 color : source_color = vec4(1.0);
uniform float t = 0.5;
varying vec2 p;
void vertex() { p = VERTEX.xz; }
float line(float r, float at, float w) { return smoothstep(w, 0.0, abs(r - at)); }
void fragment() {
	float r = length(p); float a = atan(p.y, p.x); float e = 1.0 - pow(1.0 - clamp(t * 1.5, 0.0, 1.0), 3.0); float w = fwidth(r) * 1.4 + 0.004;
	float o = line(r, e * 0.97, w) + 0.7 * line(r, e * 0.80, w) + 0.5 * line(r, e * 0.36, w);
	float turn = a + TIME * 0.5; float n = 40.0; float c = fract(turn / 6.28318 * n); float y = (r / max(e, 0.01) - 0.83) / 0.11;
	float m = 0.0; if (y > 0.0 && y < 1.0) { m = max(step(abs(c - 0.12), 0.06) * step(y, 0.95), max(step(abs(y - 0.92), 0.07) * step(c, 0.72), max(step(abs(c - 0.66), 0.06) * step(0.35, y), step(abs(y - 0.40), 0.07) * step(0.38, c) * step(c, 0.72)))); }
	float tick = step(0.86, fract((a - TIME * 0.7) / 6.28318 * 24.0)) * step(e * 0.66, r) * step(r, e * 0.77);
	float front = smoothstep(e - 0.32, e, r) * step(r, e) * 0.35;
	float k = o * 1.3 + m * 0.7 + tick * 0.6 + front + 0.07 * step(r, e);
	ALBEDO = mix(color.rgb, vec3(1.0), clamp(o * 0.35, 0.0, 0.6)) * k * 1.7; ALPHA = smoothstep(1.0, 0.45, t);
}
