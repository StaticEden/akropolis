shader_type spatial;
render_mode cull_disabled, alpha_to_coverage_and_one;
// Hair, brows, lashes, fur cards: strand texture (grey strands, alpha). COLOR.r = AO, COLOR.g = root to tip
#include "char_fx.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec4 tint : source_color = vec4(0.2, 0.13, 0.08, 1.0);
uniform vec4 tip : source_color = vec4(0.3, 0.2, 0.12, 1.0);
uniform float tip_amount = 0.0; uniform float strands = 1.0; uniform float cut = 0.38; uniform float shine = 1.0; uniform float vc = 1.0; uniform float tip_glow = 0.0; uniform float cap = 2.0;
global uniform float wetness;
void fragment() {
	if (COLOR.b > cap) discard; vec4 t = texture(tex, UV); float a = t.a; if (dissolve > 0.0 && h31(vec3(floor(UV * 160.0), 1.0)) < dissolve) discard;
	float l = dot(t.rgb, vec3(0.33)); float s = mix(1.0, clamp(pow(l * 2.0, 1.5), 0.10, 2.4), strands); float g = mix(0.5, COLOR.g, vc); float ao = mix(1.0, COLOR.r, vc);
	vec3 c = mix(tint.rgb, tip.rgb, smoothstep(0.35, 1.0, g) * tip_amount) * s * mix(0.45, 1.0, ao);
	ALBEDO = c * mix(1.0, 0.7, wetness); ROUGHNESS = mix(0.50, 0.26, wetness * 0.8); SPECULAR = clamp(0.42 * shine * s * ao, 0.0, 0.7); ANISOTROPY = 0.72; ANISOTROPY_FLOW = vec2(0.0, 1.0); AO = ao; AO_LIGHT_AFFECT = 0.35;
	BACKLIGHT = c * 0.18; if (!FRONT_FACING) { NORMAL = -NORMAL; ALBEDO *= 0.45; SPECULAR *= 0.3; }
	EMISSION = tip.rgb * tip_glow * smoothstep(0.55, 1.0, g) + flash_color.rgb * flash * 0.4;
	ALPHA = a; ALPHA_SCISSOR_THRESHOLD = cut; ALPHA_ANTIALIASING_EDGE = 0.3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(tex, 0));
}
