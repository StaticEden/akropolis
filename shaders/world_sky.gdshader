shader_type sky;
// Painted sky: flat gradient, two panoramas of cumulus lit from the real sun, brushed cirrus, stars, a huge moon, and the eclipse.
uniform vec3 zenith : source_color = vec3(0.08, 0.36, 0.86); uniform vec3 middle : source_color = vec3(0.26, 0.66, 0.97); uniform vec3 horizon : source_color = vec3(0.74, 0.94, 1.0); uniform vec3 sun_col : source_color = vec3(1.0, 0.95, 0.80);
uniform vec3 c_lit : source_color = vec3(1.0, 1.0, 0.98); uniform vec3 c_mid : source_color = vec3(0.80, 0.89, 0.98); uniform vec3 c_deep : source_color = vec3(0.52, 0.66, 0.92);
uniform vec3 range_col : source_color = vec3(0.45, 0.66, 0.92);
uniform vec3 sun_dir = vec3(-0.7, 0.4, 0.6); uniform vec3 moon_dir = vec3(0.3, 0.5, -0.6); uniform float night = 0.0; uniform float overcast = 0.0; uniform float ranges = 1.0; uniform float eclipse = 0.0; uniform float cloud_alpha = 1.0; uniform float drift = 1.0; uniform float aurora = 0.0;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable; uniform sampler2D near_tex : filter_linear, repeat_enable; uniform sampler2D far_tex : filter_linear, repeat_enable;
float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n1(float x) { float i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(h1(vec2(i, 1.7)), h1(vec2(i + 1.0, 1.7)), f); }
vec4 cumulus(vec4 t, vec3 l, float el, float haze_el) {
	vec2 n = t.rg * 2.0 - 1.0; float nz = sqrt(clamp(1.0 - dot(n, n), 0.0, 1.0)); float L = dot(vec3(n, nz), normalize(vec3(l.xy, l.z * 0.45 + 0.42))) * 0.95 + (t.b - 0.6) * 0.26;
	vec3 c = mix(c_deep, c_mid, smoothstep(0.24, 0.29, L)); c = mix(c, c_lit, smoothstep(0.60, 0.65, L));
	float back = smoothstep(0.1, 0.9, -l.z); c = mix(c, mix(c_mid, c_deep, 0.35), back * 0.45); c = mix(c, c_lit * 1.05, back * smoothstep(0.80, 0.55, t.a) * 0.9);   // silver lining
	c = mix(horizon, c, smoothstep(-1.0, haze_el, el) * 0.86 + 0.14); return vec4(c, smoothstep(0.42, 0.56, t.a) * smoothstep(-1.5, 1.0, el));
}
void sky() {
	vec3 d = EYEDIR; float y = d.y;
	vec3 c = mix(horizon, middle, smoothstep(0.0, 0.20, y)); c = mix(c, zenith, smoothstep(0.12, 0.72, y));
	if (AT_CUBEMAP_PASS) { COLOR = y < 0.0 ? horizon * 0.7 : c; }
	else {
		float sd = max(dot(d, sun_dir), 0.0), md = max(dot(d, moon_dir), 0.0); float el = degrees(asin(clamp(y, -1.0, 1.0))), az = atan(d.x, -d.z) / TAU; float day = 1.0 - night;
		vec3 r = normalize(vec3(-d.z, 0.0, d.x)), u = cross(r, d);
		if (night > 0.01 && y > -0.02) {
			float mw = texture(noise_tex, vec2(az * 3.0, y * 0.9) * 0.8).r; vec3 ax = normalize(vec3(0.55, 0.45, 0.70)); float band = exp(-pow(dot(d, ax) * 3.4 + (mw - 0.5) * 0.9, 2.0)); c += (vec3(0.16, 0.18, 0.42) * smoothstep(0.35, 0.7, band * (0.5 + mw)) + vec3(0.22, 0.12, 0.32) * smoothstep(0.75, 0.95, band * (0.5 + mw))) * night * 0.7;
			for (int i = 0; i < 2; i++) { float k = 90.0 + 110.0 * float(i); vec2 q = vec2(az * 6.2832 * cos(asin(clamp(y, -1.0, 1.0))), asin(clamp(y, -1.0, 1.0))) * k; vec2 g = floor(q), f = fract(q) - 0.5; float rn = h1(g + float(i) * 17.0); vec2 o = vec2(h1(g + 3.1), h1(g + 7.7)) * 0.5 - 0.25; float on = step(0.90 - 0.06 * band, rn); vec2 p = f - o; float s = smoothstep(0.16, 0.05, length(p)) + smoothstep(0.03, 0.0, abs(p.x)) * smoothstep(0.42, 0.0, abs(p.y)) * step(0.985, rn) + smoothstep(0.03, 0.0, abs(p.y)) * smoothstep(0.42, 0.0, abs(p.x)) * step(0.985, rn); c += mix(vec3(0.75, 0.85, 1.0), vec3(1.0, 0.85, 0.7), h1(g + 11.0)) * s * on * night * (0.55 + 0.45 * sin(TIME * 2.0 + rn * 90.0)) * smoothstep(0.0, 0.2, y); }
			vec3 mr = normalize(cross(moon_dir, vec3(0.0, 1.0, 0.0))), mu = cross(mr, moon_dir); vec2 mp = vec2(dot(d, mr), dot(d, mu)) / 0.105; float ml = length(mp); float disc = smoothstep(1.0, 0.985, ml) * step(0.0, dot(d, moon_dir));
			float cr = texture(noise_tex, mp * 0.10 + 0.31).r; vec3 mc = mix(vec3(1.0, 0.97, 0.86), vec3(0.84, 0.84, 0.90), smoothstep(0.50, 0.54, cr)); mc = mix(mc, vec3(0.72, 0.75, 0.88), smoothstep(0.62, 0.65, cr)); mc = mix(mc, mc * vec3(0.80, 0.82, 0.95), smoothstep(0.88, 0.92, length(mp + vec2(0.22, 0.18))));
			c += vec3(0.45, 0.55, 0.95) * night * (exp(-max(ml - 1.0, 0.0) * 1.1) * 0.42 + smoothstep(1.85, 1.80, ml) * 0.05 + smoothstep(1.42, 1.38, ml) * 0.07); c = mix(c, mc * 1.12, disc * night);
			if (aurora > 0.01) { float a1 = n1(az * 26.0 + TIME * 0.05) * 0.5 + n1(az * 61.0 - TIME * 0.09) * 0.25; float base = 0.20 + 0.12 * sin(az * 25.0 + TIME * 0.04) + a1 * 0.12; float v = (y - base) / 0.34; float cur = smoothstep(0.0, 0.05, v) * pow(clamp(1.0 - v, 0.0, 1.0), 1.6) * (0.45 + 0.55 * n1(az * 210.0 + TIME * 0.2)); c += mix(vec3(0.15, 1.0, 0.62), vec3(0.55, 0.25, 1.0), clamp(v * 1.3, 0.0, 1.0)) * cur * aurora * night * 0.75 * smoothstep(-0.2, 0.5, -d.z); }
		}
		// sun: soft halo rings and a big clean disc
		if (eclipse < 0.5) { c += sun_col * day * (pow(sd, 5.0) * 0.14 + smoothstep(0.970, 0.974, sd) * 0.05 + smoothstep(0.988, 0.991, sd) * 0.09 + pow(sd, 220.0) * 0.35); c = mix(c, mix(sun_col, vec3(1.0), 0.65) * 1.5, smoothstep(0.99860, 0.99885, sd) * day); }
		// brushed cirrus high up
		if (y > 0.08) { vec2 p = d.xz / (y + 0.25); p = vec2(p.x * 0.9 + p.y * 0.35, p.y - p.x * 0.35); float ci = texture(noise_tex, p * vec2(0.10, 0.50) + TIME * 0.0006 * drift).r * 0.6 + texture(noise_tex, p * vec2(0.23, 1.5) + 0.3).r * 0.4; c = mix(c, mix(c, c_lit, 0.55), smoothstep(0.56, 0.68, ci) * smoothstep(0.08, 0.35, y) * 0.65 * cloud_alpha * (1.0 - night * 0.6)); }
		vec3 l = vec3(dot(sun_dir, r), dot(sun_dir, u), -dot(sun_dir, d)); if (night > 0.5) { l = vec3(dot(moon_dir, r), dot(moon_dir, u), -dot(moon_dir, d)); }
		if (el > -2.0 && el < 58.0) {
			if (el < 24.0) { vec4 f = cumulus(textureLod(far_tex, vec2(az + TIME * 0.00004 * drift, 1.0 - (el + 1.0) / 28.0), 0.0), l, el, 9.0); c = mix(c, mix(f.rgb, middle, 0.22), f.a * cloud_alpha); }
			vec4 q = cumulus(textureLod(near_tex, vec2(az + TIME * 0.00010 * drift, 1.0 - (el + 2.0) / 60.0), 0.0), l, el, 14.0); c = mix(c, q.rgb, q.a * cloud_alpha);
		}
		c = mix(c, mix(horizon, middle, 0.25), overcast);
		// far ranges: flat blue paper cut-outs, mountains west and north, low islands out at sea
		if (ranges > 0.01 && y < 0.25) { float land = clamp(smoothstep(-0.15, -0.8, d.x) + smoothstep(0.55, 0.95, -d.z) + smoothstep(0.6, 0.95, d.z) * 0.6, 0.0, 1.0); float a = az * TAU; for (int i = 0; i < 2; i++) { float k = float(i); float hg = (n1(a * (5.0 + k * 3.0) + k * 9.0) * 0.62 + abs(n1(a * 17.0 + k * 5.0) - 0.5) * 0.42 + n1(a * 53.0) * 0.07) * (0.17 - 0.06 * k) * land + max(0.0, n1(a * 7.0 + 3.0) - 0.62) * 0.10 * (1.0 - land) * k; c = mix(c, mix(range_col, horizon, 0.45 - 0.30 * k + smoothstep(hg, 0.0, y) * 0.35), smoothstep(hg + 0.0015, hg - 0.0015, y) * step(0.004, hg) * ranges * (1.0 - overcast * 0.8)); } }
		if (eclipse > 0.01) {
			vec2 p = vec2(dot(sun_dir, r), dot(sun_dir, u)) / 0.155; float ml = length(p) + step(0.0, -dot(d, sun_dir)) * 99.0; float an = atan(p.y, p.x); float ray = n1(an * 5.0 + 40.0 + TIME * 0.05) * 0.6 + n1(an * 13.0 + 90.0 - TIME * 0.09) * 0.4;
			vec3 co = vec3(1.0, 0.80, 0.45) * (exp(-(ml - 1.0) * mix(6.5, 1.5, ray * ray)) * 0.95) + vec3(1.0, 0.25, 0.42) * exp(-(ml - 1.0) * 0.75) * 0.42; c += co * step(1.0, ml) * eclipse; c = mix(c, vec3(1.0, 0.95, 0.85) * 1.6, smoothstep(1.045, 1.02, ml) * eclipse); c = mix(c, vec3(0.020, 0.008, 0.045), smoothstep(1.0, 0.985, ml) * eclipse);
			c = mix(c, vec3(1.0, 0.97, 0.9) * 1.7, smoothstep(0.13, 0.05, length(p - vec2(0.72, 0.70))) * eclipse);   // the diamond on the ring
		}
		if (y < 0.0) { c = mix(c, horizon * mix(1.0, 0.92, ranges), smoothstep(0.0, -0.05, y)); }
		COLOR = c;
	}
}
