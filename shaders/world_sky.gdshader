shader_type sky;
// Photographed skies (CC0), two at a time, turned so that their sun stands where our light comes from. Stars, moon and aurora are added on top.
uniform sampler2D sky_a : filter_linear_mipmap, repeat_enable; uniform sampler2D sky_b : filter_linear_mipmap, repeat_enable;
uniform float blend = 0.0; uniform vec2 turn = vec2(0.0); uniform vec3 gain_a = vec3(1.0); uniform vec3 gain_b = vec3(1.0);
uniform vec3 haze : source_color = vec3(0.7, 0.8, 0.9); uniform float haze_amount = 0.5; uniform vec3 ground : source_color = vec3(0.25, 0.24, 0.22);
uniform vec3 sun_dir = vec3(0.4, 0.6, 0.6); uniform vec3 sun_col : source_color = vec3(1.0, 0.95, 0.85); uniform float sun_power = 0.0; uniform float stars = 0.0; uniform vec3 moon_dir = vec3(-0.4, 0.4, -0.6); uniform float moon = 0.0; uniform float eclipse = 0.0; uniform float aurora = 0.0; uniform float flash = 0.0; uniform float drift = 0.0;
float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
vec3 pano(sampler2D t, vec3 d, float turned, float lod) { float u = atan(d.x, -d.z) / 6.2831853 + turned; float v = acos(clamp(d.y, -1.0, 1.0)) / 3.14159265 / 0.54; vec3 c = textureLod(t, vec2(u, clamp(v, 0.004, 0.955)), lod).rgb; return c * c * 12.0; }
void sky() {
	vec3 d = EYEDIR; float lod = AT_CUBEMAP_PASS ? 3.5 : 0.0; vec3 q = vec3(d.x, max(d.y, 0.0), d.z); q = normalize(q);
	vec3 c = pano(sky_a, q, turn.x + drift, lod) * gain_a; if (blend > 0.001) { c = mix(c, pano(sky_b, q, turn.y + drift, lod) * gain_b, blend); }
	c = mix(c, haze, smoothstep(0.16, -0.01, d.y) * haze_amount);
	if (stars > 0.01 && d.y > 0.0 && !AT_CUBEMAP_PASS) { vec2 p = vec2(atan(d.x, d.z) * cos(asin(d.y)), asin(d.y)) * 130.0; vec2 g = floor(p), f = fract(p) - 0.5; float r = h1(g); vec2 o = vec2(h1(g + 3.1), h1(g + 7.7)) * 0.6 - 0.3; float s = smoothstep(0.10, 0.0, length(f - o)) * step(0.93, r) * (0.3 + 1.7 * pow(h1(g + 5.0), 6.0)); c += mix(vec3(0.75, 0.85, 1.0), vec3(1.0, 0.86, 0.7), h1(g + 11.0)) * s * stars * smoothstep(0.02, 0.25, d.y) * (0.8 + 0.2 * sin(TIME * 3.0 + r * 90.0)); }
	float sd = max(dot(d, sun_dir), 0.0); float disc = smoothstep(0.99988, 0.99994, sd); if (!AT_CUBEMAP_PASS) { c += sun_col * sun_power * (disc * 60.0 + pow(sd, 900.0) * 1.6 + pow(sd, 60.0) * 0.14); }
	if (moon > 0.01) { vec3 mr = normalize(cross(moon_dir, vec3(0, 1, 0))), mu = cross(mr, moon_dir); vec2 mp = vec2(dot(d, mr), dot(d, mu)) / 0.030; float ml = length(mp), f = step(0.0, dot(d, moon_dir)); float seas = n2(mp * 1.7 + 3.0) * 0.6 + n2(mp * 4.0) * 0.4; vec3 mc = vec3(1.0, 0.97, 0.90) * mix(1.0, 0.55, smoothstep(0.42, 0.62, seas)) * (0.75 + 0.25 * sqrt(max(1.0 - ml * ml, 0.0))); c = mix(c, mc * 1.6, smoothstep(1.0, 0.95, ml) * f * moon); c += vec3(0.30, 0.38, 0.60) * exp(-ml * 0.45) * 0.35 * moon * f; }
	if (eclipse > 0.01) { vec3 mr = normalize(cross(sun_dir, vec3(0, 1, 0))), mu = cross(mr, sun_dir); vec2 mp = vec2(dot(d, mr), dot(d, mu)) / 0.085; float ml = length(mp), a = atan(mp.y, mp.x), f = step(0.0, dot(d, sun_dir)); float ray = n2(vec2(a * 3.5, ml * 0.35 - TIME * 0.02)) * 0.6 + n2(vec2(a * 11.0, ml * 0.5)) * 0.4; float cor = exp(-max(ml - 1.0, 0.0) * mix(3.4, 0.9, ray)); vec3 cc = mix(vec3(0.42, 0.24, 0.95), vec3(0.95, 0.88, 1.0), exp(-max(ml - 1.0, 0.0) * 5.0)); c += cc * cor * 1.7 * f * eclipse * smoothstep(0.97, 1.02, ml); c = mix(c, vec3(0.004, 0.003, 0.008), smoothstep(1.02, 0.98, ml) * f * eclipse); }
	if (aurora > 0.01 && d.y > 0.0) { float az = atan(d.x, -d.z); float b = 0.24 + 0.10 * sin(az * 3.0 + TIME * 0.03) + n2(vec2(az * 5.0 + TIME * 0.03, 1.0)) * 0.14; float v = (d.y - b) / 0.32; float cur = smoothstep(0.0, 0.07, v) * pow(clamp(1.0 - v, 0.0, 1.0), 2.0) * (0.35 + 0.65 * n2(vec2(az * 40.0 + TIME * 0.2, 2.0))); c += mix(vec3(0.06, 0.40, 0.24), vec3(0.20, 0.10, 0.42), clamp(v * 1.4, 0.0, 1.0)) * cur * aurora * 0.5 * smoothstep(-0.3, 0.5, -d.z); }
	c += vec3(0.75, 0.80, 1.0) * flash * (0.5 + 0.5 * n2(d.xz / max(d.y, 0.15) * 1.5));
	if (d.y < 0.0) { c = mix(c, AT_CUBEMAP_PASS ? ground : haze, smoothstep(0.0, -0.12, d.y)); }
	COLOR = c;
}
