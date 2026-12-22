shader_type spatial;
// Drawn anime face. One surface with several patches; uv.x = 2 * kind + 1 + 0.9 * local x (character's left = +), uv.y = local y.
// kind: 0 eye L, 1 eye R, 2 brow L, 3 brow R, 4 mouth, 5 nose, 6 blush L, 7 blush R, 8 sweat, 9 vein. Atlas is painted by tools/designer/face_atlas.py
render_mode ambient_light_disabled, specular_disabled, shadows_disabled, depth_draw_never;
#include "toon.gdshaderinc"
uniform sampler2D atlas : filter_linear_mipmap, repeat_disable, hint_default_black;
uniform sampler2D iris_tex : filter_linear_mipmap, repeat_disable, hint_default_black;
uniform vec4 eye_color : source_color = vec4(0.3, 0.6, 0.9, 1.0);
uniform vec4 hair_color : source_color = vec4(0.3, 0.2, 0.15, 1.0);
uniform vec4 skin_color : source_color = vec4(0.9, 0.7, 0.55, 1.0);
uniform float eye_style = 0.0;        // 0 sharp, 1 round
uniform float eye_cell = 0.0;         // column = expression, -1 = half closed
uniform float brow_cell = 0.0;
uniform float mouth_cell = 0.0;       // 10 = talk wide, 11 = talk small
uniform vec2 gaze = vec2(0.0);        // x to the character's left, y up
uniform float iris_scale = 1.0;
uniform float eye_glow = 0.0;
uniform vec2 pupil = vec2(0.36, 0.43); // half axes, slit = vec2(0.13, 0.62)
uniform vec4 iris_ring : source_color = vec4(0.0); // alpha > 0 = coloured outer ring
uniform float fang = 0.0;
uniform float blush = 0.25;
uniform float hatch = 0.0;
uniform float sweat = 0.0;
uniform float vein = 0.0;
instance uniform float flash : instance_index(0) = 0.0;
instance uniform vec4 flash_color : source_color, instance_index(1) = vec4(1.0);
instance uniform float dissolve : instance_index(2) = 0.0;
varying float kind;
void vertex() {
	kind = floor(UV.x * 0.5);
	// eyes and brows are pulled towards the camera so they read through thin fringe, the anime way
	vec4 v = MODELVIEW_MATRIX * vec4(VERTEX, 1.0); float bias = kind < 1.5 ? 0.012 : (kind < 3.5 ? 0.030 : (kind > 7.5 ? 0.06 : 0.0));
	vec4 p = PROJECTION_MATRIX * v; vec4 q = PROJECTION_MATRIX * (v + vec4(0.0, 0.0, bias, 0.0)); p.z = q.z / q.w * p.w; POSITION = p;
}
vec3 cell(vec2 l, float c, float r) { return texture(atlas, (vec2(c, r) + clamp(vec2(0.5 + 0.5 * l.x, 0.5 - 0.5 * l.y), 0.004, 0.996)) / vec2(10.0, 5.0)).rgb; }
float gain(float x) { return clamp(x * 1.35 - 0.05, 0.0, 1.0); }
void fragment() {
	int k = int(kind + 0.5); vec2 l = vec2((UV.x - 2.0 * kind - 1.0) / 0.9, 1.0 - 2.0 * UV.y);
	vec3 t = eye_color.rgb; float side = k == 1 ? -1.0 : 1.0; vec3 ink = mix(vec3(0.045, 0.02, 0.04), hair_color.rgb * 0.16, 0.45); vec3 c = ink; float a = 0.0; float em = 0.0;
	if (k <= 1) {
		float col = eye_cell; float row = eye_style; if (eye_cell < -0.5) { col = eye_style; row = 4.0; }
		vec3 m = cell(l, col, row); float lid = cell(l + vec2(0.0, 0.20), col, row).g;
		vec3 white = mix(vec3(0.60, 0.62, 0.80), vec3(0.97, 0.97, 1.0), smoothstep(0.25, 0.75, lid));
		vec2 cn = eye_style > 0.5 ? vec2(-0.01, -0.03) : vec2(0.02, -0.03); vec2 rd = (eye_style > 0.5 ? vec2(0.435, 0.545) : vec2(0.385, 0.475)) * iris_scale;
		vec2 p = (l - cn - vec2(gaze.x * side, gaze.y)) / rd; vec2 sz = vec2(textureSize(atlas, 0)); 
		vec2 iu = clamp(vec2(0.5 + 0.5 * p.x, 0.5 - 0.5 * p.y), 0.004, 0.996); vec3 q = texture(iris_tex, vec2(iu.x * 0.5 + 0.5 * eye_style, iu.y)).rgb;
		float hl = texture(iris_tex, vec2(clamp(0.5 + 0.5 * p.x * side, 0.004, 0.996) * 0.5 + 0.5 * eye_style, iu.y)).b;
		vec2 er = p / (eye_style > 0.5 ? vec2(0.88, 0.98) : vec2(0.88, 0.95)); float r = length(er); float fw = max(fwidth(r), 0.004); float im = 1.0 - smoothstep(1.0 - fw, 1.0 + fw, r);
		vec3 dk = t * t * 0.45 + t * 0.10 + vec3(0.015, 0.0, 0.03); vec3 lt = mix(t, vec3(1.0), 0.30) * 1.12; vec3 ic = mix(dk, t, smoothstep(0.22, 0.62, q.r)); ic = mix(ic, lt, smoothstep(0.70, 1.15, q.r)); vec3 pc = t * 0.10 + vec3(0.02, 0.008, 0.035); ic = mix(ic, pc, q.g); float rg = smoothstep(0.70, 0.74, r) * (1.0 - smoothstep(0.90, 0.94, r)) * iris_ring.a; ic = mix(ic, iris_ring.rgb * mix(0.75, 1.25, smoothstep(0.4, -0.5, p.y)), rg);
		float pr = length((p - vec2(0.0, 0.02)) / pupil); float pf = max(fwidth(pr), 0.01); ic = mix(ic, pc, 1.0 - smoothstep(1.0 - pf, 1.0 + pf, pr));
		c = mix(white, ic, im); em = im * max((1.0 - q.g) * eye_glow, rg * 0.35); c = mix(c, vec3(1.0), hl * step(r, 1.25)); em = max(em, hl * 0.35);
		float ln = gain(m.r); float cr = m.b * 0.75; a = max(m.g, max(ln, cr * (1.0 - m.g))); vec3 crease = skin_color.rgb * vec3(0.55, 0.40, 0.42);
		c = mix(mix(crease, c, clamp(m.g * 1.5, 0.0, 1.0)), ink, ln * step(0.004, m.r)); em *= m.g * (1.0 - ln);
	} else if (k <= 3) { a = gain(cell(l, brow_cell, 2.0).r); c = mix(hair_color.rgb * 0.42, ink, 0.25); }
	else if (k == 4) {
		float col = mouth_cell; float row = 3.0; if (mouth_cell > 9.5) { col = mouth_cell - 8.0; row = 4.0; }
		vec3 m = cell(l, col, row); vec3 in_c = mix(vec3(0.33, 0.045, 0.07), vec3(0.93, 0.36, 0.36), smoothstep(0.2, 0.5, m.b)); in_c = mix(in_c, vec3(1.0, 0.98, 0.96), smoothstep(0.6, 0.95, m.b));
		vec3 ml = mix(vec3(0.20, 0.05, 0.07), skin_color.rgb * vec3(0.32, 0.16, 0.18), 0.5); float ln = gain(m.r); a = max(m.g, ln); c = mix(in_c, ml, ln);
		if (fang > 0.5 && (mouth_cell < 0.5 || abs(mouth_cell - 2.0) < 0.5 || abs(mouth_cell - 6.0) < 0.5)) { vec2 fp = l - (mouth_cell > 1.5 && mouth_cell < 2.5 ? vec2(0.255, 0.05) : vec2(0.185, -0.035)); float fd = max(abs(fp.x) - 0.062 * clamp(1.0 + fp.y / 0.155, 0.0, 1.0), max(fp.y, -0.155 - fp.y)); float fw2 = max(fwidth(fp.y), 0.004); float fi = 1.0 - smoothstep(-fw2, fw2, fd); float fo = 1.0 - smoothstep(-fw2, fw2, fd - 0.022); c = mix(c, ml, fo * (1.0 - ln)); c = mix(c, vec3(1.0), fi * (1.0 - ln)); a = max(a, fo); }
	} else if (k == 5) { a = cell(l, 4.0, 4.0).r * 0.50; c = skin_color.rgb * vec3(0.62, 0.40, 0.42); }
	else if (k <= 7) { vec3 m = cell(k == 7 ? vec2(-l.x, l.y) : l, 5.0, 4.0); vec3 bl = mix(vec3(0.95, 0.25, 0.28), skin_color.rgb * vec3(1.05, 0.45, 0.45), 0.35); a = max(m.g * blush * 0.7, m.b * hatch); c = mix(bl, bl * vec3(0.75, 0.35, 0.4), m.b * hatch); }
	else if (k == 8) { if (sweat < 0.5) { discard; } vec3 m = cell(l, 6.0, 4.0); a = max(m.g, m.r); c = mix(vec3(0.55, 0.82, 1.0), vec3(0.16, 0.30, 0.55), m.r); c = mix(c, vec3(1.0), m.b); }
	else { if (vein < 0.5) { discard; } a = cell(l, 7.0, 4.0).r; c = vec3(0.85, 0.08, 0.10); }
	if (dissolve > 0.4 || a < 0.01) { discard; }
	ALBEDO = c; ALPHA = a; vec3 up = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); NORMAL = normalize(NORMAL);
	EMISSION = c * mix(toon_ambient.rgb, toon_sky.rgb, 0.22) + c * em; EMISSION = mix(EMISSION, flash_color.rgb * 1.4, flash);
}
void light() {
	float s = LIGHT_IS_DIRECTIONAL ? mix(0.40, 1.0, smoothstep(-0.25, 0.25, dot(NORMAL, LIGHT)) * smoothstep(0.3, 0.6, ATTENUATION)) : toon_ramp(dot(NORMAL, LIGHT), ATTENUATION, 0.06, 0.05, false);
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * s * 0.62;
}
