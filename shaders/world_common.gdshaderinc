// Shared helpers for all world shaders. Everything is lit by hand: a flat lit tone, a coloured shadow tone, a soft-edged brush line between them.
#include "toon.gdshaderinc"
uniform sampler2DArray tex_alb : filter_linear_mipmap_anisotropic, repeat_enable;
uniform float map_kind = 0.0;   // 0 Akropolis, 1 Skylands, 2 Eclipse Palace
float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x), mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y); }
// how much snow lies on top of things at this place (north of the city, more with height)
float snow_zone(vec3 w) { if (map_kind > 0.5) { return 0.0; } return clamp(smoothstep(-96.0, -165.0, w.z + (vnoise(w.xz * 0.05) - 0.5) * 30.0) + smoothstep(66.0, 88.0, w.y) * smoothstep(80.0, 20.0, w.z), 0.0, 1.0); }
vec2 wind_at(vec3 w, float t) { float g = 0.55 + 0.45 * sin(t * 0.7 + w.x * 0.05 + w.z * 0.035) + 0.35 * sin(t * 1.9 + w.x * 0.21 - w.z * 0.16); return vec2(0.8, 0.35) * g; }
// a bright gust rolling over the meadows, 0..1
float gust(vec2 p, float t) { vec2 q = p - vec2(5.2, 2.3) * t; float a = vnoise(vec2(q.x * 0.055 + q.y * 0.02, q.y * 0.045 - q.x * 0.018)); float b = vnoise(q * 0.13 + 4.0); return smoothstep(0.60, 0.74, a * 0.8 + b * 0.32); }
uniform vec3 grass_a : source_color = vec3(0.45, 0.76, 0.24);
uniform vec3 grass_b : source_color = vec3(0.64, 0.86, 0.29);
uniform vec3 grass_c : source_color = vec3(0.24, 0.63, 0.31);
uniform vec3 grass_d : source_color = vec3(0.90, 0.87, 0.39);
// meadow colour: a few large flat shapes, shared by the ground and every blade on it. j = brush jitter -0.5..0.5
vec3 meadow(vec2 p, float j) {
	float m = vnoise(p * 0.030) * 0.65 + vnoise(p * 0.085 + 5.0) * 0.35 + j * 0.10, n = vnoise(p * 0.055 + 19.0) + j * 0.12, q = vnoise(p * 0.022 + 41.0) * 0.7 + vnoise(p * 0.11 + 3.0) * 0.3 + j * 0.10;
	vec3 c = mix(grass_a, grass_b, smoothstep(0.46, 0.54, m)); c = mix(c, grass_c, smoothstep(0.60, 0.66, n) * 0.85); return mix(c, grass_d, smoothstep(0.62, 0.68, q) * 0.60);
}
// shadow side light: violet from the side, sky from above, warm bounce from below; ao only ever tints, never blackens
vec3 shade(vec3 n, float ao) { vec3 a = mix(toon_ambient.rgb, toon_sky.rgb, clamp(n.y * 0.5 + 0.5, 0.0, 1.0) * 0.45); a += vec3(0.05, 0.03, 0.0) * clamp(-n.y, 0.0, 1.0); return a * mix(vec3(0.66, 0.56, 0.74), vec3(1.0), ao); }
const float LIT = 0.66;
vec3 to_lin(vec3 c) { return pow(max(c, vec3(0.0)), vec3(2.2)); }
// cliffs: three or four broad painted bands, warm in the south, blue in the pass. r = brush height of the rock layer - 0.5
vec3 cliff_col(vec3 w, float r) {
	float cold = map_kind > 0.5 ? 0.0 : smoothstep(-60.0, -150.0, w.z); float y = w.y * 0.055 + vnoise(w.xz * 0.018) * 1.6 + r * 0.10; float b = vnoise(vec2(y * 2.0, 3.0));
	vec3 a0, a1, a2; if (map_kind > 1.5) { a0 = vec3(0.33, 0.27, 0.50); a1 = vec3(0.46, 0.38, 0.64); a2 = vec3(0.24, 0.18, 0.40); } else if (map_kind > 0.5) { a0 = vec3(0.80, 0.70, 0.74); a1 = vec3(0.93, 0.85, 0.80); a2 = vec3(0.64, 0.58, 0.74); }
	else { a0 = mix(vec3(0.86, 0.70, 0.60), vec3(0.52, 0.61, 0.85), cold); a1 = mix(vec3(0.95, 0.83, 0.70), vec3(0.68, 0.77, 0.95), cold); a2 = mix(vec3(0.78, 0.58, 0.57), vec3(0.46, 0.48, 0.77), cold); }
	vec3 c = mix(a0, a1, smoothstep(0.44, 0.50, b)); c = mix(c, a2, smoothstep(0.70, 0.75, b)); return c * mix(0.94, 1.05, smoothstep(0.45, 0.55, vnoise(w.xz * 0.05 + w.y * 0.03) + r * 0.3));
}
