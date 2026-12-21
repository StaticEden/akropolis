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
	vec3 c = mix(vec3(0.075, 0.070, 0.165), vec3(0.300, 0.165, 0.310), smoothstep(0.0, 0.55, t));
	c = mix(c, vec3(0.860, 0.420, 0.270), smoothstep(0.42, 0.90, t));
	c = mix(c, vec3(1.000, 0.740, 0.420), smoothstep(0.80, 1.02, t));
	return c;
}

void fragment() {
	vec2 uv = UV;
	vec2 d = (uv - sun) * vec2(aspect, 1.0);
	float r = length(d);
	vec3 col;
	if (uv.y < horizon) {
		col = sky(uv);
		// long flat clouds, lit from below
		vec2 cp = vec2(uv.x * 3.2 * aspect + TIME * 0.006, uv.y * 15.0);
		float n = fbm(cp + fbm(cp * 0.6) * 1.4);
		float band = smoothstep(0.50, 0.78, n) * smoothstep(0.02, 0.20, uv.y) * smoothstep(horizon + 0.02, horizon - 0.16, uv.y);
		float lit = smoothstep(0.75, 0.05, r);
		col = mix(col, mix(vec3(0.24, 0.13, 0.27), vec3(1.0, 0.62, 0.40), lit), band * 0.72);
		float st = step(0.9975, h21(floor(uv * vec2(aspect, 1.0) * 420.0))) * smoothstep(0.30, 0.0, uv.y);
		col += st * 0.65 * (0.6 + 0.4 * sin(TIME * 2.0 + uv.x * 900.0));
	} else {
		float k = (uv.y - horizon) / (1.0 - horizon);
		vec2 m = vec2(uv.x, horizon - (uv.y - horizon) * 0.9);
		col = mix(sky(m) * vec3(0.55, 0.60, 0.72), vec3(0.035, 0.085, 0.130), smoothstep(0.0, 0.75, k));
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
	col *= 1.0 - dot(v, v) * 0.75;
	col += (h21(uv * 913.0 + fract(TIME)) - 0.5) * 0.012;
	COLOR = vec4(col, 1.0);
}
