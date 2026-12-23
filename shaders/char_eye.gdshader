shader_type spatial;
#include "char_fx.gdshaderinc"
uniform sampler2D tex : source_color, filter_linear_mipmap_anisotropic;
uniform vec4 iris : source_color = vec4(0.3, 0.5, 0.7, 1.0);
uniform float glow = 0.0; uniform float slit = 0.0; uniform vec2 gaze = vec2(0.0);
void fragment() {
	// two eyeballs on one sheet: centres found on the source texture
	vec2 c0 = vec2(0.7065, 0.2955); vec2 c1 = vec2(0.2925, 0.6995); vec2 c = distance(UV, c0) < distance(UV, c1) ? c0 : c1;
	vec2 q = UV - c - gaze * 0.02; float r = length(q); vec3 t = texture(tex, c + q).rgb; float R = 0.113;
	float k = 1.0 - smoothstep(R * 0.94, R * 1.02, r); float l = dot(t, vec3(0.35, 0.5, 0.15));
	vec3 ir = iris.rgb * (0.35 + l * 2.1) * mix(0.35, 1.0, smoothstep(R, R * 0.72, r)); ir += iris.rgb * 0.35 * smoothstep(-0.2, 1.0, q.y / R) * k;
	float pw = mix(0.40, 0.16, slit); float pu = smoothstep(1.12, 0.92, length(q / (R * vec2(pw, 0.40 + slit * 0.25)))); ir *= 1.0 - pu;
	vec3 sclera = mix(vec3(l), t, 0.6) * vec3(0.86, 0.83, 0.82) * mix(1.0, 0.55, smoothstep(R * 1.2, R * 2.6, r));
	ALBEDO = mix(sclera, ir, k); ROUGHNESS = 0.08; SPECULAR = 0.55; EMISSION = iris.rgb * glow * k * (1.0 - pu) * (0.4 + l) + mix(vec3(0.0), flash_color.rgb * 0.5, flash);
	float glint = smoothstep(0.024, 0.014, length(q - vec2(0.034, -0.048))) + 0.45 * smoothstep(0.014, 0.006, length(q - vec2(-0.040, 0.046))); EMISSION += vec3(0.55, 0.56, 0.58) * glint;
	if (dissolve > 0.0 && h31(vec3(UV * 90.0, 1.0)) < dissolve) discard;
}
