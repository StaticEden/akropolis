shader_type spatial;
render_mode unshaded, cull_disabled, depth_draw_never, shadows_disabled;
uniform vec4 color : source_color = vec4(1.0, 0.18, 0.30, 1.0);
uniform float progress = 0.0;
uniform int shape = 0; // 0 circle, 1 cone, 2 line
uniform float half_angle = 0.8;
uniform float inner = 0.0;
uniform float flash = 0.0;
varying vec3 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	float r; float edge = 1.0; float inside = 1.0;
	if (shape == 2) { r = lp.z; float e = min(min(0.5 - abs(lp.x), 1.0), 1.0); edge = smoothstep(0.0, 0.05, e); inside = step(0.0, e) * step(0.0, r) * step(r, 1.0); }
	else {
		r = length(lp.xz);
		inside = step(r, 1.0);
		if (shape == 1) { float a = abs(atan(lp.x, lp.z)); inside *= step(a, half_angle); edge = smoothstep(0.0, 0.05, (half_angle - a) * r); }
		if (shape == 3) { inside *= step(inner, r); edge = smoothstep(0.0, 0.05, r - inner); }
	}
	float rim = 1.0 - min(edge, smoothstep(0.0, 0.05, 1.0 - r));
	float fill = step(r, progress);
	float wave = smoothstep(0.06, 0.0, abs(r - progress));
	float stripes = 0.5 + 0.5 * sin((r * 26.0) - TIME * 5.0);
	float a = 0.24 + fill * 0.26 + step(0.5, stripes) * 0.07 + rim * 0.9 + wave * 0.7;
	ALBEDO = mix(color.rgb, vec3(1.0, 0.95, 0.85), clamp(rim * 0.55 + wave * 0.6 + flash * 0.45, 0.0, 1.0)) * (1.0 + flash);
	ALPHA = clamp(a, 0.0, 1.0) * inside * color.a;
}
