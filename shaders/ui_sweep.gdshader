shader_type canvas_item;
// Cooldown clock over an action slot: the part still to wait is dark, a fine bright hand marks the edge.
instance uniform float f = 0.0;
void fragment() {
	vec2 p = UV - 0.5;
	float a = fract(atan(p.x, -p.y) / 6.2831853 + 1.0);
	float e = 1.0 - f;
	float r = length(p);
	float w = fwidth(UV.x) * 1.2;
	float dark = smoothstep(0.0, w / max(r * 6.28, 0.02), a - e);
	float hand = smoothstep(w * 1.4, 0.0, abs(sin((a - e) * 6.2831853)) * r) * step(cos((a - e) * 6.2831853), 1.0) * step(0.0, cos((a - e) * 6.2831853));
	vec2 q = abs(p) - vec2(0.5 - 0.09);
	float box = length(max(q, 0.0)) - 0.09;
	float m = 1.0 - smoothstep(-w, 0.0, box);
	COLOR = vec4(mix(vec3(0.015, 0.02, 0.03), vec3(1.0, 0.95, 0.82), hand * 0.8), max(dark * 0.70, hand * 0.75) * m * step(0.001, f));
}
