shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, skip_vertex_transform;
#include "world_common.gdshaderinc"
// Grass cells share one MultiMesh. Every clump finds its own ground, colour and size from the terrain maps.
uniform sampler2D height_map : filter_nearest, repeat_disable;
uniform sampler2D splat_map : filter_linear, repeat_disable;
uniform vec2 origin = vec2(-224.0, -480.0); uniform vec2 msize = vec2(449.0, 961.0);
uniform float r_in = 0.0; uniform float r_out = 60.0;
varying vec3 gc; varying float hh;
float gh(vec2 p) { vec2 q = clamp(p - origin, vec2(0.0), msize - 1.01); ivec2 i = ivec2(floor(q)); vec2 f = q - vec2(i); float b = texelFetch(height_map, i + ivec2(1, 0), 0).r, c = texelFetch(height_map, i + ivec2(0, 1), 0).r; if (f.x + f.y <= 1.0) { float a = texelFetch(height_map, i, 0).r; return a + (b - a) * f.x + (c - a) * f.y; } float d = texelFetch(height_map, i + ivec2(1, 1), 0).r; return d + (c - d) * (1.0 - f.x) + (b - d) * (1.0 - f.y); }
void vertex() {
	vec3 o = (MODEL_MATRIX * vec4(0, 0, 0, 1)).xyz; float r = hash21(floor(o.xz * 7.0)); vec4 sp = textureLod(splat_map, (o.xz - origin + 0.5) / msize, 0.0);
	float d = distance(o.xz, CAMERA_POSITION_WORLD.xz); float tuft = vnoise(o.xz * 0.16) * 0.7 + vnoise(o.xz * 0.6 + 7.0) * 0.5;
	float keep = step(r, sp.a * 1.15 - 0.12) * smoothstep(0.25, 0.5, tuft) ; float s = keep * (0.55 + 0.75 * tuft) * mix(0.8, 1.15, r) * smoothstep(r_out, r_out - 14.0, d) * smoothstep(r_in - 6.0, r_in, d);
	float y = gh(o.xz); vec3 v = (MODEL_MATRIX * vec4(VERTEX, 0.0)).xyz * s; hh = UV.y; vec3 w = vec3(o.x + v.x, y + v.y, o.z + v.z); w.y += (gh(w.xz) - y) * step(0.01, s); w.xz += wind_at(w, TIME) * hh * hh * 0.13 * s; 
	if (s < 0.02) { w = vec3(o.x, -50.0, o.z); }
	VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz; NORMAL = normalize((VIEW_MATRIX * vec4(normalize(NORMAL * 0.5 + vec3(0, 1, 0)), 0.0)).xyz);
	float macro = vnoise(o.xz * 0.045), mid = vnoise(o.xz * 0.21); vec3 g = mix(vec3(0.30, 0.31, 0.08), vec3(0.66, 0.52, 0.19), macro * 0.75 + mid * 0.35); g = mix(g, vec3(0.18, 0.27, 0.07), smoothstep(0.55, 0.9, vnoise(o.xz * 0.08 + 9.0)) * 0.7);
	gc = g * mix(0.55, 1.25, hh) * mix(0.85, 1.15, COLOR.r); gc = mix(gc, vec3(0.80, 0.66, 0.34), hh * hh * step(0.7, COLOR.g) * 0.7);
}
void fragment() { if (!FRONT_FACING) { NORMAL = -NORMAL; } ALBEDO = gc; ROUGHNESS = 0.8; SPECULAR = 0.2; AO = mix(0.55, 1.0, hh); BACKLIGHT = gc * 0.55; }
