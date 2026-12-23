shader_type spatial;
render_mode sss_mode_skin;
// Human skin on the MakeHuman layout. Vertex colour: R = scalp, B = eye area. race 0 human, 1 living marble with gold seams, 2 ember-cracked
#include "char_fx.gdshaderinc"
uniform vec4 tint : source_color = vec4(0.8, 0.6, 0.5, 1.0);
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic;
uniform sampler2D nrm : hint_normal, filter_linear_mipmap_anisotropic;
uniform sampler2D pores : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D seams : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D marks : source_color, filter_linear_mipmap, repeat_disable, hint_default_transparent;
uniform vec4 mark_color : source_color = vec4(0.05, 0.05, 0.06, 1.0);
uniform float mark = 0.0;
uniform vec4 hair_color : source_color = vec4(0.1, 0.07, 0.05, 1.0);
uniform float scalp = 0.9;
uniform float shade = 0.0;          // eye shadow / liner
uniform vec4 lip_color : source_color = vec4(0.55, 0.20, 0.20, 1.0); uniform float lips = 0.0;
uniform float race = 0.0;
uniform vec4 accent : source_color = vec4(1.0, 0.6, 0.2, 1.0);
global uniform float wetness;
varying vec3 op;
void vertex() { op = VERTEX; }
void fragment() {
	float d = dissolve > 0.0 ? n31(op * 14.0) * 0.75 + n31(op * 40.0) * 0.25 : 1.0;
	if (d < dissolve) discard;
	vec3 t = texture(tex, UV).rgb * 4.673; vec3 c; float r = 0.50; float m = 0.0; vec3 e = vec3(0.0); float sss = 0.45; vec3 n = texture(nrm, UV).rgb;
	float lum = dot(t, vec3(0.3, 0.5, 0.2));
	if (race < 0.5) {
		c = tint.rgb * mix(vec3(lum), t, 0.92);
		r = mix(0.56, 0.40, smoothstep(0.95, 1.35, lum));
		n.xy += (texture(pores, UV * 26.0).xy - 0.5) * 0.10;
	} else {
		vec3 s = texture(seams, UV * 3.7).rgb; float br = texture(seams, UV * 1.3 + 0.37).b;
		if (race < 1.5) { c = tint.rgb * mix(1.0, lum, 0.7) * mix(0.62, 1.05, s.g); r = 0.28; float k = smoothstep(0.075, 0.03, s.r) * smoothstep(0.42, 0.58, br); c = mix(c, accent.rgb, k); m = k; r = mix(r, 0.24, k); sss = 0.12; }
		else { c = tint.rgb * mix(0.55, 1.15, s.g) * mix(1.0, lum, 0.8); r = 0.62; float k = smoothstep(0.085, 0.0, s.r) * smoothstep(0.42, 0.62, br); c *= 1.0 - 0.75 * smoothstep(0.24, 0.0, s.r) * smoothstep(0.36, 0.58, br); e = accent.rgb * k * k * 2.6; sss = 0.05; }
	}
	c = mix(c, hair_color.rgb * mix(0.35, 0.9, clamp(lum, 0.0, 1.0)), COLOR.r * scalp);
	c = mix(c, c * vec3(0.20, 0.15, 0.17), COLOR.b * shade);
	float lp = COLOR.g * lips; c = mix(c, lip_color.rgb * mix(0.7, 1.15, clamp(lum, 0.0, 1.2)) * mix(vec3(1.0), tint.rgb * 1.3, 0.5), lp); r = mix(r, 0.30, lp);
	if (mark > 0.5) { float a = texture(marks, UV).a; c = mix(c, mark_color.rgb, a * 0.82); }
	c *= mix(1.0, 0.86, wetness); r = mix(r, 0.22, wetness * 0.7);
	ALBEDO = c; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.42; SSS_STRENGTH = sss; EMISSION = e;
	NORMAL_MAP = n; NORMAL_MAP_DEPTH = 0.26;
	if (dissolve > 0.0) EMISSION += vec3(1.0, 0.42, 0.12) * 6.0 * smoothstep(0.06, 0.0, d - dissolve);
	EMISSION = mix(EMISSION, flash_color.rgb * 0.9, flash * 0.55);
}
