shader_type spatial;
render_mode cull_disabled, alpha_to_coverage_and_one;
// Feathers, fur and wing membranes on creatures: cut-out cards, colour from their own texture times the vertex colour.
#include "char_fx.gdshaderinc"
uniform sampler2D col : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform sampler2D nrm : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D emi : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform vec4 tint : source_color = vec4(1.0); uniform float rough = 0.7; uniform float metal = 0.0; uniform float cut = 0.4;
uniform vec4 glow : source_color = vec4(0.0); uniform float glow_energy = 0.0;
global uniform float wetness;
varying vec3 op;
void vertex() { op = VERTEX; }
void fragment() {
	float d = dissolve > 0.0 ? n31(op * 9.0) * 0.75 + n31(op * 30.0) * 0.25 : 1.0; if (d < dissolve) discard;
	vec4 t = texture(col, UV); ALBEDO = t.rgb * tint.rgb * COLOR.rgb * mix(1.0, 0.75, wetness); ROUGHNESS = mix(rough, rough * 0.55, wetness); METALLIC = metal; SPECULAR = 0.35; NORMAL_MAP = texture(nrm, UV).rgb;
	BACKLIGHT = ALBEDO * 0.25; EMISSION = glow.rgb * texture(emi, UV).rgb * glow_energy + (dissolve > 0.0 ? vec3(1.0, 0.42, 0.12) * 5.0 * smoothstep(0.06, 0.0, d - dissolve) : vec3(0.0)); EMISSION = mix(EMISSION, flash_color.rgb * 0.9, flash * 0.55);
	ALPHA = t.a * tint.a; ALPHA_SCISSOR_THRESHOLD = cut; ALPHA_ANTIALIASING_EDGE = 0.3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(col, 0));
}
