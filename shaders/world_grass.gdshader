shader_type spatial;
render_mode cull_disabled, ambient_light_disabled, specular_disabled, skip_vertex_transform, depth_draw_always;
#include "world_common.gdshaderinc"
// Grass cells share one MultiMesh. Every clump finds its own ground, colour and size from the terrain maps.
uniform sampler2D height_map : filter_nearest, repeat_disable;
uniform sampler2D splat_map : filter_linear, repeat_disable;
uniform vec2 origin = vec2(-224.0, -480.0); uniform vec2 msize = vec2(449.0, 961.0);
uniform float r_in = 0.0; uniform float r_out = 60.0; uniform float dens = 1.0;
varying vec3 gc; varying float hh; varying float gs;
float gh(vec2 p) { vec2 q = clamp(p - origin, vec2(0.0), msize - 1.01); ivec2 i = ivec2(floor(q)); vec2 f = q - vec2(i); float b = texelFetch(height_map, i + ivec2(1, 0), 0).r, c = texelFetch(height_map, i + ivec2(0, 1), 0).r; if (f.x + f.y <= 1.0) { float a = texelFetch(height_map, i, 0).r; return a + (b - a) * f.x + (c - a) * f.y; } float d = texelFetch(height_map, i + ivec2(1, 1), 0).r; return d + (c - d) * (1.0 - f.x) + (b - d) * (1.0 - f.y); }
void vertex() {
	vec3 o = (MODEL_MATRIX * vec4(0, 0, 0, 1)).xyz; float r = hash21(floor(o.xz * 7.0)); vec4 sp = textureLod(splat_map, (o.xz - origin + 0.5) / msize, 0.0);
	float d = distance(o.xz, CAMERA_POSITION_WORLD.xz); float tuft = vnoise(o.xz * 0.16) * 0.7 + vnoise(o.xz * 0.6 + 7.0) * 0.5;
	float keep = step(r, (sp.a * 1.5 - 0.35) * dens); float s = keep * (0.50 + 0.85 * smoothstep(0.25, 0.95, tuft)) * mix(0.8, 1.15, fract(r * 7.3)) * smoothstep(r_out, r_out - 16.0, d) * smoothstep(r_in - 6.0, r_in, d);
	float y = gh(o.xz); if (s > 0.0 && map_kind > 0.5) { if (max(max(abs(gh(o.xz + vec2(1.0, 0.0)) - y), abs(gh(o.xz - vec2(1.0, 0.0)) - y)), max(abs(gh(o.xz + vec2(0.0, 1.0)) - y), abs(gh(o.xz - vec2(0.0, 1.0)) - y))) > 1.2) { s = 0.0; } }   // never hang over a rim
	vec3 v = (MODEL_MATRIX * vec4(VERTEX, 0.0)).xyz * s; hh = 1.0 - UV.y; vec3 w = vec3(o.x + v.x, y + v.y, o.z + v.z); w.y += (gh(w.xz) - y) * step(0.01, s);
	gs = gust(o.xz, TIME); vec2 wd = wind_at(w, TIME); float fl = sin(TIME * 3.1 + o.x * 1.3 + o.z * 0.9) * 0.05; w.xz += (wd * (0.16 + 0.20 * gs) + fl) * hh * hh * s; w.y -= gs * hh * hh * 0.07 * s;
	if (s < 0.02) { w = vec3(o.x, -500.0, o.z); }
	VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz; NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz);
	vec3 g = meadow(o.xz, 0.0); vec3 tip = g * vec3(1.18, 1.14, 0.98) + vec3(0.05, 0.05, 0.01);
	gc = mix(g * mix(vec3(0.70, 0.86, 0.80), vec3(1.0), smoothstep(0.0, 0.45, hh)), tip, smoothstep(0.35, 1.0, hh)); gc *= mix(0.94, 1.06, COLOR.r); gc = mix(gc, vec3(0.93, 1.0, 0.62), gs * smoothstep(0.35, 0.8, hh) * 0.50);
}
void fragment() { NORMAL = normalize((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz); ALBEDO = clamp(gc, vec3(0.0), vec3(0.96)); EMISSION = ALBEDO * shade(vec3(0, 1, 0), 1.0); ROUGHNESS = 1.0; SPECULAR = 0.0; ALPHA = 1.0; /* drawn after the ink pass, so blades get no lines */ }
void light() { float s = toon_ramp(LIGHT_IS_DIRECTIONAL ? 0.6 : dot(NORMAL, LIGHT), ATTENUATION, 0.10, 0.03, LIGHT_IS_DIRECTIONAL); DIFFUSE_LIGHT += LIGHT_COLOR / PI * s * LIT; }
