shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never;
// Billboard particle drawn as a shape. 0 four-point glint, 1 cartoon puff, 2 soft orb with hard core
uniform vec4 color : source_color = vec4(1.0);
uniform int shape = 0;
varying float spin;
void vertex() {
	mat4 w = mat4(normalize(INV_VIEW_MATRIX[0]), normalize(INV_VIEW_MATRIX[1]), normalize(INV_VIEW_MATRIX[2]), MODEL_MATRIX[3]);
	float s = length(MODEL_MATRIX[0].xyz); MODELVIEW_MATRIX = VIEW_MATRIX * w * mat4(vec4(s, 0, 0, 0), vec4(0, s, 0, 0), vec4(0, 0, s, 0), vec4(0, 0, 0, 1));
}
void fragment() {
	vec2 q = UV * 2.0 - 1.0; float d;
	if (shape == 0) { d = pow(abs(q.x), 0.55) + pow(abs(q.y), 0.55); vec3 c = mix(vec3(1.0), color.rgb, smoothstep(0.42, 0.62, d)); ALBEDO = c * 1.35; ALPHA = 1.0 - smoothstep(0.93, 1.0, d); }
	else if (shape == 1) { d = length(q); vec3 c = mix(color.rgb, color.rgb * vec3(0.72, 0.68, 0.86), step(0.25, q.y * 0.8 - q.x * 0.35 + 0.1)); ALBEDO = c; ALPHA = 1.0 - smoothstep(0.90, 0.96, d); }
	else { d = length(q); ALBEDO = mix(vec3(1.0), color.rgb, smoothstep(0.30, 0.42, d)) * 1.3; ALPHA = mix(1.0, 0.45, smoothstep(0.52, 0.6, d)) * (1.0 - smoothstep(0.7, 1.0, d)); }
	ALPHA *= COLOR.a;
}
