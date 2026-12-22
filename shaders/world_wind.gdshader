shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled, depth_draw_never;
// One drawn gust: a white line that travels along its ribbon and curls.
varying float seed;
void vertex() { seed = INSTANCE_CUSTOM.x; }
void fragment() { float h = fract(TIME * 0.22 + seed) * 2.2 - 0.6; float a = smoothstep(h - 0.5, h, UV.x) * smoothstep(h + 0.02, h, UV.x); a *= smoothstep(0.5, 0.15, abs(UV.y - 0.5)); ALBEDO = vec3(1.0); ALPHA = a * 0.55 * COLOR.a; }
