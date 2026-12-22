shader_type canvas_item;
// Thin gold dashes that walk around a slot: this action continues the combo.
uniform vec4 col : source_color = vec4(1.0, 0.86, 0.50, 1.0);
void fragment() {
	vec2 p = UV - 0.5;
	float half_w = 0.418;
	vec2 q = abs(p) - vec2(half_w - 0.07);
	float d = abs(length(max(q, 0.0)) + min(max(q.x, q.y), 0.0) - 0.07);
	float w = fwidth(UV.x);
	float s;
	if (abs(p.x) > abs(p.y)) { s = p.x > 0.0 ? 1.0 + (p.y + 0.5) : 3.0 + (0.5 - p.y); }
	else { s = p.y > 0.0 ? 2.0 + (0.5 - p.x) : p.x + 0.5; }
	float t = fract(s * 4.0 - TIME * 1.3);
	float dash = smoothstep(0.0, 0.10, t) * smoothstep(0.66, 0.56, t);
	float line = smoothstep(w * 1.9, w * 0.5, d);
	float haze = smoothstep(0.085, 0.0, d);
	float pulse = 0.75 + 0.25 * sin(TIME * 5.0);
	COLOR = vec4(mix(col.rgb, vec3(1.0), 0.35 * line), line * dash + haze * 0.38 * pulse);
}
