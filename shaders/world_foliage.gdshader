shader_type spatial;
render_mode cull_disabled, depth_prepass_alpha;
// Leaves on alpha cards. UV2-free: COLOR.r = height in the crown (light), COLOR.g = random per card, COLOR.b = stiffness, COLOR.a = occlusion inside the crown.
#include "world_common.gdshaderinc"
uniform sampler2D leaf : filter_linear_mipmap_anisotropic, repeat_disable, source_color;
uniform sampler2D leaf_n : filter_linear_mipmap_anisotropic, repeat_disable, hint_default_white;
uniform float sway = 0.05; uniform float snowy = 0.0; uniform vec3 tint : source_color = vec3(1.0); uniform vec3 tint2 : source_color = vec3(1.0); uniform float gain = 1.0; uniform float glow_through = 0.55; uniform float normal_amount = 0.6; uniform float cut = 0.42;
varying vec3 wp; varying vec3 wnv; varying float own; varying float zs;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float h = max(VERTEX.y, 0.0); float loose = 1.0 - COLOR.b;
	vec2 wd = wind_at(w, TIME) * sway * min(h * 0.35, 2.2); float fl = sin(TIME * (2.6 + 1.5 * world_wind) + dot(w, vec3(1.1, 0.8, 1.7)) + COLOR.g * 6.0) * sway * (0.35 + 0.8 * world_wind) * min(h, 1.0) * loose;
	w.xz += wd; w += vec3(fl, fl * 0.6, -fl); VERTEX = (w - o) * mat3(MODEL_MATRIX) / dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz);
	wnv = normalize(MODEL_NORMAL_MATRIX * NORMAL); own = hash21(floor(o.xz * 3.0)); zs = snow_zone(w); wp = w;
}
void fragment() {
	vec4 t = texture(leaf, UV);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	float lod = 0.0;
#else
	float lod = textureQueryLod(leaf, UV).x;
#endif
	ALPHA = t.a * (1.0 + max(lod, 0.0) * 0.28); ALPHA_SCISSOR_THRESHOLD = cut; ALPHA_ANTIALIASING_EDGE = 0.25; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(leaf, 0));
	vec3 n = normalize(wnv); vec3 tn = texture(leaf_n, UV).xyz * 2.0 - 1.0; vec3 ex = dFdx(wp), ey = dFdy(wp); vec2 ux = dFdx(UV), uy = dFdy(UV); float det = ux.x * uy.y - ux.y * uy.x; vec3 T = normalize((ex * uy.y - ey * ux.y) * sign(det) + 1e-6); vec3 Bt = normalize((ey * ux.x - ex * uy.x) * sign(det) + 1e-6);
	n = normalize(n + (T * tn.x - Bt * tn.y) * normal_amount); float var = clamp(own * 0.6 + COLOR.g * 0.55, 0.0, 1.0);
	vec3 c = t.rgb * mix(tint, tint2, var) * gain * mix(0.80, 1.12, COLOR.r); float sn = zs * snowy * smoothstep(0.25, 0.60, normalize(wnv).y * 0.7 + t.g * 0.8 + (COLOR.g - 0.5) * 0.3); c = mix(c, vec3(0.78, 0.82, 0.88), sn);
	float r = 0.62; soak(c, r, wetness * 0.8, 0.35);
	ALBEDO = clamp(c, vec3(0.0), vec3(0.85)); NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); ROUGHNESS = r; SPECULAR = 0.28; AO = COLOR.a; AO_LIGHT_AFFECT = 0.35; BACKLIGHT = c * vec3(1.05, 1.15, 0.55) * glow_through * (1.0 - sn);
}
