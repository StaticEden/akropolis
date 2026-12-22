shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled;
// Puffs of leaves. The card texture is a tone map (R tone, G hue, B depth); colour comes from three flat tones.
#include "world_common.gdshaderinc"
uniform sampler2D leaf : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float sway = 0.05;
uniform float snowy = 0.0;
uniform float own_colour = 0.0;   // 1 = the card carries real colours (flowers)
uniform float solid = 0.0;        // 1 = ignore the card, used for the filled heart of a tree
uniform vec3 hi : source_color = vec3(0.78, 0.92, 0.36);
uniform vec3 mid : source_color = vec3(0.40, 0.72, 0.28);
uniform vec3 lo : source_color = vec3(0.14, 0.46, 0.34);
uniform vec3 alt : source_color = vec3(0.80, 0.80, 0.30);
varying vec3 vn; varying vec3 wnv; varying float tv; varying float zs; varying float own; varying float br; varying vec3 wp;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float h = max(VERTEX.y, 0.0);
	vec2 wd = wind_at(w, TIME) * sway * min(h * 0.4, 2.0); float fl = sin(TIME * 3.4 + dot(w, vec3(1.1, 0.8, 1.7))) * sway * 0.45 * min(h, 1.0);
	w.xz += wd; w += vec3(fl, fl * 0.6, -fl); VERTEX = (w - o) * mat3(MODEL_MATRIX) / dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz);
	wnv = normalize(MODEL_NORMAL_MATRIX * NORMAL); vn = normalize((VIEW_MATRIX * vec4(wnv, 0.0)).xyz);
	own = hash21(floor(o.xz * 3.0)); tv = COLOR.r; zs = snow_zone(w); wp = w;
}
void fragment() {
	vec4 t = texture(leaf, UV);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	float lod = 0.0;
#else
	float lod = textureQueryLod(leaf, UV).x;
#endif
	if (solid > 0.5) { vec3 an = abs(normalize(wnv)); vec2 q = an.y > max(an.x, an.z) ? wp.xz : (an.x > an.z ? wp.zy : wp.xy); vec4 k = texture(tex_alb, vec3(q * 0.62, 13.0)); t = vec4(k.r, k.g, 0.2, 1.0); }
	ALPHA = t.a * (1.0 + max(lod, 0.0) * 0.28); ALPHA_SCISSOR_THRESHOLD = 0.45; ALPHA_ANTIALIASING_EDGE = 0.3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(leaf, 0));
	vec3 n = normalize(wnv); vec3 c;
	if (own_colour > 0.5) { c = pow(t.rgb, vec3(1.7)) * mix(0.92, 1.08, own); br = 0.25; }
	else {
		float g = t.r * 0.62 + (n.y * 0.5 + 0.5) * 0.30 + (tv - 0.85) * 0.55; br = t.r - 0.5;
		c = mix(lo, mid, smoothstep(0.30, 0.44, g)); c = mix(c, hi, smoothstep(0.60, 0.72, g)); c = mix(c, alt, smoothstep(0.55, 0.8, own) * 0.35); c *= mix(0.90, 1.10, t.g);
		c = mix(c, vec3(0.92, 0.96, 1.0), zs * snowy * smoothstep(0.52, 0.58, n.y * 0.55 + t.r * 0.62));
	}
	ALBEDO = clamp(c, vec3(0.0), vec3(0.96)); NORMAL = normalize(vn); EMISSION = ALBEDO * shade(n, mix(0.45, 1.0, smoothstep(0.2, 0.6, tv * 0.6 + t.b * 0.3))) * mix(1.0, 1.08, own_colour); ROUGHNESS = 1.0; SPECULAR = 0.0;
}
void light() {
	float nl = dot(NORMAL, LIGHT); float s = toon_ramp(nl * 0.75 + 0.18 + br * 0.55, ATTENUATION, 0.24, 0.035, LIGHT_IS_DIRECTIONAL); vec3 L = LIGHT_COLOR / PI; DIFFUSE_LIGHT += L * s * LIT;
	if (LIGHT_IS_DIRECTIONAL) { float b = smoothstep(0.35, 0.95, dot(VIEW, -LIGHT)); DIFFUSE_LIGHT += L * vec3(0.9, 1.0, 0.45) * b * 0.35 * smoothstep(0.3, 0.6, ATTENUATION); }
}
