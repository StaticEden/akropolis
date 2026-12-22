shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// Soft dust and smoke with rolling noise; lit only by its own colour so keep it dim.
uniform vec4 color : source_color = vec4(0.5, 0.46, 0.4, 0.35);
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
varying float id;
float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() {
	mat4 w = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
	float s = length(MODEL_MATRIX[0].xyz); id = fract(float(INSTANCE_ID) * 0.6180) * 40.0; MODELVIEW_MATRIX = VIEW_MATRIX * w * mat4(vec4(s, 0, 0, 0), vec4(0, s, 0, 0), vec4(0, 0, s, 0), vec4(0, 0, 0, 1));
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0; float d = length(q); float n = n2(q * 1.6 + id + TIME * 0.2) * 0.55 + n2(q * 3.7 + id * 2.0 - TIME * 0.3) * 0.3 + n2(q * 8.0 + id) * 0.15;
	float z = texture(depth_tex, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, z, 1.0); float soft = clamp((-v.z / v.w + VERTEX.z) * 2.5, 0.0, 1.0);
	ALBEDO = color.rgb * (0.75 + 0.5 * n); ALPHA = color.a * smoothstep(0.35, 0.75, n + 0.45 - d * 0.75) * smoothstep(1.0, 0.6, d) * COLOR.a * soft;
}
