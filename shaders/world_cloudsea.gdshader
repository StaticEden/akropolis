shader_type spatial;
render_mode unshaded, shadows_disabled, fog_disabled;
// An ocean of cumulus seen from above: three sizes of domes, lit flat, melting into the horizon.
uniform vec3 c_lit : source_color = vec3(1.0); uniform vec3 c_mid : source_color = vec3(0.80, 0.89, 0.98); uniform vec3 c_deep : source_color = vec3(0.52, 0.66, 0.92); uniform vec3 horizon : source_color = vec3(0.74, 0.94, 1.0); uniform vec3 light_dir = vec3(0.4, 0.7, 0.4); uniform float amp = 13.0;
varying vec3 wp;
vec2 h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float domes(vec2 p) { vec2 i = floor(p), f = p - i; float m = 0.0; for (int y = -1; y <= 1; y++) { for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)); vec2 o = h2(i + g); vec2 d = g + 0.5 + (o - 0.5) * 0.7 - f; float r = 0.55 + 0.42 * o.x; m = max(m, sqrt(max(0.0, r * r - dot(d, d)))); } } return m; }
float big(vec2 p) { return domes(p * 0.0085 + TIME * 0.0016); }
float fine(vec2 p, float lod) { return domes(p * 0.026 + 7.0 - TIME * 0.0030) * 0.36 + domes(p * 0.071 + 3.0 + TIME * 0.0042) * 0.13 * lod; }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX.y += big(wp.xz) * amp + fine(wp.xz, 0.0) * amp; wp.y = VERTEX.y; }
void fragment() {
	float dist = length(CAMERA_POSITION_WORLD - wp); float lod = smoothstep(420.0, 180.0, dist); float e = mix(3.0, 0.8, lod); vec2 p = wp.xz; float h = big(p) + fine(p, lod); float hx = big(p + vec2(e, 0.0)) + fine(p + vec2(e, 0.0), lod), hz = big(p + vec2(0.0, e)) + fine(p + vec2(0.0, e), lod);
	vec3 n = normalize(vec3((h - hx) * amp / e, 1.0, (h - hz) * amp / e)); float L = dot(n, light_dir) * 0.72 + h * 0.36 - 0.16; vec3 dp = mix(c_deep, c_deep * vec3(0.80, 0.84, 0.98), 0.6); vec3 c = mix(dp, mix(c_mid, c_deep, 0.35), smoothstep(0.26, 0.31, L)); c = mix(c, c_mid, smoothstep(0.42, 0.47, L)); c = mix(c, c_lit, smoothstep(0.62, 0.67, L)); ALBEDO = mix(c, horizon, smoothstep(250.0, 1500.0, dist) * 0.92);
}
