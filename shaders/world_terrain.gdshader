shader_type spatial;
// Ground. splat: R paving, G path, B snow, A grass. splat2: R hero plaza slabs, G sand, B litter, A damp hollows. Slopes become rock. Layers meet by height, not by blur.
#include "world_common.gdshaderinc"
uniform sampler2D height_map : filter_nearest, repeat_disable;
uniform sampler2D normal_map : filter_linear, repeat_disable;
uniform sampler2D splat_map : filter_linear, repeat_disable;
uniform sampler2D splat2_map : filter_linear, repeat_disable, hint_default_black;
uniform sampler2D slab_a : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;   // laid floor of the map: plaza limestone or royal marble, 2K
uniform sampler2D slab_n : filter_linear_mipmap_anisotropic, repeat_enable, hint_default_white;
uniform float slab_m = 7.0; uniform vec3 slab_tint = vec3(0.50, 0.46, 0.385); uniform float slab_metal = 0.0; uniform float hero_all = 0.0;
uniform vec2 origin = vec2(-224.0, -480.0); uniform vec2 msize = vec2(449.0, 961.0);
uniform float use_mesh = 0.0;     // 1 = floating islands: keep the mesh as it is
uniform vec4 arena = vec4(0.0);   // x, z, radius, 1 = on: inlaid stage rings
uniform vec3 ring_col : source_color = vec3(0.55, 0.42, 0.22); uniform vec3 ring_glow : source_color = vec3(0.2, 0.5, 0.9); uniform float ring_power = 0.0;
uniform vec3 grass_g : source_color = vec3(0.26, 0.29, 0.11); uniform vec3 grass_d : source_color = vec3(0.44, 0.39, 0.20);
uniform vec3 rock_a : source_color = vec3(0.56, 0.51, 0.44); uniform vec3 rock_b : source_color = vec3(0.40, 0.375, 0.35);
uniform float sea_level = -1000.0; uniform float caustic = 0.0;
varying vec3 wp; varying vec3 mn;
void vertex() {
	mn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	if (use_mesh > 0.5) { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; } else {
	wp = (MODEL_MATRIX * vec4(VERTEX.x, 0.0, VERTEX.z, 1.0)).xyz; ivec2 q = clamp(ivec2(round(wp.xz - origin)), ivec2(0), ivec2(msize) - 1);
	VERTEX.y = texelFetch(height_map, q, 0).r + VERTEX.y; wp.y = VERTEX.y; NORMAL = vec3(0, 1, 0); }
}
void put(inout Surf s, Surf a, float w) { if (w <= 0.001) { return; } float k = clamp((w - 0.5) * 2.2 + 0.5 + (a.h - s.h) * 0.9 * (1.0 - abs(w * 2.0 - 1.0)), 0.0, 1.0); k = smoothstep(0.0, 1.0, k); s.col = mix(s.col, a.col, k); s.n = mix(s.n, a.n, k); s.rough = mix(s.rough, a.rough, k); s.ao = mix(s.ao, a.ao, k); s.h = mix(s.h, a.h, k); }
// flat layer sampled twice at odd angles and mixed by noise, so the tile never shows
Surf flat2(float l, vec2 p, vec2 dx, vec2 dy, float sc, vec3 tint, float mixer) { Surf a = layer(l, p * sc, dx * sc, dy * sc, tint); float s2 = sc * 0.37; mat2 r = mat2(vec2(0.8, 0.6), vec2(-0.6, 0.8)); Surf b = layer(l, r * p * s2, r * dx * s2, r * dy * s2, tint); vec2 q = vec2(b.n.x, -b.n.y); b.n.xy = vec2(dot(r[0], q), -dot(r[1], q)); float k = smoothstep(0.30, 0.70, mixer + (b.h - a.h) * 0.3); a.col = mix(a.col, b.col, k * 0.75); a.n.xy = mix(a.n.xy, b.n.xy, k * 0.5); a.h = mix(a.h, b.h, k * 0.6); a.rough = mix(a.rough, b.rough, k * 0.6); return a; }
void fragment() {
	vec2 suv = (wp.xz - origin + 0.5) / msize; vec3 n = use_mesh > 0.5 ? normalize(mn) : normalize(texture(normal_map, suv).xyz * 2.0 - 1.0); vec2 dx = dFdx(wp.xz), dy = dFdy(wp.xz); float dist = distance(CAMERA_POSITION_WORLD, wp);
	float macro = fbm(wp.xz * 0.035), mid = vnoise(wp.xz * 0.21), fine = vnoise(wp.xz * 1.3); vec2 jit = vec2(vnoise(wp.xz * 1.1), vnoise(wp.xz * 1.1 + 31.0)) - 0.5;
	vec4 sp = texture(splat_map, suv + jit * 1.4 / msize), s2 = texture(splat2_map, suv + jit * 1.4 / msize); float slope = 1.0 - n.y; float cold = map_kind > 0.5 ? 0.0 : smoothstep(-95.0, -150.0, wp.z); float metal = 0.0; float porous = 0.95; vec3 em = vec3(0.0);
	// soil under everything
	Surf s = flat2(map_kind > 0.5 ? L_PATH : L_LITTER, wp.xz, dx, dy, 0.30, mix(vec3(0.185, 0.145, 0.100), vec3(0.17, 0.16, 0.15), cold) * mix(0.8, 1.2, mid), macro);
	if (s2.b > 0.02) { put(s, flat2(L_LITTER, wp.xz, dx, dy, 0.42, vec3(0.20, 0.125, 0.065) * mix(0.75, 1.3, fine), mid), s2.b); }
	if (sp.a > 0.02) { float dry = smoothstep(0.38, 0.66, fbm(wp.xz * 0.055 + 9.0) + (mid - 0.5) * 0.25); vec3 g = mix(grass_g, grass_d, dry); put(s, flat2(L_GRASS, wp.xz, dx, dy, 0.36, g * mix(0.72, 1.20, macro), mid), smoothstep(0.12, 0.72, sp.a)); }
	if (sp.g > 0.02) { put(s, flat2(L_PATH, wp.xz, dx, dy, 0.34, mix(vec3(0.42, 0.34, 0.245), vec3(0.34, 0.34, 0.35), cold) * mix(0.82, 1.14, mid), macro), smoothstep(0.15, 0.80, sp.g)); }
	if (s2.g > 0.02) { Surf sd = flat2(L_SAND, wp.xz, dx, dy, 0.28, vec3(0.46, 0.375, 0.26) * mix(0.88, 1.08, macro), mid); Surf rp = layer(L_RIPPLE, wp.xz * 0.40, dx * 0.40, dy * 0.40, vec3(0.46, 0.38, 0.265)); float rk = smoothstep(0.35, 0.65, vnoise(wp.xz * 0.11 + 4.0)); sd.n.xy = mix(sd.n.xy * 0.5, rp.n.xy, rk * 0.8); sd.col = mix(sd.col, rp.col, rk * 0.5); sd.rough = 0.92; put(s, sd, smoothstep(0.1, 0.7, s2.g)); }
	if (sp.r > 0.02) {
		float hero = max(smoothstep(0.35, 0.65, s2.r), hero_all); Surf c;
		if (hero > 0.01) { float k = 1.0 / slab_m; vec4 a = textureGrad(slab_a, wp.xz * k, dx * k, dy * k), b = textureGrad(slab_n, wp.xz * k, dx * k, dy * k); c.col = unpack_col(a.rgb) * slab_tint; c.h = a.a; c.n = vec3((b.rg * 2.0 - 1.0) * vec2(1.0, 1.0), 0.0); c.rough = b.b; c.ao = b.a; float w2 = fbm(wp.xz * 0.12 + 3.0); c.col *= mix(0.80, 1.14, w2) * mix(vec3(0.96, 0.99, 1.03), vec3(1.03, 1.0, 0.95), mid);
			if (slab_metal > 0.5) { metal = step(0.75, a.a) * hero; } else { float trod = smoothstep(0.55, 0.75, fbm(wp.xz * 0.30)); c.col *= 1.0 - 0.10 * trod; } porous = slab_metal > 0.5 ? 0.0 : 0.62; }
		if (hero < 0.99) { Surf q = layer(L_COBBLE, wp.xz * 0.36, dx * 0.36, dy * 0.36, mix(vec3(0.40, 0.365, 0.31), vec3(0.34, 0.34, 0.34), cold) * mix(0.78, 1.12, macro)); q.rough = mix(q.rough, 0.85, 0.5); if (hero > 0.01) { s.h = 0.5; put(q, c, hero); } c = q; }
		put(s, c, smoothstep(0.22, 0.78, sp.r + (fine - 0.5) * 0.10));
		float weeds = smoothstep(0.62, 0.80, vnoise(wp.xz * 0.24 + 11.0) * 0.8 + (0.5 - c.h) * 0.9) * step(slab_metal, 0.5) * (1.0 - cold); s.col = mix(s.col, vec3(0.075, 0.095, 0.030), weeds * 0.65 * smoothstep(0.5, 0.2, c.h)); }
	// rock on slopes
	float rk = smoothstep(0.20, 0.34, slope + (mid - 0.5) * 0.10 + (0.5 - s.h) * 0.06);
	if (rk > 0.01) {
		vec3 gx = dFdx(wp), gy = dFdy(wp); vec3 rt = mix(rock_a, rock_b, smoothstep(0.3, 0.7, vnoise(vec2(wp.y * 0.16 + macro * 2.0, 3.0)) * 0.7 + macro * 0.3)); rt = mix(rt, vec3(0.36, 0.37, 0.40), cold); Surf r1 = tri(L_ROCK, wp * 0.055, n, gx * 0.055, gy * 0.055, rt, 5.0, false); Surf r2 = tri(L_ROCK, wp * 0.23 + 0.37, n, gx * 0.23, gy * 0.23, vec3(1.0), 5.0, false);
		// broad relief: beds, clefts and hollows that still read from half a kilometre away
		Surf r0 = tri(L_ROCK, wp * vec3(0.013, 0.021, 0.013) + 0.7, n, gx * 0.017, gy * 0.017, vec3(1.0), 5.0, false); float bed = vnoise(vec2(wp.y * 0.55 + macro * 7.0 + mid * 1.5, 1.0)), cleft = vnoise(vec2((wp.x + wp.z * 0.7) * 0.16 + macro * 2.0, wp.y * 0.025)) ; float hollow = use_mesh > 0.5 ? 0.5 : texture(normal_map, suv).a;
		r1.col *= mix(0.62, 1.12, bed) * mix(0.55, 1.10, smoothstep(0.22, 0.52, cleft)) * mix(0.42, 1.30, smoothstep(0.18, 0.80, hollow)) * mix(vec3(1.0), r0.col, 0.75); r1.n += r0.n * 1.6 + vec3(0.0, (bed - 0.5) * 0.9, 0.0);
		r1.col *= mix(vec3(1.0), r2.col, 0.55 * smoothstep(120.0, 15.0, dist)); r1.n = r1.n * 1.2 + r2.n * 0.7 * smoothstep(120.0, 20.0, dist); r1.h = r1.h * 0.6 + r2.h * 0.4; r1.ao *= r2.ao;
		float ledge = smoothstep(0.30, 0.62, n.y + (r1.h - 0.5) * 0.35 + (macro - 0.5) * 0.3) * (1.0 - cold) * step(map_kind, 1.5); r1.col = mix(r1.col, mix(grass_g, grass_d, macro) * 0.8 * (0.6 + r1.h), ledge * 0.75); r1.rough = mix(r1.rough, 0.95, 0.4);
		vec3 bn = r1.n; float k = clamp(rk, 0.0, 1.0); s.col = mix(s.col, r1.col, k); s.rough = mix(s.rough, r1.rough, k); s.ao = mix(s.ao, r1.ao, k); s.h = mix(s.h, r1.h, k); metal *= 1.0 - k; porous = mix(porous, 0.7, k);
		n = normalize(n + bn * k * 1.0 + vec3(s.n.x, 0.0, -s.n.y) * (1.0 - k)); }
	else { n = normalize(n + vec3(s.n.x, 0.0, -s.n.y) * 1.0 * smoothstep(120.0, 30.0, dist)); }
	if (arena.w > 0.5) { vec2 q = wp.xz - arena.xy; float r = length(q), a = atan(q.y, q.x); float ring = 0.0; for (int i = 0; i < 4; i++) { ring = max(ring, smoothstep(0.16, 0.12, abs(r - arena.z * (0.18 + 0.273 * float(i))))); } float sp12 = smoothstep(0.10, 0.07, abs(fract(a * 12.0 / 6.2832) - 0.5) * r * 0.5236) * step(arena.z * 0.18, r) * step(r, arena.z * 0.453); ring = clamp(max(ring, sp12), 0.0, 1.0) * step(slope, 0.2) * smoothstep(0.25, 0.45, s.h + fine * 0.3); s.col = mix(s.col, ring_col, ring); metal = max(metal, ring * 0.9); s.rough = mix(s.rough, 0.38, ring); em += ring_glow * ring * ring_power * (0.7 + 0.3 * sin(TIME * 1.3 - r * 0.4)); }
	// water: rain on the ground, puddles in the hollows, the wet edge of the sea
	float shore = smoothstep(sea_level + 0.75, sea_level + 0.10, wp.y + (mid - 0.5) * 0.5); float wet = max(wetness, shore * 0.9); float pud = smoothstep(0.55, 0.62, fbm(wp.xz * 0.17 + 21.0) + s2.a * 0.25 - s.h * 0.16 + wetness * 0.10) * smoothstep(0.45, 0.95, wetness) * smoothstep(0.03, 0.008, slope) * (1.0 - smoothstep(0.3, 0.7, sp.a) * 0.6);
	soak(s.col, s.rough, wet, porous); s.col *= 1.0 - 0.35 * pud; s.rough = mix(s.rough, 0.04, pud);
	if (pud > 0.01) { vec2 q = wp.xz * 2.2; vec2 g = floor(q), f = fract(q) - 0.5; float r0 = hash21(g), ph = fract(TIME * (0.9 + r0) + r0 * 7.0); vec2 o = (vec2(hash21(g + 3.0), hash21(g + 9.0)) - 0.5) * 0.4; float d = length(f - o); float rip = sin((d - ph * 0.45) * 42.0) * smoothstep(0.10, 0.0, abs(d - ph * 0.45)) * (1.0 - ph); vec3 pn = normalize(vec3((f - o) / max(d, 0.01) * rip * 0.35, 1.0).xzy); n = normalize(mix(n, pn, pud)); }
	if (sp.b > 0.01) { float k = smoothstep(0.30, 0.62, sp.b + (s.h - 0.5) * -0.35 - smoothstep(0.30, 0.50, slope) * 1.1); if (k > 0.0) { Surf sn = flat2(L_SNOW, wp.xz, dx, dy, 0.16, vec3(0.62, 0.655, 0.71), mid); s.col = mix(s.col, sn.col, k); s.rough = mix(s.rough, 0.70, k); s.ao = mix(s.ao, 1.0, k); n = normalize(mix(n, normalize(vec3(0.0, 1.0, 0.0) + vec3(sn.n.x, 0.0, -sn.n.y) * 0.8), k * 0.6)); metal *= 1.0 - k; em *= 1.0 - k; } }
	if (caustic > 0.0 && wp.y < sea_level) { float d = sea_level - wp.y; vec2 q = wp.xz * 0.55; float t = TIME * 0.55; vec2 w = vec2(vnoise(q + t), vnoise(q + 9.0 - t)) * 1.3; float a = vnoise(q * 1.9 + w + t * 0.6), b = vnoise(q * 2.3 - w - t * 0.5 + 5.0); float c = pow(1.0 - abs(a - b), 9.0); s.col *= 1.0 + caustic * c * 1.6 * smoothstep(0.0, 0.35, d) * smoothstep(5.0, 0.8, d); }
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); ALBEDO = clamp(s.col, vec3(0.0), vec3(0.90)); ROUGHNESS = clamp(s.rough, 0.03, 1.0); METALLIC = metal; SPECULAR = 0.5; AO = s.ao; AO_LIGHT_AFFECT = 0.25; EMISSION = em;
}
