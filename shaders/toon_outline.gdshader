shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, depth_draw_opaque;
// Inverted hull. Constant width on screen up close, thinner far away. Vertex colour alpha may scale it (1 = full).
uniform vec4 line : source_color = vec4(0.16, 0.09, 0.14, 1.0);
uniform float width = 1.0;
instance uniform float dissolve : instance_index(2) = 0.0;
void vertex() {
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0); vec3 n = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);
	float d = clamp(-v.z, 0.3, 40.0); float w = width * 0.0016 * clamp(d, 0.6, 7.0) * smoothstep(60.0, 20.0, d);
	v.xyz += normalize(vec3(n.xy, n.z * 0.3)) * w; POSITION = PROJECTION_MATRIX * v;
}
void fragment() { if (dissolve > 0.4) { discard; } ALBEDO = line.rgb; }
