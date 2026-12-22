shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled, depth_draw_never, blend_add, fog_disabled;
// Light beam: an open cone, bright at the lamp, soft at the silhouette, thin dust bands running through it. UV.y 0 lamp .. 1 end
uniform vec3 col : source_color = vec3(1.0, 0.92, 0.66); uniform float power = 0.3;
void fragment() { float f = abs(dot(normalize(NORMAL), VIEW)); float a = smoothstep(0.05, 0.75, f) * pow(1.0 - UV.y, 1.4); a *= 0.85 + 0.15 * sin(UV.y * 40.0 - TIME * 1.2 + UV.x * 12.0); ALBEDO = col * a * power; }
