shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never;
// Billboard light: 0 small hot ember, 2 orb of energy with a churning edge, 3 lens glint
uniform vec4 color : source_color = vec4(1.0);
uniform int shape = 0;
varying float id;
float h2(vec2 p) { p = fract(p * vec2(123.34, 345.45)); p += dot(p, p + 34.345); return fract(p.x * p.y); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h2(i), h2(i + vec2(1, 0)), f.x), mix(h2(i + vec2(0, 1)), h2(i + vec2(1, 1)), f.x), f.y); }
void vertex() {
	mat4 w = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
	float s = length(MODEL_MATRIX[0].xyz); id = fract(float(INSTANCE_ID) * 0.6180); MODELVIEW_MATRIX = VIEW_MATRIX * w * mat4(vec4(s, 0, 0, 0), vec4(0, s, 0, 0), vec4(0, 0, s, 0), vec4(0, 0, 0, 1));
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0; float d = length(q);
	if (shape == 0) { float g = exp(-d * d * 60.0) * 3.0 + exp(-d * 7.0) * 0.6; ALBEDO = mix(color.rgb, vec3(1.0), clamp(g * 0.22, 0.0, 0.7)) * g * (0.6 + 0.8 * id); }
	else if (shape == 2) { float n = n2(q * 3.5 + TIME * 3.0) * 0.6 + n2(q * 8.0 - TIME * 4.0) * 0.4; float g = exp(-d * d * 16.0) * 3.0 + smoothstep(0.9, 0.25, d + n * 0.35) * 0.9; ALBEDO = mix(color.rgb, vec3(1.0), exp(-d * d * 26.0) * 0.8) * g; }
	else { float g = exp(-abs(q.y) * 38.0) * exp(-abs(q.x) * 3.2) + exp(-abs(q.x) * 38.0) * exp(-abs(q.y) * 5.0) * 0.7 + exp(-d * d * 40.0) * 1.6; ALBEDO = mix(color.rgb, vec3(1.0), 0.5) * g * 1.8; }
	ALPHA = smoothstep(1.0, 0.8, d) * COLOR.a;
}
