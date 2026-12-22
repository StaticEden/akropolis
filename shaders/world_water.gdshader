shader_type spatial;
render_mode cull_back, depth_draw_opaque, unshaded, shadows_disabled;
// Flat turquoise bands by depth, drawn foam lines, stepped sun glitter.
#include "world_common.gdshaderinc"
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable;
uniform float wave = 1.0; uniform float scale = 0.05; uniform vec2 flow = vec2(0.0); uniform float foam_w = 1.6; uniform float clear_m = 5.0;
uniform vec3 deep : source_color = vec3(0.05, 0.38, 0.72); uniform vec3 mid : source_color = vec3(0.07, 0.62, 0.80); uniform vec3 shallow : source_color = vec3(0.42, 0.92, 0.86);
uniform vec3 tint = vec3(1.0);            // light on the water, set by the map
uniform vec3 horizon : source_color = vec3(0.66, 0.88, 0.98);
uniform vec3 sun_dir = vec3(0.5, 0.6, 0.5); uniform vec3 sun_col : source_color = vec3(1.0, 0.95, 0.8); uniform float glitter = 1.0;
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float h = (sin(wp.x * 0.11 + TIME * 0.9) + sin(wp.z * 0.09 - TIME * 0.7 + wp.x * 0.05)) * 0.16 * wave; VERTEX.y += h; }
void fragment() {
	vec2 u = wp.xz * scale; float t = TIME; vec2 f = flow * t; vec3 V = CAMERA_POSITION_WORLD - wp; float dist = length(V); V /= dist;
	float dz = texture(depth_tex, SCREEN_UV).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 vp = INV_PROJECTION_MATRIX * vec4(vec3(SCREEN_UV, dz) * 2.0 - 1.0, 1.0);
#else
	vec4 vp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0);
#endif
	vec3 sw = (INV_VIEW_MATRIX * vec4(vp.xyz / vp.w, 1.0)).xyz; float dep = max(wp.y - sw.y, 0.0); if (dz <= 0.000001) { dep = 50.0; }
	float w1 = vnoise(u * 5.0 + f * 5.0 + vec2(0.10, 0.07) * t), w2 = vnoise(u * 13.0 - vec2(0.16, -0.11) * t); vec2 wob = (vec2(w1, w2) - 0.5);
	float k = dep / clear_m + (w1 - 0.5) * 0.35; vec3 col = mix(shallow, mid, smoothstep(0.25, 0.55, k)); col = mix(col, deep, smoothstep(1.1, 1.7, k));
	float big = vnoise(wp.xz * 0.012 + t * 0.01) * 0.7 + vnoise(wp.xz * vec2(0.03, 0.07) - t * 0.03) * 0.3; col = mix(col, mix(mid, deep, 0.35), smoothstep(0.50, 0.56, big) * 0.55 * smoothstep(1.2, 2.0, k));
	// drawn net of foam lines
	float cell = texture(tex_alb, vec3(u * 1.15 + f + wob * 0.06, 12.0)).a, cell2 = texture(tex_alb, vec3(u.yx * 0.43 - f + wob * 0.04 + 0.3 + t * 0.002, 12.0)).a; float patchy = smoothstep(0.42, 0.62, vnoise(u * 0.9 + 3.0 + t * 0.02));
	float net = smoothstep(0.075, 0.045, cell) * mix(0.25, 0.8, patchy) * smoothstep(170.0, 40.0, dist) + smoothstep(0.05, 0.03, cell2) * 0.45 * patchy * smoothstep(600.0, 200.0, dist);
	col = mix(col, mix(col, vec3(1.0), 0.65), clamp(net, 0.0, 1.0));
	// shore: a solid rim and two rings that wander outward
	float d2 = dep / foam_w + wob.x * 0.30; float ph = fract(t * 0.16); float ring = 0.0; for (int i = 0; i < 2; i++) { float q = fract(ph + float(i) * 0.5); float c = q * 1.6 + 0.12; ring = max(ring, smoothstep(0.10, 0.05, abs(d2 - c)) * (1.0 - q) * step(0.30, w2)); }
	float foam = clamp(smoothstep(0.22, 0.16, d2) + ring, 0.0, 1.0);
	float fr = pow(1.0 - clamp(V.y, 0.0, 1.0), 4.0); col = mix(col, horizon, smoothstep(0.25, 0.95, fr) * 0.55);
	vec3 n = normalize(vec3(wob.x * 0.5, 1.0, wob.y * 0.5)); float sp = max(dot(reflect(-sun_dir, n), V), 0.0); float sparkle = step(0.80, vnoise(wp.xz * vec2(1.3, 0.7) * mix(1.0, 0.18, smoothstep(30.0, 400.0, dist)) + t * vec2(0.5, 0.8))); 
	vec3 outc = mix(col * tint, vec3(1.0) * mix(tint, vec3(1.0), 0.25), foam) + sun_col * glitter * (smoothstep(0.90, 0.97, sp) * sparkle * 0.9 + smoothstep(0.985, 0.995, sp) * 0.35);
	ALBEDO = outc; ALPHA = clamp(mix(0.55, 1.0, smoothstep(0.0, clear_m * 0.8, dep)) * smoothstep(0.0, 0.05, dep) + foam, 0.0, 1.0);
}
