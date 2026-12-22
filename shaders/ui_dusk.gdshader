shader_type canvas_item;
// Title backdrop: late sun over the sea. The city silhouette is drawn on top by title.gd.
uniform float aspect = 1.7778;
uniform float horizon = 0.66;
uniform vec2 sun = vec2(0.63, 0.55);

float h21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h21(i), h21(i + vec2(1, 0)), f.x), mix(h21(i + vec2(0, 1)), h21(i + vec2(1, 1)), f.x), f.y);
}
float fbm(vec2 p) { float a = 0.5; float s = 0.0; for (int i = 0; i < 5; i++) { s += a * vn(p); p = p * 2.03 + 17.1; a *= 0.5; } return s; }

vec3 sky(vec2 uv) {
	float t = clamp(uv.y / horizon, 0.0, 1.0);
	vec3 c = mix(vec3(0.105, 0.110, 0.360), vec3(0.330, 0.210, 0.560), smoothstep(0.0, 0.50, t));
	c = mix(c, vec3(0.940, 0.440, 0.470), smoothstep(0.36, 0.82, t));
	c = mix(c, vec3(1.000, 0.780, 0.450), smoothstep(0.76, 1.02, t));
	return c;
}
// Towering cumulus with a flat base: round lobes (inverted cell noise) on a big silhouette, painted in three hard tones.
float lobes(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); float m = 1.0;
	for (int y = -1; y <= 1; y++) { for (int x = -1; x <= 1; x++) {
		vec2 g = vec2(float(x), float(y)); vec2 o = vec2(h21(i + g), h21(i + g + 31.7));
		m = min(m, length(g + 0.15 + o * 0.7 - f)); } }
	return 1.0 - m;
}
float tower(vec2 uv, float base, float height, float freq, float seed) {
	float x = uv.x * aspect;
	float h = height * (0.30 + 0.70 * smoothstep(0.20, 0.85, vn(vec2(x * freq + seed, seed * 3.1))));
	float up = (base - uv.y) / h; // 0 at the base, 1 at the top
	vec2 q = vec2(x, uv.y) + seed;
	return (1.0 - up) * 0.62 - 0.34 + (lobes(q * 5.0) - 0.5) * 0.62 + (lobes(q * 11.0) - 0.5) * 0.26 + (lobes(q * 24.0) - 0.5) * 0.10;
}
vec4 clouds(vec2 uv, float base, float height, float freq, float seed, vec3 lit, vec3 mid, vec3 dark) {
	float d = tower(uv, base, height, freq, seed);
	vec2 l = normalize((sun - uv) * vec2(aspect, 1.0)) * 0.030;
	float e = tower(uv + vec2(l.x / aspect, l.y - 0.012), base, height, freq, seed);
	float shade = (d - e) * 2.6 + 0.46;
	vec3 c = mix(dark, mid, smoothstep(0.34, 0.38, shade)); c = mix(c, lit, smoothstep(0.62, 0.66, shade));
	float fade = smoothstep(base, base - 0.05, uv.y);
	return vec4(c, smoothstep(0.0, 0.008, d) * fade);
}

void fragment() {
	vec2 uv = UV;
	vec2 d = (uv - sun) * vec2(aspect, 1.0);
	float r = length(d);
	vec3 col;
	if (uv.y < horizon) {
		col = sky(uv);
		vec2 dr = vec2(TIME * 0.0012, 0.0);
		vec4 far = clouds(uv + dr * 0.5, horizon + 0.01, 0.34, 1.3, 3.7, vec3(1.0, 0.80, 0.60), vec3(0.98, 0.56, 0.52), vec3(0.70, 0.36, 0.56));
		col = mix(col, far.rgb, far.a * 0.9);
		vec4 near = clouds(uv + dr, horizon + 0.02, 0.62, 0.85, 11.3, vec3(1.0, 0.90, 0.74), vec3(1.0, 0.60, 0.58), vec3(0.46, 0.27, 0.58));
		col = mix(col, near.rgb, near.a);
		// thin brushed streaks high up
		vec2 cp = vec2(uv.x * 2.4 * aspect + TIME * 0.004 + uv.y * 2.0, uv.y * 26.0);
		col = mix(col, vec3(0.98, 0.62, 0.70), smoothstep(0.60, 0.66, fbm(cp)) * smoothstep(0.34, 0.16, uv.y) * 0.38);
		float st = step(0.9975, h21(floor(uv * vec2(aspect, 1.0) * 420.0))) * smoothstep(0.30, 0.0, uv.y);
		col += st * 0.65 * (0.6 + 0.4 * sin(TIME * 2.0 + uv.x * 900.0));
	} else {
		float k = (uv.y - horizon) / (1.0 - horizon);
		vec2 m = vec2(uv.x, horizon - (uv.y - horizon) * 0.9);
		col = mix(sky(m) * vec3(0.62, 0.66, 0.90), vec3(0.045, 0.110, 0.300), smoothstep(0.0, 0.75, k));
		float persp = 1.0 / (k + 0.045);
		vec2 wp = vec2((uv.x - 0.5) * aspect * persp * 2.6, persp * 3.0 + TIME * 0.22);
		float w = vn(wp * vec2(2.2, 7.0)) * 0.6 + vn(wp * vec2(5.0, 16.0) + TIME * 0.35) * 0.4;
		float path = exp(-pow((uv.x - sun.x) * aspect / (0.035 + k * 0.26), 2.0));
		col += vec3(1.0, 0.62, 0.34) * smoothstep(0.52, 0.80, w) * (path * 1.25 + 0.06) * (1.0 - k * 0.65);
		col += vec3(0.10, 0.12, 0.17) * smoothstep(0.60, 0.9, w) * (1.0 - k);
	}
	if (uv.y < horizon) {
		col = mix(col, vec3(1.0, 0.93, 0.74), smoothstep(0.0665, 0.0635, r));
	}
	col += vec3(1.0, 0.56, 0.28) * exp(-r * 5.0) * 0.55 + vec3(1.0, 0.45, 0.25) * exp(-r * 1.9) * 0.16;
	vec2 v = uv - 0.5;
	col *= 1.0 - dot(v, v) * 0.35;
	col += (h21(uv * 913.0 + fract(TIME)) - 0.5) * 0.012;
	COLOR = vec4(col, 1.0);
}
