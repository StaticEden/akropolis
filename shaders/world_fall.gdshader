shader_type spatial;
render_mode cull_disabled, depth_draw_never;
#include "world_common.gdshaderinc"
void fragment() { float a = texture(tex_alb, vec3(UV.x * 0.55, UV.y * 0.12 - TIME * 0.5, 3.0)).a, b = vnoise(vec2(UV.x * 7.0, UV.y * 1.2 - TIME * 3.2)); float s = smoothstep(0.35, 0.85, a * 0.8 + b * 0.55); ALBEDO = mix(vec3(0.40, 0.72, 0.75), vec3(0.95), s); ALPHA = clamp(s * 0.75 + 0.08, 0.0, 0.85) * smoothstep(0.0, 0.15, UV.y); ROUGHNESS = 0.2; }
