shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled;
// Danger zone: molten amber glass on the ground, thin bright border, fills from the source as the cast runs.
uniform vec4 color : source_color = vec4(0.95, 0.30, 0.08, 1.0);
uniform float progress = 0.0;
uniform int shape = 0; // 0 circle, 1 cone, 2 line, 3 donut
uniform float half_angle = 0.8; uniform float inner = 0.0; uniform float flash = 0.0;
varying vec3 lp; varying vec3 wp;
float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() { lp = VERTEX; wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float r; float e; float inside = 1.0; float m = length(vec2(length(dFdx(wp)), length(dFdy(wp)))); vec2 sc = vec2(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[2].xyz));
	if (shape == 2) { r = lp.z; e = min((0.5 - abs(lp.x)) * sc.x, min(r, 1.0 - r) * sc.y); inside = step(0.0, e); }
	else {
		r = length(lp.xz); e = (1.0 - r) * sc.y; inside = step(r, 1.0);
		if (shape == 1) { float a = abs(atan(lp.x, lp.z)); inside *= step(a, half_angle); e = min(e, (half_angle - a) * r * sc.y); }
		if (shape == 3) { inside *= step(inner, r); e = min(e, (r - inner) * sc.y); }
	}
	float rim = smoothstep(0.10 + m, 0.03, e); float glow = exp(-e * 2.2); float n = n2(wp.xz * 1.3 + TIME * 0.35) * 0.6 + n2(wp.xz * 3.1 - TIME * 0.5) * 0.4;
	float fill = smoothstep(progress + 0.01, progress - 0.01, r); float front = exp(-abs(r - progress) * sc.y * 3.0) * step(0.01, progress);
	float a = 0.20 + 0.16 * n + fill * 0.20 + glow * 0.25 + rim * 0.75 + front * 0.45 + flash * 0.3;
	ALBEDO = mix(color.rgb * (0.65 + 0.6 * n), vec3(1.0, 0.80, 0.45), clamp(rim * 0.8 + front * 0.6 + flash * 0.5, 0.0, 1.0)) * (1.0 + 0.8 * rim + flash);
	ALPHA = clamp(a, 0.0, 0.95) * inside * color.a;
}
