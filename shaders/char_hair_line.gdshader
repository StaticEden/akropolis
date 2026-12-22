shader_type spatial;
render_mode unshaded, cull_front, shadows_disabled, depth_draw_opaque;
// Ink line for hair: same as toon_outline plus the sway of char_hair, thinner towards the tips.
uniform vec4 line : source_color = vec4(0.16, 0.09, 0.14, 1.0);
uniform float width = 1.0;
uniform vec3 sway = vec3(0.0);
instance uniform float dissolve : instance_index(2) = 0.0;
void vertex() {
	vec3 ws = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz + sway * COLOR.a * COLOR.a;
	vec4 v = VIEW_MATRIX * vec4(ws, 1.0); vec3 n = normalize(MODELVIEW_NORMAL_MATRIX * NORMAL);
	float d = clamp(-v.z, 0.3, 40.0); float w = width * 0.0016 * clamp(d, 0.6, 7.0) * smoothstep(60.0, 20.0, d) * mix(1.0, 0.65, UV.x);
	v.xyz += normalize(vec3(n.xy, n.z * 0.3)) * w; vec4 p = PROJECTION_MATRIX * (IN_SHADOW_PASS ? v + vec4(0.0, 0.0, -0.30, 0.0) : v);
	if (!IN_SHADOW_PASS) { vec4 q = PROJECTION_MATRIX * (v + vec4(0.0, 0.0, -w * 2.0, 0.0)); p.z = q.z / q.w * p.w; } POSITION = p;
}
void fragment() { if (dissolve > 0.4) { discard; } ALBEDO = line.rgb; }
