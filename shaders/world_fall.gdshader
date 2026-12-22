shader_type spatial;
render_mode cull_disabled, depth_draw_never, unshaded;
// Drawn waterfall: long tapering white streaks over turquoise, breaking into foam. UV.x across (metres), UV.y down (0 lip .. metres / 4)
#include "world_common.gdshaderinc"
uniform float fade_end = 0.0;     // UV.y where it dissolves into mist, 0 = never
uniform float speed = 1.0; uniform vec3 body : source_color = vec3(0.68, 0.91, 0.98); uniform vec3 dark : source_color = vec3(0.52, 0.81, 0.93); uniform vec3 pale : source_color = vec3(0.90, 0.98, 1.0); uniform vec3 crest : source_color = vec3(1.0);
void fragment() {
	float t = TIME * speed; float a = vnoise(vec2(UV.x * 1.7, UV.y * 0.55 - t * 0.85)), b = vnoise(vec2(UV.x * 4.6 + 3.0, UV.y * 0.9 - t * 1.35)), c = vnoise(vec2(UV.x * 11.0, UV.y * 1.6 - t * 2.1));
	float v = a * 0.55 + b * 0.35 + c * 0.18; float s = smoothstep(0.52, 0.56, v), s2 = smoothstep(0.66, 0.70, v), d = smoothstep(0.36, 0.33, v);
	vec3 col = mix(body, dark, d); col = mix(col, pale, s); col = mix(col, crest, s2); float al = mix(0.80, 0.97, s);
	if (fade_end > 0.0) { float f = UV.y / fade_end; float k = smoothstep(0.35, 1.0, f + (b - 0.5) * 0.7); al *= 1.0 - k; col = mix(col, crest, smoothstep(0.3, 0.8, f)); }
	vec3 lt = toon_sky.rgb * 0.45 + 0.62; ALBEDO = col * min(lt, vec3(1.08)); ALPHA = al * smoothstep(0.0, 0.04, UV.y);
}
