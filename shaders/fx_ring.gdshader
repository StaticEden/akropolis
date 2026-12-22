shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// Drawn shock ring on the ground with speed ticks.
uniform vec4 color : source_color = vec4(1.0);
uniform float t = 0.5;
varying vec2 p;
void vertex() { p = VERTEX.xz; }
float h1(float x) { return fract(sin(x * 57.3) * 4375.5); }
void fragment() {
	float r = length(p); float a = atan(p.y, p.x) / 6.28318 + 0.5; float e = 1.0 - pow(1.0 - t, 3.0);
	float th = 0.20 * (1.0 - t) + 0.012; float d = (e - r) / th; float ring = step(0.0, d) * step(d, 1.0);
	float cell = floor(a * 46.0); float tick = step(0.62, h1(cell)) * step(abs(fract(a * 46.0) - 0.5), 0.16 * (1.0 - t)) * step(r, e - th) * step(e - th - 0.34 * h1(cell + 9.0) * (1.0 - t), r);
	float fillv = step(r, e) * 0.16 * (1.0 - t);
	vec3 c = mix(vec3(1.0), color.rgb, smoothstep(0.25, 0.45, d)); c = mix(c, color.rgb * vec3(0.5, 0.42, 0.62), smoothstep(0.82, 0.92, d));
	ALBEDO = mix(color.rgb, c, ring) * 1.15; ALPHA = max(max(ring, tick), fillv) * smoothstep(1.0, 0.7, t);
}
