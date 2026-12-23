shader_type spatial;
render_mode cull_disabled, skip_vertex_transform;
// Grass cells share one MultiMesh. Every clump finds its own ground, colour, kind and size from the terrain maps. UV picks one of the painted clump cards.
#include "world_common.gdshaderinc"
uniform sampler2D height_map : filter_nearest, repeat_disable; uniform sampler2D splat_map : filter_linear, repeat_disable; uniform sampler2D splat2_map : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D leaf : filter_linear_mipmap_anisotropic, repeat_disable, source_color;
uniform vec2 origin = vec2(-224.0, -480.0); uniform vec2 msize = vec2(449.0, 961.0);
uniform float r_in = 0.0; uniform float r_out = 60.0; uniform float dens = 1.0;
uniform vec3 grass_g : source_color = vec3(0.26, 0.29, 0.11); uniform vec3 grass_d : source_color = vec3(0.44, 0.39, 0.20); uniform float lush = 1.0;
varying vec3 gc; varying float hh; varying float sh;
float gh(vec2 p) { vec2 q = clamp(p - origin, vec2(0.0), msize - 1.01); ivec2 i = ivec2(floor(q)); vec2 f = q - vec2(i); float b = texelFetch(height_map, i + ivec2(1, 0), 0).r, c = texelFetch(height_map, i + ivec2(0, 1), 0).r; if (f.x + f.y <= 1.0) { float a = texelFetch(height_map, i, 0).r; return a + (b - a) * f.x + (c - a) * f.y; } float d = texelFetch(height_map, i + ivec2(1, 1), 0).r; return d + (c - d) * (1.0 - f.x) + (b - d) * (1.0 - f.y); }
void vertex() {
	vec3 o = (MODEL_MATRIX * vec4(0, 0, 0, 1)).xyz; float r = hash21(floor(o.xz * 7.0)), r2 = fract(r * 7.3); vec2 suv = (o.xz - origin + 0.5) / msize; vec4 sp = textureLod(splat_map, suv, 0.0), s2 = textureLod(splat2_map, suv, 0.0);
	float d = distance(o.xz, CAMERA_POSITION_WORLD.xz); float tuft = vnoise(o.xz * 0.16) * 0.7 + vnoise(o.xz * 0.6 + 7.0) * 0.5; float dry = smoothstep(0.38, 0.66, vnoise(o.xz * 0.055 + 9.0) * 0.5 + vnoise(o.xz * 0.117 + 26.27) * 0.3 + vnoise(o.xz * 0.26 + 45.6) * 0.2 + (r2 - 0.5) * 0.30);
	float cover = max(sp.a * 1.5 - 0.30, (s2.b - 0.5) * 0.4); float keep = step(r, cover * dens); float s = keep * (0.42 + 0.95 * smoothstep(0.25, 0.95, tuft)) * mix(0.70, 1.25, r2) * mix(0.55, 1.0, smoothstep(0.3, 0.9, sp.a)) * smoothstep(r_out, r_out - 16.0, d) * smoothstep(r_in - 6.0, r_in, d) * lush;
	float y = gh(o.xz); vec2 e = vec2(1.0, 0.0); vec3 gn = normalize(vec3(gh(o.xz - e.xy) - gh(o.xz + e.xy), 2.0, gh(o.xz - e.yx) - gh(o.xz + e.yx))); if (s > 0.0 && map_kind > 0.5) { if (gn.y < 0.75) { s = 0.0; } }   // never hang over a rim
	vec3 v = (MODEL_MATRIX * vec4(VERTEX, 0.0)).xyz * s; hh = COLOR.r; vec3 w = vec3(o.x + v.x, y + v.y, o.z + v.z); w.y += (gh(w.xz) - y) * step(0.01, s);
	vec2 wd = wind_at(w, TIME); float fl = sin(TIME * (2.7 + world_wind * 2.0) + o.x * 1.3 + o.z * 0.9) * (0.035 + 0.05 * world_wind); w.xz += (wd * 0.22 + fl) * hh * hh * s; w.y -= length(wd) * hh * hh * 0.05 * s;
	if (s < 0.02) { w = vec3(o.x, -500.0, o.z); }
	VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz; NORMAL = normalize((VIEW_MATRIX * vec4(normalize(gn * 2.2 + vec3(v.x, 0.0, v.z) * 0.8), 0.0)).xyz);
	float macro = vnoise(o.xz * 0.035) * 0.5 + vnoise(o.xz * 0.075 + 7.1) * 0.3 + 0.1; vec3 g = mix(grass_g, grass_d * 1.12, dry) * mix(0.72, 1.20, macro); gc = g * mix(vec3(0.92, 0.95, 0.9), vec3(1.12, 1.06, 0.95), COLOR.g) * 2.0; sh = mix(0.50, 1.0, smoothstep(0.0, 0.45, hh)); UV2 = vec2(snow_zone(w), 0.0);
}
void fragment() {
	vec4 t = texture(leaf, UV);
#if CURRENT_RENDERER == RENDERER_COMPATIBILITY
	float lod = 0.0;
#else
	float lod = textureQueryLod(leaf, UV).x;
#endif
	ALPHA = t.a * (1.0 + max(lod, 0.0) * 0.05); ALPHA_SCISSOR_THRESHOLD = 0.46; ALPHA_ANTIALIASING_EDGE = 0.2; ALPHA_TEXTURE_COORDINATE = UV * vec2(textureSize(leaf, 0));
	float l = dot(t.rgb, vec3(0.3, 0.6, 0.1)); vec3 c = gc * mix(vec3(l), t.rgb, 0.35) * 3.0; c = mix(c, vec3(0.60, 0.63, 0.68), UV2.x * smoothstep(0.35, 0.9, hh) * 0.75); float r = 0.70; soak(c, r, wetness * 0.8, 0.4);
	ALBEDO = clamp(c, vec3(0.0), vec3(0.85)); ROUGHNESS = r; SPECULAR = 0.10; AO = sh; AO_LIGHT_AFFECT = 0.30; BACKLIGHT = c * vec3(1.05, 1.1, 0.5) * 0.45 * sh;
	if (!FRONT_FACING) { NORMAL = -NORMAL; }   // the engine turns the back side downwards, blades are lit from above on both
}
