shader_type spatial;
// Scanned CC0 models with their own maps: moss and snow on top, wetness, optional tint so one rock serves several places.
#include "world_common.gdshaderinc"
uniform sampler2D t_col : source_color, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D t_nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable; uniform sampler2D t_orm : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform vec3 tint : source_color = vec3(1.0); uniform float sat = 1.0; uniform float gain = 1.0; uniform float moss = 0.0; uniform float porous = 0.7; uniform float metal_scale = 1.0; uniform float detail = 0.0; uniform float own_var = 0.10;
varying vec3 wp; varying float own;
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; own = hash21(floor(MODEL_MATRIX[3].xz * 3.0) + 0.5); }
void fragment() {
	vec3 c = texture(t_col, UV).rgb; float l = dot(c, vec3(0.3, 0.6, 0.1)); c = mix(vec3(l), c, sat) * tint * gain * mix(1.0 - own_var, 1.0 + own_var, own); vec3 o = texture(t_orm, UV).rgb; float r = o.g, m = o.b * metal_scale; vec3 n = normalize((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz);
	NORMAL_MAP = texture(t_nrm, UV).xyz; NORMAL_MAP_DEPTH = 1.0; float h = l;
	if (detail > 0.0) { vec3 gx = dFdx(wp) * 0.5, gy = dFdy(wp) * 0.5; Surf d = tri(L_ROCK, wp * 0.5, n, gx, gy, vec3(1.0), 5.0, false); c *= mix(vec3(1.0), d.col, detail); h = d.h; }
	if (moss > 0.0) { float mo = smoothstep(0.45, 0.85, n.y * 0.75 + (vnoise(wp.xz * 1.1) - 0.5) * 0.6 + (h - 0.4) * 0.5 + moss * 0.35); c = mix(c, mix(vec3(0.075, 0.095, 0.026), vec3(0.15, 0.15, 0.045), vnoise(wp.xz * 4.0)), mo * 0.9 * min(moss * 2.0, 1.0)); r = mix(r, 0.95, mo); }
	float wet = max(wetness * mix(0.5, 1.0, smoothstep(-0.2, 0.5, n.y)), map_kind < 0.5 ? smoothstep(0.9, 0.2, wp.y) * 0.8 : 0.0); soak(c, r, wet, porous);
	float sn = snow_zone(wp) * smoothstep(0.40, 0.68, n.y + (h - 0.4) * 0.4); c = mix(c, vec3(0.80, 0.84, 0.90), sn); r = mix(r, 0.72, sn); m *= 1.0 - sn; ALBEDO = clamp(c, vec3(0.0), vec3(0.88)); ROUGHNESS = clamp(r, 0.05, 1.0); METALLIC = m; SPECULAR = 0.5; AO = o.r; AO_LIGHT_AFFECT = 0.2;
}
