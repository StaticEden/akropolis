shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, depth_draw_never, world_vertex_coords;
// Camera-facing ribbon between two world points. jag > 0 makes it lightning.
uniform vec4 color : source_color = vec4(1.0);
uniform vec3 a; uniform vec3 b;
uniform float width = 0.2; uniform float jag = 0.0; uniform float t = 0.0; uniform float seed = 0.0;
float h1(float x) { return fract(sin(x * 127.1 + seed * 31.7) * 43758.5); }
void vertex() {
	float u = UV.x; vec3 p = mix(a, b, u); vec3 d = normalize(b - a); vec3 s = normalize(cross(d, CAMERA_POSITION_WORLD - p)); vec3 s2 = cross(d, s);
	if (jag > 0.0) { float i = u * 14.0; float f = fract(i); float q = mix(h1(floor(i)), h1(floor(i) + 1.0), f) - 0.5, q2 = mix(h1(floor(i) + 40.0), h1(floor(i) + 41.0), f) - 0.5; p += (s * q + s2 * q2) * jag * 2.0 * sin(3.14159 * u); }
	float w = width * (1.0 - t) * (jag > 0.0 ? 1.0 : smoothstep(0.0, 0.06, u) * smoothstep(1.0, 0.92, u) * 0.75 + 0.25);
	VERTEX = p + s * (UV.y - 0.5) * 2.0 * w; NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment() {
	float d = abs(UV.y - 0.5) * 2.0; vec3 c = mix(vec3(1.0), color.rgb, smoothstep(0.38, 0.52, d)); c = mix(c, color.rgb * vec3(0.5, 0.42, 0.65), smoothstep(0.82, 0.9, d));
	ALBEDO = c * 1.25; ALPHA = smoothstep(1.0, 0.75, t) * (1.0 - smoothstep(0.96, 1.0, d));
}
