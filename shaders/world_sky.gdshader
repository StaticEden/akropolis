shader_type sky;
uniform vec3 zenith : source_color = vec3(0.16, 0.30, 0.55); uniform vec3 horizon : source_color = vec3(0.95, 0.70, 0.45); uniform vec3 haze : source_color = vec3(0.70, 0.62, 0.66); uniform vec3 sun_col : source_color = vec3(1.0, 0.72, 0.40);
uniform vec3 sun_dir = vec3(-0.7, 0.4, 0.6); uniform float cloud = 0.5; uniform float night = 0.0; uniform float overcast = 0.0;
uniform sampler2D noise_tex : filter_linear_mipmap, repeat_enable;
float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n1(float x) { float i = floor(x), f = fract(x); f = f * f * (3.0 - 2.0 * f); return mix(h1(vec2(i, 1.7)), h1(vec2(i + 1.0, 1.7)), f); }
float fb(vec2 p) { return texture(noise_tex, p).r * 0.55 + texture(noise_tex, p * 2.3 + 0.37).r * 0.28 + texture(noise_tex, p * 5.1 + 0.71).r * 0.17; }
void sky() {
	vec3 d = EYEDIR; float y = max(d.y, 0.0); float sd = max(dot(d, sun_dir), 0.0);
	vec3 warm = mix(haze, horizon, pow(clamp(dot(normalize(d.xz + 1e-4), normalize(sun_dir.xz)) * 0.5 + 0.5, 0.0, 1.0), 1.6)); vec3 c = mix(warm, zenith, 1.0 - pow(1.0 - y, 3.2)); c = mix(warm, c, smoothstep(0.0, 0.22, y));
	c += sun_col * (pow(sd, 6.0) * 0.16 + pow(sd, 60.0) * 0.45 + smoothstep(0.99955, 0.99985, sd) * 14.0) * (1.0 - overcast * 0.8);
	if (d.y > 0.01) {
		vec2 p = d.xz / (d.y + 0.12) * 0.055; vec2 mv = vec2(TIME * 0.00035, TIME * 0.00012); float f = fb(p + mv), f2 = fb(p + mv + normalize(sun_dir.xz) * 0.012); float cv = smoothstep(0.62 - cloud * 0.22, 0.86 - cloud * 0.16, f); float lit = clamp((f - f2) * 5.0 + 0.55, 0.0, 1.0);
		vec3 cc = mix(mix(haze, zenith, 0.35) * 0.85, mix(vec3(1.0), sun_col, 0.45) * 1.15, lit) + sun_col * pow(sd, 10.0) * 0.6; float hi = smoothstep(0.52, 0.75, fb(p * vec2(0.35, 1.3) * 1.6 + 0.5)) * 0.25; c = mix(c, mix(sun_col, vec3(1.0), 0.6), hi * (1.0 - night)); c = mix(c, cc * (1.0 - night * 0.8), cv * smoothstep(0.01, 0.16, d.y) * 0.92);
	}
	c = mix(c, haze * 0.95, overcast * 0.7);
	if (night > 0.01 && d.y > 0.0) { vec2 q = d.xz / (1.0 + d.y) * 220.0; float s = step(0.9965, h1(floor(q))) * smoothstep(0.5, 0.1, length(fract(q) - 0.5)); c += vec3(0.8, 0.9, 1.0) * s * night * (0.5 + h1(floor(q) + 3.0)); }
	// far ranges: mountains west and north, low islands out at sea
	float az = atan(d.x, -d.z); float land = smoothstep(-0.15, -0.8, d.x) + smoothstep(0.55, 0.95, -d.z) + smoothstep(0.6, 0.95, d.z) * 0.6;
	for (int i = 0; i < 2; i++) { float k = float(i); float hgt = (0.05 + 0.045 * k) * 0.0; hgt = (n1(az * (5.0 + k * 3.0) + k * 9.0) * 0.6 + n1(az * 19.0 + k * 5.0) * 0.28 + n1(az * 53.0) * 0.10) * (0.17 - 0.06 * k) * clamp(land, 0.0, 1.0) + max(0.0, n1(az * 7.0 + 3.0) - 0.62) * 0.10 * (1.0 - clamp(land, 0.0, 1.0)) * k; float m = smoothstep(hgt + 0.002, hgt - 0.002, d.y); c = mix(c, mix(warm, zenith * 0.9, 0.42 + 0.20 * k) * (0.92 - 0.1 * k), m * step(0.004, hgt) * (1.0 - overcast * 0.85)); }
	if (d.y < 0.0) { c = mix(c, warm * 0.75, smoothstep(0.0, -0.08, d.y)); }
	COLOR = c;
}
