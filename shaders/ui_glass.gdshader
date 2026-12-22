shader_type canvas_item;
// Light in the channel of the class gauge: moving glass, bright at the front edge.
uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform vec4 col : source_color = vec4(1.0);
uniform float f = 0.5;
uniform float hot = 0.0;
void fragment() {
	float m = texture(TEXTURE, UV).a;
	float x0 = 0.178, x1 = 0.955;
	float e = mix(x0, x1, f);
	float w = fwidth(UV.x) * 1.5;
	float n = texture(noise_tex, UV * vec2(1.6, 0.5) + vec2(-TIME * 0.05, TIME * 0.02)).r;
	float n2 = texture(noise_tex, UV * vec2(3.1, 0.9) + vec2(-TIME * 0.11, -TIME * 0.03)).r;
	float v = (UV.y - 0.5) / 0.14;
	float round_ = sqrt(max(0.0, 1.0 - v * v));
	float body = 0.30 + 0.75 * round_ * (0.45 + n * n2 * 1.9);
	float front = smoothstep(0.05, 0.0, e - UV.x) * step(UV.x, e);
	vec3 c = col.rgb * body + vec3(1.0, 0.97, 0.9) * (front * 0.55 * round_ + smoothstep(0.75, 0.2, abs(v + 0.55)) * 0.16);
	c += col.rgb * hot * (0.45 + 0.35 * sin(TIME * 4.0)) * round_;
	COLOR = vec4(c, m * smoothstep(e + w, e, UV.x) * step(0.004, f));
}
