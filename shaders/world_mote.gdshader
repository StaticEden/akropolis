shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled;
// Dust, falling leaves, embers, snow flakes: small soft cards, lit by the scene unless they glow.
uniform float bright = 1.0; uniform float glow = 0.0; uniform float soft = 1.0;
void fragment() { float r = length(UV * 2.0 - 1.0); float a = soft > 0.5 ? smoothstep(1.0, 0.2, r) : 1.0; ALBEDO = COLOR.rgb; EMISSION = COLOR.rgb * glow * bright; ALPHA = COLOR.a * a; ROUGHNESS = 1.0; SPECULAR = 0.0; BACKLIGHT = COLOR.rgb * 0.6; NORMAL = vec3(0.0, 0.3, 0.95); }
