shader_type spatial;
render_mode cull_disabled, depth_draw_opaque, shadows_disabled;
// Clear water: depth absorbs red first, the bed is refracted, waves carry reflections, foam only where it breaks.
#include "world_common.gdshaderinc"
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest, repeat_disable; uniform sampler2D screen_tex : hint_screen_texture, filter_linear_mipmap, repeat_disable; uniform sampler2D wave_n : filter_linear_mipmap_anisotropic, repeat_enable, hint_normal;
uniform float wave = 1.0; uniform float scale = 0.05; uniform vec2 flow = vec2(0.0); uniform float foam_w = 1.0; uniform vec3 absorb = vec3(0.42, 0.085, 0.060); uniform vec3 scatter : source_color = vec3(0.03, 0.30, 0.33); uniform vec3 deep : source_color = vec3(0.012, 0.075, 0.13); uniform float choppy = 0.6;
varying vec3 wp; varying float crest;
float swell(vec2 p, float t) { return sin(p.x * 0.105 + t * 0.85) * 0.40 + sin(p.y * 0.083 - t * 0.70 + p.x * 0.045) * 0.40 + sin((p.x + p.y * 0.6) * 0.21 + t * 1.3) * 0.18; }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float a = wave * (0.35 + 1.1 * world_wind); float h = swell(wp.xz, TIME) * a; VERTEX.y += h; wp.y += h; crest = h; if (wave > 0.0) { float e = 1.0; NORMAL = normalize(vec3(-(swell(wp.xz + vec2(e, 0.0), TIME) - swell(wp.xz, TIME)) * a, 1.0, -(swell(wp.xz + vec2(0.0, e), TIME) - swell(wp.xz, TIME)) * a)); } }
vec3 view_at(vec2 uv, mat4 ip) { float dz = texture(depth_tex, uv).r;
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	vec4 v = ip * vec4(vec3(uv, dz) * 2.0 - 1.0, 1.0);
#else
	vec4 v = ip * vec4(uv * 2.0 - 1.0, dz, 1.0);
#endif
	return v.xyz / v.w; }
void fragment() {
	float dist = length(VERTEX); vec2 u = wp.xz * scale; float t = TIME * 0.045; vec2 f = flow * TIME * 0.5;
	vec2 n1 = texture(wave_n, u * 1.3 + vec2(t, t * 0.6) + f).xy, n2 = texture(wave_n, u.yx * 2.9 - vec2(t * 0.8, -t * 1.3) + f * 1.6).xy, n3 = texture(wave_n, u * 0.23 + vec2(-t * 0.3, t * 0.2)).xy; vec2 nn = ((n1 + n2) * 2.0 - 2.0) * 0.5 + (n3 * 2.0 - 1.0) * 0.6; float ch = choppy * (0.55 + 0.9 * world_wind) * mix(1.0, 0.35, smoothstep(30.0, 400.0, dist));
	vec3 wn = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); if (wn.y < 0.0) { wn = -wn; } wn = normalize(wn + vec3(nn.x, 0.0, nn.y) * ch * 0.55); NORMAL = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	vec3 bed = view_at(SCREEN_UV, INV_PROJECTION_MATRIX); float thick0 = max(VERTEX.z - bed.z, 0.0); vec2 ruv = SCREEN_UV + nn * ch * 0.035 * clamp(thick0 * 0.6, 0.0, 1.0) * clamp(6.0 / dist, 0.15, 1.0); vec3 b2 = view_at(ruv, INV_PROJECTION_MATRIX); if (b2.z > VERTEX.z) { ruv = SCREEN_UV; b2 = bed; }
	float path = length(b2) - dist; path = max(path, 0.0); vec3 bw = (INV_VIEW_MATRIX * vec4(b2, 1.0)).xyz; float dep = max(wp.y - bw.y, 0.0); if (length(b2) > 1500.0) { path = 200.0; dep = 60.0; }
	float col_d = min(path, dep * 2.2 + 0.4); vec3 tr = exp(-absorb * col_d * 0.95); vec3 behind = texture(screen_tex, ruv).rgb;
	vec3 body = mix(scatter, deep, smoothstep(2.0, 16.0, dep)); float inscat = 1.0 - exp(-col_d * 0.16);
	float foam = 0.0; float fn = vnoise(wp.xz * 1.7 + vec2(TIME * 0.12, 0.0)) * 0.6 + vnoise(wp.xz * 5.3 - TIME * 0.10) * 0.4; float d2 = dep / max(foam_w, 0.01); float roll = fract(TIME * 0.085 + vnoise(wp.xz * 0.05) * 0.8); float line = 1.0 - smoothstep(0.0, 0.16, abs(d2 - (1.0 - roll) * 1.1)); foam = smoothstep(0.42, 0.75, fn + line * 0.55 * sin(roll * 3.14159) - 0.05) * smoothstep(1.4, 0.7, d2) * 0.75; foam = max(foam, smoothstep(0.20, 0.02, d2 + (fn - 0.5) * 0.22) * 0.85);
	foam = max(foam, smoothstep(0.62, 0.95, world_wind) * wave * smoothstep(0.35, 0.8, crest * 0.8 + (fn - 0.4)) * 0.6);
	ALBEDO = mix(body * inscat, vec3(0.78, 0.82, 0.83), foam); EMISSION = behind * tr * (1.0 - foam) * (1.0 - pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 5.0)); ROUGHNESS = mix(mix(0.06, 0.16, smoothstep(20.0, 300.0, dist)), 0.8, foam); SPECULAR = 0.5; METALLIC = 0.0; ALPHA = smoothstep(0.0, 0.035, dep);
}
