shader_type spatial;
render_mode ambient_light_disabled, specular_disabled;
// Painted ground: flat colour shapes with brushed borders. Splat: R paving, G path, B snow, A meadow. Slopes become chiselled cliff.
#include "world_common.gdshaderinc"
uniform sampler2D height_map : filter_nearest, repeat_disable;
uniform sampler2D normal_map : filter_linear, repeat_disable;
uniform sampler2D splat_map : filter_linear, repeat_disable;
uniform vec2 origin = vec2(-224.0, -480.0);
uniform vec2 msize = vec2(449.0, 961.0);
uniform float lamp = 0.5;
uniform float use_mesh = 0.0;   // 1 = floating islands: keep the mesh as it is
uniform vec3 ring_a : source_color = vec3(0.54, 0.98, 1.0); uniform vec3 ring_b : source_color = vec3(1.0, 0.70, 0.93); uniform vec3 ring_floor : source_color = vec3(0.68, 0.66, 0.81);
uniform vec4 arena = vec4(0.0);  // x, z, radius, 1 = on: glowing stage rings
varying vec3 wp; varying float br; varying vec3 mn;
void vertex() {
	mn = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	if (use_mesh > 0.5) { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; } else {
	wp = (MODEL_MATRIX * vec4(VERTEX.x, 0.0, VERTEX.z, 1.0)).xyz; ivec2 q = clamp(ivec2(round(wp.xz - origin)), ivec2(0), ivec2(msize) - 1);
	VERTEX.y = texelFetch(height_map, q, 0).r - VERTEX.y * -1.0; wp.y = VERTEX.y; NORMAL = vec3(0, 1, 0); }
}
void fragment() {
	vec2 suv = (wp.xz - origin + 0.5) / msize; vec3 n = use_mesh > 0.5 ? normalize(mn) : normalize(texture(normal_map, suv).xyz * 2.0 - 1.0); vec2 dx = dFdx(wp.xz), dy = dFdy(wp.xz);
	vec4 so = textureGrad(tex_alb, vec3(wp.xz * 0.14, 7.0), dx * 0.14, dy * 0.14); vec4 gr = textureGrad(tex_alb, vec3(wp.xz * 0.20, 8.0), dx * 0.20, dy * 0.20); br = gr.a - 0.5; float jb = so.r + so.g - 1.0;
	vec2 jit = vec2(vnoise(wp.xz * 1.1), vnoise(wp.xz * 1.1 + 31.0)) - 0.5; vec4 sp = texture(splat_map, suv + jit * 1.8 / msize); float macro = vnoise(wp.xz * 0.045), mid = vnoise(wp.xz * 0.21); float dist = distance(CAMERA_POSITION_WORLD, wp);
	float detail = mix(1.0, 0.45, smoothstep(20.0, 120.0, dist)); vec3 em = vec3(0.0);
	float cold = map_kind > 0.5 ? 0.0 : smoothstep(-90.0, -140.0, wp.z);
	// earth
	float e1 = smoothstep(0.47, 0.53, mid + jb * 1.2); vec3 col = mix(mix(vec3(0.76, 0.60, 0.46), vec3(0.86, 0.71, 0.54), e1), vec3(0.74, 0.79, 0.93) + 0.05 * e1, cold) * mix(vec3(1.0), so.rgb * 2.0, detail);
	// path: pale sand with a darker trodden border
	float pk = sp.g + jb * 0.9; vec3 path = mix(mix(vec3(0.91, 0.83, 0.71), vec3(0.96, 0.89, 0.78), smoothstep(0.45, 0.55, macro + jb)), mix(vec3(0.86, 0.90, 0.99), vec3(0.93, 0.95, 1.0), smoothstep(0.45, 0.55, macro + jb)), cold) * mix(vec3(1.0), so.rgb * 2.0, detail); col = mix(col, mix(mix(vec3(0.87, 0.75, 0.60), vec3(0.70, 0.78, 0.95), cold), path, smoothstep(0.52, 0.58, pk)), smoothstep(0.38, 0.42, pk));
	// meadow, with a darker rim where it meets earth
	float gk = sp.a + br * 0.45; vec3 g = pow(meadow(wp.xz, br), vec3(0.4545)); float gs = gust(wp.xz, TIME) * smoothstep(30.0, 90.0, dist); g = mix(g, vec3(0.86, 0.97, 0.50), gs * 0.42); g *= mix(vec3(1.0), gr.rgb * 2.0, detail * 0.75); col = mix(col, mix(g * vec3(0.62, 0.82, 0.70), g, smoothstep(0.44, 0.54, gk)), smoothstep(0.34, 0.38, gk));
	float pav = sp.r;
	if (pav > 0.01) {
		vec2 pc = wp.xz - vec2(0.0, 6.0); float r = length(pc); vec2 uv = wp.xz * 0.17; vec3 tint = vec3(0.98, 0.90, 0.76); vec2 gdx = dx * 0.17, gdy = dy * 0.17; bool polar = false; float ps = 0.17;
		vec2 ac = wp.xz - vec2(0.0, -400.0); float ar = length(ac);
		if (map_kind < 0.5) {
			if (r < 27.6 && wp.z > -9.0 && wp.y < 24.6) { polar = true; vec2 fc = wp.xz - vec2(0.0, 10.0); float fr = length(fc), fa = atan(fc.y, fc.x); uv = vec2(fa * floor(max(4.0, fr * ps * 6.2832)) / 6.2832 , fr * ps);
				float band = smoothstep(0.10, 0.0, abs(fr - 7.6) - 0.55) + smoothstep(0.10, 0.0, abs(fr - 15.0) - 0.40); float key = step(0.5, fract(fa * 24.0 / 6.2832)); tint = mix(vec3(1.0, 0.93, 0.80), mix(vec3(0.10, 0.62, 0.70), vec3(0.98, 0.45, 0.30), key), clamp(band, 0.0, 1.0) * 0.92);
				float ray = smoothstep(0.16, 0.10, abs(fract(fa * 8.0 / 6.2832) - 0.5) * fr * 0.7854) * step(8.3, fr) * step(fr, 14.5); tint = mix(tint, vec3(1.0, 0.72, 0.34), ray * 0.85); }
			else if (ar < 31.5) { polar = true; float fa = atan(ac.y, ac.x); uv = vec2(fa * floor(max(4.0, ar * ps * 6.2832)) / 6.2832, ar * ps); tint = vec3(0.68, 0.78, 0.98); }
			else if (abs(wp.x) < 27.6 && wp.y > 31.0 && wp.z < -24.0 && wp.z > -68.0) { vec2 q = floor(wp.xz / 1.5); tint = mix(vec3(1.0, 0.96, 0.86), vec3(0.98, 0.80, 0.62), mod(q.x + q.y, 2.0) * 0.7); uv = wp.xz / 1.5 * 0.125; gdx = dx / 12.0; gdy = dy / 12.0; }
			else if (wp.z < -92.0) { tint = vec3(0.74, 0.80, 0.94); }
		} else if (map_kind > 1.5) { ivec2 q = ivec2(floor(wp.xz / 3.0)); tint = mix(vec3(0.96, 0.93, 0.98), vec3(0.33, 0.26, 0.48), float((q.x + q.y) & 1)); uv = wp.xz / 3.0 * 0.125; gdx = dx / 24.0; gdy = dy / 24.0; }
		vec4 a = polar ? textureLod(tex_alb, vec3(uv, 6.0), clamp(log2(max(length(dx), length(dy)) * ps * 512.0), 0.0, 6.0)) : textureGrad(tex_alb, vec3(uv, 6.0), gdx, gdy);
		float k = smoothstep(0.42, 0.52, pav + (a.a - 0.4) * 0.45); vec3 c2 = tint * mix(vec3(1.0), a.rgb * 2.0, 0.85) * mix(vec3(0.95, 0.96, 1.03), vec3(1.04, 1.01, 0.97), smoothstep(0.44, 0.56, mid));
		float moss = smoothstep(0.50, 0.62, vnoise(wp.xz * 0.30)) * smoothstep(0.40, 0.20, a.a) * step(map_kind, 1.5); c2 = mix(c2, vec3(0.52, 0.74, 0.40), moss * 0.85 * step(-92.0, wp.z));
		if (map_kind < 0.5 && ar < 31.5) { float ring = smoothstep(0.10, 0.04, abs(ar - 10.0) - 0.12) + smoothstep(0.10, 0.04, abs(ar - 24.0) - 0.12); float sp2 = smoothstep(0.14, 0.09, abs(fract(atan(ac.y, ac.x) * 12.0 / 6.2832) - 0.5) * ar * 0.5236) * step(10.0, ar) * step(ar, 24.0); c2 = mix(c2, vec3(1.0, 0.74, 0.28), clamp(sp2, 0.0, 1.0) * 0.8); c2 = mix(c2, vec3(0.45, 0.92, 1.0), clamp(ring, 0.0, 1.0)); em = vec3(0.10, 0.42, 0.60) * clamp(ring, 0.0, 1.0) * 0.6; }
		col = mix(col, c2, k);
	}
	if (arena.w > 0.5) {
		vec2 q = wp.xz - arena.xy; float r = length(q) / arena.z, a = atan(q.y, q.x); float w = 0.10 / arena.z; float ring = 0.0; for (int i = 0; i < 4; i++) { ring += smoothstep(w * 1.6, w, abs(r - (0.18 + 0.273 * float(i)))); }
		float star = abs(fract(a * 5.0 / 6.2832 + 0.25) - 0.5) * 2.0; float sr = mix(0.18, 0.72, star * star); ring += smoothstep(w * 2.2, w * 1.4, abs(r - sr)) * step(0.18, r); float beat = 0.6 + 0.4 * sin(TIME * 2.0 - r * 9.0);
		vec3 rc = pow(mix(ring_a, ring_b, smoothstep(0.3, 0.8, r)), vec3(0.4545)); ring = clamp(ring, 0.0, 1.0) * step(r, 1.03) * smoothstep(0.6, 0.9, n.y); col = mix(col, rc, ring); em += rc * ring * 0.55 * beat; col = mix(col, pow(ring_floor, vec3(0.4545)) * mix(0.92, 1.08, step(0.5, fract(r * 11.0))), step(r, 1.02) * (1.0 - ring) * 0.72 * smoothstep(0.6, 0.9, n.y));
	}
	// cliffs: painted planes with warm and cool strata
	float slope = 1.0 - n.y; float rk = smoothstep(0.24, 0.29, slope + (mid - 0.5) * 0.10 + br * 0.06);
	if (rk > 0.01) {
		vec3 w = pow(abs(n), vec3(6.0)); w /= w.x + w.y + w.z; vec3 q = wp * 0.034; vec3 ddx = dFdx(q), ddy = dFdy(q); vec4 rr = textureGrad(tex_alb, vec3(q.zy, 5.0), ddx.zy, ddy.zy) * w.x + textureGrad(tex_alb, vec3(q.xz, 5.0), ddx.xz, ddy.xz) * w.y + textureGrad(tex_alb, vec3(q.xy, 5.0), ddx.xy, ddy.xy) * w.z;
		col = mix(col, cliff_col(wp, rr.a - 0.5) * mix(vec3(1.0), rr.rgb * 2.0, 0.75), rk);
	}
	if (sp.b > 0.01) { vec4 a = textureGrad(tex_alb, vec3(wp.xz * 0.07, 9.0), dx * 0.07, dy * 0.07); float k = smoothstep(0.44, 0.50, sp.b + (a.a - 0.5) * 0.30 + br * 0.10 - smoothstep(0.32, 0.46, slope + (mid - 0.5) * 0.14) * 1.1); vec3 sc = mix(vec3(0.80, 0.88, 1.0), vec3(0.95, 0.98, 1.0), smoothstep(0.42, 0.50, macro + (a.a - 0.5) * 0.4)) * mix(vec3(1.0), a.rgb * 2.0, 0.8); col = mix(col, sc, k); }
	float wet = map_kind > 0.5 ? 0.0 : smoothstep(1.7, 1.3, wp.y + jb); col *= mix(vec3(1.0), vec3(0.62, 0.66, 0.72), wet);
	NORMAL = normalize((VIEW_MATRIX * vec4(n, 0.0)).xyz); ALBEDO = to_lin(clamp(col * vec3(0.945, 0.94, 0.93), vec3(0.0), vec3(0.93))); EMISSION = ALBEDO * shade(n, 1.0) + em; ROUGHNESS = 1.0; SPECULAR = 0.0;
}
void light() { float s = toon_ramp(dot(NORMAL, LIGHT) + br * 0.06, ATTENUATION, 0.10, 0.04, LIGHT_IS_DIRECTIONAL); DIFFUSE_LIGHT += LIGHT_COLOR / PI * s * LIT; }
