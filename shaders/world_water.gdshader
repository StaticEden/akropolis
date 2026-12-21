shader_type spatial;
render_mode cull_back, depth_draw_opaque, specular_schlick_ggx;
#include "world_common.gdshaderinc"
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform float wave = 1.0; uniform float scale = 0.05; uniform vec2 flow = vec2(0.0); uniform float foam_w = 1.6; uniform float clear_m = 5.0;
uniform vec3 deep : source_color = vec3(0.02, 0.17, 0.22); uniform vec3 shallow : source_color = vec3(0.12, 0.50, 0.50);
varying vec3 wp;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float h = (sin(wp.x * 0.11 + TIME * 0.9) + sin(wp.z * 0.09 - TIME * 0.7 + wp.x * 0.05)) * 0.16 * wave; VERTEX.y += h; }
void fragment() {
	vec2 u = wp.xz * scale; float t = TIME; vec2 f = flow * t; float dist = length(CAMERA_POSITION_WORLD - wp);
	vec2 a = texture(tex_nrm, vec3(u + f + vec2(0.012, 0.008) * t, 12.0)).xy * 2.0 - 1.0, b = texture(tex_nrm, vec3(u.yx * 2.7 + f * 2.0 - vec2(0.017, 0.021) * t, 12.0)).xy * 2.0 - 1.0, c = texture(tex_nrm, vec3(u * 0.23 + vec2(-0.003, 0.004) * t, 12.0)).xy * 2.0 - 1.0;
	vec2 n = (a * 0.55 + b * 0.35 + c * 0.5) * mix(0.5, 0.16, smoothstep(20.0, 300.0, dist)); vec3 N = normalize(vec3(n.x, 1.0, n.y));
	float dz = texture(depth_tex, SCREEN_UV).r; vec4 vp = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, dz, 1.0); vec3 sw = (INV_VIEW_MATRIX * vec4(vp.xyz / vp.w, 1.0)).xyz; float dep = max(wp.y - sw.y, 0.0); if (dz <= 0.000001) { dep = 50.0; }
	float k = 1.0 - exp(-dep / clear_m * 2.2); vec3 col = mix(shallow, deep, k); float fo = texture(tex_alb, vec3(u * 3.0 + n * 0.12, 5.0)).a; float line = sin(dep / foam_w * 5.0 - t * 1.6 + fo * 4.0) * 0.5 + 0.5;
	float foam = smoothstep(foam_w, 0.0, dep) * smoothstep(0.35, 0.75, line * 0.6 + fo * 0.9) + smoothstep(foam_w * 0.25, 0.0, dep) * 0.7; float cap = smoothstep(0.80, 0.98, vnoise(u * 9.0 + n * 2.0 + t * 0.05) ) * smoothstep(0.55, 0.8, vnoise(u * 1.3 - t * 0.03)) * step(0.5, wave) * 0.5;
	foam = clamp(foam + cap, 0.0, 1.0); NORMAL = normalize((VIEW_MATRIX * vec4(N, 0.0)).xyz); ALBEDO = mix(col, vec3(0.9, 0.94, 0.94), foam); ROUGHNESS = mix(0.07, 0.8, foam) + smoothstep(50.0, 400.0, dist) * 0.12; SPECULAR = 0.55; ALPHA = clamp(mix(0.42, 1.0, smoothstep(0.0, clear_m, dep)) * smoothstep(0.0, 0.06, dep) + foam, 0.0, 1.0);
}
