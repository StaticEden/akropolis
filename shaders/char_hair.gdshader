shader_type spatial;
// Anime hair: flat bands, a drawn shine that follows the head, darker roots and an optional second colour at the tips.
// COLOR.r shade, COLOR.g height of the shine coordinate (0.5 = centre of the ring), COLOR.b per lock random. UV.x along the lock (0 root, 1 tip), UV.y across.
render_mode ambient_light_disabled, specular_disabled;
#include "toon.gdshaderinc"
uniform vec4 tint : source_color = vec4(0.4, 0.25, 0.15, 1.0);
uniform vec4 tip : source_color = vec4(0.4, 0.25, 0.15, 1.0);
uniform float tip_amount = 0.0;
uniform float edge = 0.02;
uniform float rim = 0.35;
uniform float shine = 1.0;
uniform float flash = 0.0;
uniform vec4 flash_color : source_color = vec4(1.0);
uniform float dissolve = 0.0;
uniform vec3 sway = vec3(0.0);        // world space push for loose hair, CharacterModel feeds a spring; COLOR.a = how loose
varying vec3 wn; varying vec3 op;
void vertex() {
	wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); op = VERTEX;
	vec4 v = VIEW_MATRIX * vec4((MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz + sway * COLOR.a * COLOR.a, 1.0);
	POSITION = PROJECTION_MATRIX * (IN_SHADOW_PASS ? v + vec4(0.0, 0.0, -0.24, 0.0) : v);   // hair never scribbles on the face, but still shades the ground
}
float h31(vec3 p) { p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
void fragment() {
	if (dissolve > 0.0 && h31(floor(op * 40.0)) < dissolve) { discard; }
	float v = UV.y * 2.0 - 1.0; vec3 base = mix(tint.rgb, tip.rgb, smoothstep(0.42, 0.80, UV.x + (COLOR.b - 0.5) * 0.25) * tip_amount);
	vec3 c = base * mix(0.62, 1.04, COLOR.r); float line = smoothstep(0.80, 0.98, abs(v)); c *= 1.0 - 0.10 * line;
	float lum = dot(base, vec3(0.3, 0.6, 0.1)); vec3 sc = mix(base * 1.5 + 0.10, vec3(1.0), 0.18 + 0.35 * lum);
	float y = (COLOR.g - 0.5) * 2.0 - (COLOR.b - 0.5) * 0.10 - dot(VIEW, (VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz) * 0.22; float w = 0.115 * (1.0 - v * v); float fw = max(fwidth(y), 0.006);
	float s = smoothstep(-w - fw, -w + fw, y) * (1.0 - smoothstep(w * 0.8 - fw, w * 0.8 + fw, y)) * step(0.004, COLOR.g) * shine; float s2 = smoothstep(0.24 - fw, 0.24 + fw, y) * (1.0 - smoothstep(0.24 + w * 0.35 - fw, 0.24 + w * 0.35 + fw, y)) * step(0.004, COLOR.g) * shine * 0.6;
	c = mix(c, sc, max(s, s2) * 0.80); ALBEDO = c;
	vec3 sh = mix(toon_ambient.rgb, toon_sky.rgb, clamp(wn.y * 0.5 + 0.5, 0.0, 1.0) * 0.45); float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	EMISSION = c * sh + toon_sky.rgb * smoothstep(0.40, 0.55, f) * rim * 0.22 * clamp(wn.y + 0.6, 0.0, 1.0); EMISSION = mix(EMISSION, flash_color.rgb * 1.4, flash);
}
void light() {
	float ndl = dot(NORMAL, LIGHT); float s = toon_ramp(ndl, ATTENUATION, edge, 0.03, LIGHT_IS_DIRECTIONAL); DIFFUSE_LIGHT += LIGHT_COLOR / PI * s * 0.62;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.5); if (LIGHT_IS_DIRECTIONAL) { SPECULAR_LIGHT += LIGHT_COLOR / PI * mix(ALBEDO, vec3(1.0), 0.3) * smoothstep(0.42, 0.52, f * clamp(ndl + 0.55, 0.0, 1.0)) * rim * 0.6 * step(0.3, ATTENUATION); }
}
