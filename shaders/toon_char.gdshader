shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
#include "toon.gdshaderinc"
uniform vec4 tint : source_color = vec4(1.0);
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float detail = 0.35;      // how much of the painted texture survives, 0 = flat colour
uniform float metal = 0.0;
uniform float hair = 0.0;
uniform float skin = 0.0;
uniform vec4 glow : source_color = vec4(0.0);
uniform float glow_energy = 0.0;
uniform float edge = 0.06;
uniform float rim = 0.35;
instance uniform float flash : instance_index(0) = 0.0;        // hit flash, code sets it per instance
instance uniform vec4 flash_color : source_color, instance_index(1) = vec4(1.0);
instance uniform float dissolve : instance_index(2) = 0.0;
varying vec3 wn; varying vec3 op;
void vertex() { wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); op = VERTEX; }
float h31(vec3 p) { p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
void fragment() {
	if (dissolve > 0.0 && h31(floor(op * 40.0)) < dissolve) { discard; }
	vec3 t = texture(tex, UV).rgb; vec3 m = textureLod(tex, UV, 8.0).rgb;
	vec3 c = tint.rgb * mix(m, t, detail) * mix(vec3(1.0), COLOR.rgb, 0.75);
	ALBEDO = c;
	// shadow side: coloured, saturated, a touch of sky from above
	vec3 sh = mix(toon_ambient.rgb, toon_sky.rgb, clamp(wn.y * 0.5 + 0.5, 0.0, 1.0) * 0.45);
	sh = mix(sh, sh * vec3(1.18, 0.94, 0.92) + vec3(0.06, 0.0, 0.01), skin);
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = c * sh + glow.rgb * glow_energy + toon_sky.rgb * smoothstep(0.35, 0.5, f) * rim * 0.28 * clamp(wn.y + 0.6, 0.0, 1.0);
	EMISSION = mix(EMISSION, flash_color.rgb * 1.4, flash);
}
void light() {
	float ndl = dot(NORMAL, LIGHT); float s = toon_ramp(ndl, ATTENUATION, edge, 0.03, LIGHT_IS_DIRECTIONAL);
	vec3 L = LIGHT_COLOR / PI; DIFFUSE_LIGHT += L * s * 0.62;
	vec3 h = normalize(LIGHT + VIEW); float nh = clamp(dot(NORMAL, h), 0.0, 1.0);
	if (metal > 0.01) { float b = smoothstep(0.90, 0.92, nh) + 0.35 * smoothstep(0.62, 0.66, nh) * (1.0 - smoothstep(0.76, 0.80, nh)); SPECULAR_LIGHT += L * ALBEDO * b * metal * 0.9 * step(0.3, ATTENUATION); }
	if (hair > 0.01) { vec3 up = (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz; float a = dot(normalize(NORMAL), normalize(up + VIEW * 0.9)); float r = smoothstep(0.90, 0.93, a) * (1.0 - smoothstep(0.965, 0.985, a)); SPECULAR_LIGHT += L * mix(ALBEDO, vec3(1.0), 0.45) * r * hair * 0.55 * s; }
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5); if (LIGHT_IS_DIRECTIONAL) { SPECULAR_LIGHT += L * mix(ALBEDO, vec3(1.0), 0.3) * smoothstep(0.42, 0.52, f * clamp(ndl + 0.55, 0.0, 1.0)) * rim * 0.6 * step(0.3, ATTENUATION); }
}
