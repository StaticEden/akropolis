shader_type spatial;
render_mode ambient_light_disabled, specular_disabled, unshaded, shadows_disabled;
// Solid cumulus, painted in the same three tones as the sky.
uniform vec3 c_lit : source_color = vec3(1.0); uniform vec3 c_mid : source_color = vec3(0.80, 0.89, 0.98); uniform vec3 c_deep : source_color = vec3(0.52, 0.66, 0.92); uniform vec3 light_dir = vec3(0.4, 0.7, 0.4); uniform float violet = 0.0;
varying vec3 wn; varying float h; varying vec3 wp;
vec2 h2(vec2 p) { vec3 q = fract(vec3(p.xyx) * vec3(0.1031, 0.1030, 0.0973)); q += dot(q, q.yzx + 33.33); return fract((q.xx + q.yz) * q.zy); }
float domes(vec2 p) { vec2 i = floor(p), f = p - i; float m = 0.0; for (int y = -1; y <= 1; y++) { for (int x = -1; x <= 1; x++) { vec2 g = vec2(float(x), float(y)); vec2 o = h2(i + g); vec2 d = g + 0.5 + (o - 0.5) * 0.7 - f; float r = 0.55 + 0.42 * o.x; float s = r * r - dot(d, d); if (s > 0.0) { m = max(m, sqrt(s) + dot(-d, vec2(0.35, -0.55)) * 0.8); } } } return m; }
void vertex() { wn = normalize(MODEL_NORMAL_MATRIX * NORMAL); h = COLOR.r; vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; VERTEX += NORMAL * sin(TIME * 0.5 + w.x * 0.10 + w.y * 0.13) * 0.18; wp = w; }
void fragment() { vec3 a = abs(normalize(wn)); vec2 q = a.y > max(a.x, a.z) ? wp.xz * vec2(1.0, -1.0) : (a.x > a.z ? wp.zy : wp.xy); float puffs = domes(q * 0.17) * 0.7 + domes(q * 0.41 + 5.0) * 0.4; float L = dot(normalize(wn), light_dir) * 0.52 + h * 0.52 + (puffs - 0.92) * 0.85 - 0.04 * violet; vec3 c = mix(c_deep, c_mid, smoothstep(0.22, 0.27, L)); c = mix(c, c_lit, smoothstep(0.55, 0.60, L)); ALBEDO = mix(c, c * mix(vec3(0.42, 0.34, 0.80), vec3(0.86, 0.66, 0.98), smoothstep(0.4, 0.6, L)), violet); }
