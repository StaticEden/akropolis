shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, shadows_disabled, depth_draw_never, world_vertex_coords;
// Camera-facing ribbon of light between two points. jag > 0 makes it lightning.
uniform vec4 color : source_color = vec4(1.0);
uniform vec3 a; uniform vec3 b;
uniform float width = 0.2; uniform float jag = 0.0; uniform float t = 0.0; uniform float seed = 0.0;
float h1(float x) { return fract(sin(x * 127.1 + seed * 31.7) * 43758.5); }
float n1(float x) { float i = floor(x), f = fract(x); return mix(h1(i), h1(i + 1.0), f * f * (3.0 - 2.0 * f)); }
void vertex() {
	float u = UV.x; vec3 p = mix(a, b, u); vec3 d = normalize(b - a); vec3 s = normalize(cross(d, CAMERA_POSITION_WORLD - p)); vec3 s2 = cross(d, s);
	if (jag > 0.0) { float i = u * 16.0 + floor(t * 5.0) * 7.0; float f = fract(i); float q = mix(h1(floor(i)), h1(floor(i) + 1.0), f) - 0.5, q2 = mix(h1(floor(i) + 40.0), h1(floor(i) + 41.0), f) - 0.5; p += (s * q + s2 * q2) * jag * 2.0 * sin(3.14159 * u); }
	VERTEX = p + s * (UV.y - 0.5) * 2.0 * width * 2.2; NORMAL = vec3(0.0, 1.0, 0.0);
}
void fragment() {
	float d = abs(UV.y - 0.5) * 2.0; float ends = smoothstep(0.0, 0.08, UV.x) * smoothstep(1.0, 0.9, UV.x);
	float core = exp(-d * d * 90.0) * 3.2; float halo = exp(-d * d * 9.0) * 0.55; float w = 0.7 + 0.6 * n1(UV.x * 24.0 - TIME * 14.0);
	ALBEDO = mix(color.rgb, vec3(1.0), clamp(core * 0.32, 0.0, 0.85)) * (core + halo * w) * 1.4; ALPHA = ends * pow(1.0 - t, 1.4);
}
