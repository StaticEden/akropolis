shader_type spatial;
#include "world_common.gdshaderinc"
uniform sampler2D height_map : filter_nearest, repeat_disable;
uniform sampler2D normal_map : filter_linear, repeat_disable;
uniform sampler2D splat_map : filter_linear, repeat_disable;
uniform vec2 origin = vec2(-224.0, -480.0);
uniform vec2 msize = vec2(449.0, 961.0);
uniform float lamp = 0.5;
varying vec3 wp;
void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX.x, 0.0, VERTEX.z, 1.0)).xyz; ivec2 q = clamp(ivec2(round(wp.xz - origin)), ivec2(0), ivec2(msize) - 1);
	VERTEX.y = texelFetch(height_map, q, 0).r - VERTEX.y * -1.0; wp.y = VERTEX.y; NORMAL = vec3(0, 1, 0);
}
vec4 lay(vec2 uv, float l, vec2 dx, vec2 dy, inout vec3 nr) { nr = textureGrad(tex_nrm, vec3(uv, l), dx, dy).xyz; nr.xy = nr.xy * 2.0 - 1.0; return textureGrad(tex_alb, vec3(uv, l), dx, dy); }
void fragment() {
	vec2 suv = (wp.xz - origin + 0.5) / msize; vec3 n = normalize(texture(normal_map, suv).xyz * 2.0 - 1.0); 
	vec2 jit = vec2(vnoise(wp.xz * 1.7), vnoise(wp.xz * 1.7 + 31.0)) - 0.5; vec4 sp = texture(splat_map, suv + jit * 1.3 / msize);
	float macro = vnoise(wp.xz * 0.045), mid = vnoise(wp.xz * 0.21); float rad = length(wp.xz);
	vec2 dx = dFdx(wp.xz), dy = dFdy(wp.xz); vec3 nr = vec3(0, 0, 0.9), t; vec4 a;
	// base: packed warm earth
	a = lay(wp.xz * 0.23, 7.0, dx * 0.23, dy * 0.23, t); vec3 col = mix(vec3(0.42, 0.29, 0.17), vec3(0.56, 0.41, 0.25), macro) * a.rgb * 2.0; float hgt = a.a; nr = t; 
	// grass mat
	if (sp.a > 0.01) { a = lay(wp.xz * 0.31, 8.0, dx * 0.31, dy * 0.31, t); float k = smoothstep(0.25, 0.65, sp.a + (a.a - 0.4) * 0.5 - (hgt - 0.4) * 0.3); vec3 g = mix(vec3(0.34, 0.33, 0.10), vec3(0.62, 0.50, 0.19), macro * 0.75 + mid * 0.35); g = mix(g, vec3(0.20, 0.27, 0.08), smoothstep(0.55, 0.9, vnoise(wp.xz * 0.08 + 9.0)) * 0.7); col = mix(col, g * a.rgb * 2.1, k); nr = mix(nr, t, k); }
	// footpaths
	if (sp.g > 0.01) { a = lay(wp.zx * 0.33, 7.0, dx.yx * 0.33, dy.yx * 0.33, t); float k = smoothstep(0.2, 0.6, sp.g + (a.a - 0.4) * 0.5); col = mix(col, vec3(0.66, 0.50, 0.32) * a.rgb * 2.0 * mix(0.85, 1.1, mid), k); nr = mix(nr, vec3(t.yx, t.z), k); }
	float pav = sp.r;
	if (pav > 0.01) {
		vec2 pc = wp.xz - vec2(0.0, 6.0); float r = length(pc), an = atan(pc.y, pc.x); vec2 uv = wp.xz * 0.24; vec3 tint = vec3(0.86, 0.78, 0.65); vec2 gdx = dx * 0.24, gdy = dy * 0.24; bool polar = false;
		vec2 ac = wp.xz - vec2(0.0, -400.0); float ar = length(ac);
		if (r < 27.6 && wp.z > -9.0 && wp.y < 24.6) { polar = true; vec2 fc = wp.xz - vec2(0.0, 10.0); float fr = length(fc), fa = atan(fc.y, fc.x); uv = vec2(fa * floor(max(4.0, fr * 0.24 * 6.2832)) / 6.2832 , fr * 0.24);
			float band = smoothstep(0.10, 0.0, abs(fr - 7.6) - 0.55) + smoothstep(0.10, 0.0, abs(fr - 15.0) - 0.40);
			float key = step(0.5, fract(fa * 24.0 / 6.2832)); tint = mix(vec3(0.90, 0.82, 0.69), mix(vec3(0.10, 0.34, 0.37), vec3(0.62, 0.24, 0.13), key), clamp(band, 0.0, 1.0) * 0.85);
			float ray = smoothstep(0.16, 0.10, abs(fract(fa * 8.0 / 6.2832) - 0.5) * fr * 0.7854) * step(8.3, fr) * step(fr, 14.5); tint = mix(tint, vec3(0.66, 0.42, 0.24), ray * 0.75); }
		else if (ar < 31.5) { polar = true; float fa = atan(ac.y, ac.x); uv = vec2(fa * floor(max(4.0, ar * 0.2 * 6.2832)) / 6.2832, ar * 0.2); tint = vec3(0.50, 0.54, 0.64); }
		else if (abs(wp.x) < 27.6 && wp.y > 31.0 && wp.z < -24.0 && wp.z > -68.0) { vec2 q = floor(wp.xz / 1.5); tint = mix(vec3(0.92, 0.86, 0.75), vec3(0.70, 0.60, 0.47), mod(q.x + q.y, 2.0) * 0.55); uv = wp.xz / 1.5 * 0.125; gdx = dx / 12.0; gdy = dy / 12.0; }
		a = polar ? textureLod(tex_alb, vec3(uv, 6.0), clamp(log2(max(length(dx), length(dy)) * 0.24 * 512.0), 0.0, 7.0)) : textureGrad(tex_alb, vec3(uv, 6.0), gdx, gdy);
		t = polar ? textureLod(tex_nrm, vec3(uv, 6.0), clamp(log2(max(length(dx), length(dy)) * 0.24 * 512.0), 0.0, 7.0)).xyz : textureGrad(tex_nrm, vec3(uv, 6.0), gdx, gdy).xyz; t.xy = t.xy * 2.0 - 1.0;
		if (polar) { vec2 rd = normalize(ar < 40.0 ? ac : wp.xz - vec2(0.0, 10.0)); t.xy = vec2(-rd.y, rd.x) * t.x + rd * t.y; }
		float k = smoothstep(0.35, 0.65, pav + (a.a - 0.4) * 0.45); vec3 pc2 = tint * a.rgb * 2.05 * mix(0.88, 1.08, mid * 0.6 + macro * 0.4); pc2 = mix(pc2, pc2 * vec3(0.72, 0.70, 0.50), smoothstep(0.62, 0.85, vnoise(wp.xz * 0.5)) * (1.0 - a.a) * 0.9);
		if (ar < 31.5) { float ring = smoothstep(0.10, 0.02, abs(ar - 10.0) - 0.10) + smoothstep(0.10, 0.02, abs(ar - 24.0) - 0.10); float sp2 = smoothstep(0.12, 0.05, abs(fract(atan(ac.y, ac.x) * 12.0 / 6.2832) - 0.5) * ar * 0.5236) * step(10.0, ar) * step(ar, 24.0) * step(0.4, vnoise(wp.xz * 0.8)); pc2 = mix(pc2, vec3(0.75, 0.50, 0.18), clamp(ring + sp2, 0.0, 1.0) * 0.8); EMISSION = vec3(0.12, 0.42, 0.60) * clamp(ring, 0.0, 1.0) * 0.5; }
		col = mix(col, pc2, k); nr = mix(nr, t, k);
	}
	// rock on slopes, projected from the side
	float slope = 1.0 - n.y; float rk = smoothstep(0.20, 0.36, slope + (mid - 0.5) * 0.12); vec3 side = vec3(0.0);
	if (rk > 0.01) {
		vec3 w = pow(abs(n), vec3(4.0)); w /= w.x + w.y + w.z; vec3 q = wp * 0.085; vec3 ddx = dFdx(q), ddy = dFdy(q); vec3 tx, ty, tz;
		vec4 rx = lay(q.zy, 5.0, ddx.zy, ddy.zy, tx), ry = lay(q.xz, 5.0, ddx.xz, ddy.xz, ty), rz = lay(q.xy, 5.0, ddx.xy, ddy.xy, tz); vec4 rr = rx * w.x + ry * w.y + rz * w.z;
		float cold = smoothstep(-40.0, -150.0, wp.z); float strata = 0.86 + 0.20 * vnoise(vec2(wp.y * 0.9 + vnoise(wp.xz * 0.06) * 5.0, 3.0));
		vec3 rc = mix(vec3(0.80, 0.70, 0.55), vec3(0.42, 0.45, 0.53), cold) * strata; col = mix(col, rc * rr.rgb * 2.1, rk); side = vec3(ty.x * w.y + tz.x * w.z, tx.y * w.x + tz.y * w.z, tx.x * w.x + ty.y * w.y) * 1.5 * rk; nr = mix(nr, vec3(0.0, 0.0, 0.88), rk);
	}
	if (sp.b > 0.01) { a = lay(wp.xz * 0.11, 9.0, dx * 0.11, dy * 0.11, t); float k = smoothstep(0.30, 0.62, sp.b + (a.a - 0.5) * 0.3 - smoothstep(0.30, 0.55, slope + (mid - 0.5) * 0.18) * 1.1); col = mix(col, mix(vec3(0.70, 0.78, 0.92), vec3(0.88, 0.91, 0.96), macro) * a.rgb * 2.0, k); nr = mix(nr, t, k); side *= 1.0 - k; }
	// wet sand line at the sea
	float wet = smoothstep(1.6, 0.2, wp.y); col *= mix(1.0, 0.45, wet);
	vec3 N = normalize(n + vec3(nr.x, 0.0, nr.y) * 0.85 + side);
	NORMAL = normalize((VIEW_MATRIX * vec4(N, 0.0)).xyz); ALBEDO = clamp(col, vec3(0.0), vec3(0.93)); ROUGHNESS = clamp(mix(nr.z, 0.35, wet), 0.2, 1.0); SPECULAR = 0.3;
}
void light() { float s = toon_ramp(dot(NORMAL, LIGHT), ATTENUATION, 0.08, 0.05, LIGHT_IS_DIRECTIONAL); DIFFUSE_LIGHT += LIGHT_COLOR / PI * s * 0.72; }
