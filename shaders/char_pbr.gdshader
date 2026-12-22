shader_type spatial;
// Clothes, armour, weapons, creatures. Vertex colour: R = ambient occlusion, G = edge wear, B = dirt (vc = 1) or a plain colour multiplier (vc = 0, older models).
#include "char_fx.gdshaderinc"
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D col : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D orm : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float gain = 1.0;            // relative colour maps store 0.5 (sRGB) for "exactly the tint"
uniform float uv_scale = 1.0;
uniform float rough_mul = 1.0; uniform float rough_add = 0.0;
uniform float metal = 0.0;
uniform float bump = 1.0;
uniform float vc = 0.0;
uniform vec4 wear_color : source_color = vec4(0.8, 0.78, 0.74, 1.0);
uniform float wear_metal = 0.0; uniform float wear = 1.0;
uniform float sheen = 0.0;
uniform vec4 glow : source_color = vec4(0.0); uniform float glow_energy = 0.0;
varying vec3 op;
global uniform float wetness;
void vertex() { op = VERTEX; }
void fragment() {
	float d = dissolve > 0.0 ? n31(op * 14.0) * 0.75 + n31(op * 40.0) * 0.25 : 1.0;
	if (d < dissolve) discard;
	vec2 uv = UV * uv_scale; vec3 t = texture(col, uv).rgb * gain; vec3 o = texture(orm, uv).rgb;
	vec3 c = tint.rgb * t; float r = clamp(o.g * rough_mul + rough_add, 0.05, 1.0); float m = metal; float ao = 1.0;
	if (vc > 0.5) {
		float cav = COLOR.r; float w = smoothstep(0.35, 0.85, COLOR.g * wear + (o.g - 0.5) * 0.35 + (dot(t, vec3(0.33)) - 0.5) * 0.25) * step(0.02, COLOR.g);
		ao = cav; c *= mix(0.35, 1.0, smoothstep(0.0, 0.85, cav)); r = mix(clamp(r + 0.18, 0.0, 1.0), r, smoothstep(0.2, 0.9, cav));
		c = mix(c, wear_color.rgb * (0.7 + 0.5 * dot(t, vec3(0.33))), w * 0.8); m = mix(m, max(m, wear_metal), w); r = mix(r, r * 0.8, w);
		c = mix(c, c * vec3(0.62, 0.55, 0.46), COLOR.b * 0.6); r = mix(r, 0.9, COLOR.b * 0.5);
	} else { c *= mix(vec3(1.0), COLOR.rgb, 0.85); }
	c *= mix(1.0, 0.72, wetness * (1.0 - m) * 0.8); r = mix(r, r * 0.45, wetness * 0.8);
	ALBEDO = c; ROUGHNESS = r; METALLIC = m; SPECULAR = 0.45; AO = ao * mix(1.0, o.r, 0.8); AO_LIGHT_AFFECT = 0.25;
	NORMAL_MAP = texture(nrm, uv).rgb; NORMAL_MAP_DEPTH = bump;
	if (sheen > 0.0) { RIM = sheen; RIM_TINT = 0.7; }
	EMISSION = glow.rgb * glow_energy * mix(0.55, 1.0, dot(t, vec3(0.33)));
	if (dissolve > 0.0) EMISSION += vec3(1.0, 0.42, 0.12) * 6.0 * smoothstep(0.06, 0.0, d - dissolve);
	EMISSION = mix(EMISSION, flash_color.rgb * 0.9, flash * 0.55);
}
