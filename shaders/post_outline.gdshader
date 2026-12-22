shader_type spatial;
// Ink lines for the world: a full-screen quad that multiplies the picture where depth breaks. Violet ink, thin, gone in the distance.
render_mode unshaded, blend_mul, depth_test_disabled, depth_draw_never, cull_disabled, fog_disabled, shadows_disabled;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
#if CURRENT_RENDERER == RENDERER_FORWARD_PLUS
uniform sampler2D nr_tex : hint_normal_roughness_texture, filter_nearest, repeat_disable;
#endif
uniform vec3 ink : source_color = vec3(0.36, 0.24, 0.42);
uniform float strength = 0.85;
uniform float far_fade = 130.0;
uniform float use_normals = 1.0;
void vertex() { POSITION = vec4(VERTEX.xy * 2.0, 1.0, 1.0); }
float lin(vec2 uv, mat4 ip) { float z = texture(depth_tex, uv).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	z = z * 2.0 - 1.0;
#endif
	vec4 v = ip * vec4(uv * 2.0 - 1.0, z, 1.0); return clamp(-v.z / v.w, 0.0, 4000.0); }
void fragment() {
	vec2 px = max(1.0, VIEWPORT_SIZE.y / 1080.0) / VIEWPORT_SIZE; vec2 uv = SCREEN_UV; float d = lin(uv, INV_PROJECTION_MATRIX);
	float l = lin(uv - vec2(px.x, 0.0), INV_PROJECTION_MATRIX), r = lin(uv + vec2(px.x, 0.0), INV_PROJECTION_MATRIX), u = lin(uv - vec2(0.0, px.y), INV_PROJECTION_MATRIX), b = lin(uv + vec2(0.0, px.y), INV_PROJECTION_MATRIX);
	// second difference of 1/depth: zero on any flat surface, however steep, so only real edges draw
	float k = max(abs(1.0 / l + 1.0 / r - 2.0 / d), abs(1.0 / u + 1.0 / b - 2.0 / d)) * d; float near = min(d, min(min(l, r), min(u, b)));
	float e = smoothstep(0.045, 0.11, k) * smoothstep(far_fade, far_fade * 0.25, near) * smoothstep(0.4, 1.2, near);
#if CURRENT_RENDERER == RENDERER_FORWARD_PLUS
	if (use_normals > 0.5 && near < 45.0) { vec3 n0 = texture(nr_tex, uv).xyz * 2.0 - 1.0, n1 = texture(nr_tex, uv + vec2(px.x, 0.0)).xyz * 2.0 - 1.0, n2 = texture(nr_tex, uv + vec2(0.0, px.y)).xyz * 2.0 - 1.0; float q = 1.0 - min(dot(normalize(n0), normalize(n1)), dot(normalize(n0), normalize(n2))); e = max(e, smoothstep(0.30, 0.60, q) * 0.55 * smoothstep(45.0, 18.0, near)); }
#endif
	ALBEDO = mix(vec3(1.0), ink, e * strength); ALPHA = 1.0;
}
