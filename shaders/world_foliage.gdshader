shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap;
#include "world_common.gdshaderinc"
uniform sampler2D leaf : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float sway = 0.05;
uniform float snowy = 0.0;
uniform vec3 back : source_color = vec3(0.42, 0.45, 0.14);
varying vec3 vn; varying float upn; varying vec3 tintv; varying float zs;
void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float h = max(VERTEX.y, 0.0);
	vec2 wd = wind_at(w, TIME) * sway * min(h * 0.4, 2.0); float fl = sin(TIME * 5.0 + dot(w, vec3(3.1, 2.3, 4.7))) * sway * 0.35 * min(h, 1.0);
	w.xz += wd; w += vec3(fl, fl * 0.6, -fl); VERTEX = (w - o) * mat3(MODEL_MATRIX) / dot(MODEL_MATRIX[0].xyz, MODEL_MATRIX[0].xyz);
	vec3 wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); upn = wn.y; vn = normalize((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	float r = hash21(floor(o.xz * 3.0)); tintv = COLOR.rgb * mix(vec3(0.86, 0.92, 0.80), vec3(1.12, 1.05, 0.96), r); zs = snow_zone(w);
}
void fragment() {
	vec4 t = texture(leaf, vec2(UV.x, 1.0 - UV.y)); float lod = textureQueryLod(leaf, UV).x; ALPHA = t.a * (1.0 + max(lod, 0.0) * 0.28); ALPHA_SCISSOR_THRESHOLD = 0.45; ALPHA_ANTIALIASING_EDGE = 0.3; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(leaf, 0));
	vec3 c = t.rgb * tintv; float s = zs * snowy * smoothstep(0.35, 0.75, upn + (t.g - 0.15) * 1.2 + (hash21(floor(UV * 60.0)) - 0.5) * 0.25);
	c = mix(c, vec3(0.80, 0.87, 0.95), s); ALBEDO = c; NORMAL = normalize(vn); ROUGHNESS = 0.75; SPECULAR = 0.25; BACKLIGHT = back * (1.0 - s) * 0.8;
}
