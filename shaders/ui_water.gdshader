shader_type canvas_item;
// Fountain basin at night: slow caustics, rings from a falling coin, a glow that rises with the prize.
uniform float drop = -1.0;
uniform vec4 tint : source_color = vec4(0.8, 0.85, 1.0, 1.0);
float h(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 45758.5); }
float n(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(h(i), h(i + vec2(1, 0)), f.x), mix(h(i + vec2(0, 1)), h(i + vec2(1, 1)), f.x), f.y); }
float f2(vec2 p) { return n(p) * 0.6 + n(p * 2.1 + 3.7) * 0.4; }
void fragment() {
	vec2 p = (UV - 0.5) * vec2(1.0, 1.05);
	float r = length(p);
	float t = TIME * 0.18;
	float w = 0.0;
	if (drop >= 0.0) { float x = r * 34.0 - drop * 11.0; w = sin(x) * smoothstep(0.0, 1.0, drop) * exp(-drop * 0.7) * smoothstep(drop * 0.42 + 0.05, drop * 0.42 - 0.10, r); }
	w += sin(r * 46.0 - TIME * 1.6) * 0.06 * smoothstep(0.5, 0.0, r);
	vec2 q = p * 5.0 + w * 0.5 * normalize(p + 1e-4);
	float a = f2(q + vec2(t, -t * 0.7)), b = f2(q * 1.3 - vec2(t * 0.8, t) + 9.0);
	float c = pow(clamp(1.0 - abs(a - b) * 2.2, 0.0, 1.0), 7.0);
	vec3 deep = mix(vec3(0.012, 0.030, 0.045), vec3(0.030, 0.085, 0.105), smoothstep(0.62, 0.0, r));
	vec3 col = deep + vec3(0.16, 0.34, 0.38) * c * 0.55 * smoothstep(0.7, 0.1, r) + vec3(0.5, 0.6, 0.6) * max(w, 0.0) * 0.35;
	float star = pow(n(p * 60.0 + floor(TIME * 0.4)), 26.0);
	col += vec3(0.8, 0.86, 1.0) * star * 0.8;
	float rise = drop < 0.0 ? 0.0 : smoothstep(0.5, 1.8, drop);
	col += tint.rgb * rise * 0.42 * exp(-r * r * 13.0);
	float rim = smoothstep(0.455, 0.475, r) * smoothstep(0.505, 0.485, r);
	col = mix(col, vec3(0.33, 0.27, 0.18) * (0.55 + 0.6 * f2(p * 40.0)) * (0.8 - p.y), rim);
	col *= 1.0 - 0.75 * smoothstep(0.49, 0.56, r);
	COLOR = vec4(col, 1.0);
}
