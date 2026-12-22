shader_type spatial;
render_mode unshaded, blend_mix, depth_draw_never, shadows_disabled, cull_disabled, fog_disabled;
// Turning colour burst that stands behind the hero on the creation stage.
uniform vec4 tint : source_color = vec4(1.0, 0.5, 0.4, 1.0);
uniform float power = 0.0; // 0 = resting halo, 1 = full burst
void fragment() {
	vec2 d = UV - vec2(0.5); float r = length(d) * 2.0; float a = atan(d.y, d.x);
	float ray = step(0.5, fract(a / 6.28318 * 12.0 + TIME * 0.03));
	float edge = 0.52 + 0.42 * power;
	float disc = smoothstep(edge, edge - 0.012, r);
	float ring = smoothstep(edge + 0.03, edge + 0.036, r) * smoothstep(edge + 0.056, edge + 0.05, r);
	vec2 g = mat2(vec2(0.707, 0.707), vec2(-0.707, 0.707)) * (UV * 58.0);
	float dots = smoothstep(0.02, -0.02, length(fract(g) - 0.5) - 0.55 * clamp(r * 1.3 - 0.35, 0.0, 1.0));
	vec3 c = mix(tint.rgb, mix(tint.rgb, vec3(1.0), 0.55), ray);
	c = mix(c, tint.rgb * 0.72, dots * 0.6); c = mix(c, vec3(1.0, 0.97, 0.88), ring);
	ALBEDO = c; ALPHA = max(disc * 0.96, ring);
}
