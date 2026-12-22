shader_type spatial;
render_mode cull_disabled, depth_draw_never;
// Falling water: long torn streaks that break into spray. UV.x across (metres), UV.y down (0 lip .. metres / 4)
#include "world_common.gdshaderinc"
uniform float fade_end = 0.0; uniform float speed = 1.0; uniform vec3 body : source_color = vec3(0.42, 0.55, 0.58); uniform vec3 crest : source_color = vec3(0.90, 0.93, 0.94);
void fragment() {
	float t = TIME * speed; float w = vnoise(vec2(UV.x * 0.8, UV.y * 0.7 - t * 0.6)) * 0.5; float a = vnoise(vec2(UV.x * 1.9 + w, UV.y * 0.45 - t * 0.85)), b = vnoise(vec2(UV.x * 6.0 + 3.0 + w, UV.y * 0.8 - t * 1.25)), c = vnoise(vec2(UV.x * 17.0, UV.y * 1.5 - t * 2.0)), e = vnoise(vec2(UV.x * 38.0, UV.y * 4.0 - t * 5.0));
	float v = a * 0.38 + b * 0.30 + c * 0.20 + e * 0.12; float s = smoothstep(0.36, 0.72, v); float al = mix(0.30, 0.95, s) * smoothstep(0.0, 0.05, UV.y); al *= mix(0.75, 1.0, smoothstep(0.3, 0.6, a));
	if (fade_end > 0.0) { float f = UV.y / fade_end; al *= 1.0 - smoothstep(0.30, 1.0, f + (b - 0.5) * 0.8); s = mix(s, 1.0, smoothstep(0.2, 0.7, f) * 0.7); }
	ALBEDO = mix(body, crest, s); ALPHA = al; ROUGHNESS = mix(0.15, 0.7, s); SPECULAR = 0.4; BACKLIGHT = vec3(0.35); NORMAL = normalize(mix(NORMAL, vec3(0.0, 0.0, 1.0), 0.3) + vec3(b - 0.5, c - 0.5, 0.0) * 0.5);
}
