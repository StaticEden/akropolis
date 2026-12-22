shader_type canvas_item;
// Round window on the baked map: north stays up, the view cone turns with the camera.
uniform sampler2D map : filter_linear_mipmap, repeat_disable;
uniform vec2 centre = vec2(0.5);
uniform vec2 span = vec2(0.1);
uniform float yaw = 0.0;
uniform float night = 0.0;
void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	float r = length(p);
	vec3 c = texture(map, centre + p * span).rgb;
	vec2 look = vec2(-sin(yaw), -cos(yaw));
	float a = acos(clamp(dot(normalize(p + 1e-5), look), -1.0, 1.0));
	float cone = smoothstep(0.60, 0.52, a) * smoothstep(0.92, 0.05, r);
	c = mix(c, vec3(1.0, 0.98, 0.90), cone * 0.42);
	c = mix(c, c * vec3(0.50, 0.58, 0.80), night * 0.65);
	c *= 1.0 - 0.62 * smoothstep(0.62, 1.02, r);
	float w = fwidth(r);
	COLOR = vec4(c, 0.97 * (1.0 - smoothstep(1.0 - w * 1.5, 1.0, r)));
}
