shader_type spatial;
render_mode shadows_disabled, fog_disabled, specular_disabled;
// Mist lying in the valleys far below the isles: slow soft banks, lit from above, melting into the horizon.
uniform vec3 light_col : source_color = vec3(0.86, 0.89, 0.92); uniform vec3 shade_col : source_color = vec3(0.42, 0.48, 0.55); uniform vec3 horizon : source_color = vec3(0.74, 0.80, 0.86); uniform vec3 light_dir = vec3(0.4, 0.7, 0.4); uniform float amp = 26.0; uniform float power = 1.0;
varying vec3 wp;
float h1(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float n2(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0); return mix(mix(h1(i), h1(i + vec2(1, 0)), f.x), mix(h1(i + vec2(0, 1)), h1(i + vec2(1, 1)), f.x), f.y); }
float banks(vec2 p) { vec2 q = p * 0.0060 + vec2(TIME * 0.0030, TIME * 0.0012); vec2 w = vec2(n2(q * 0.8 + 3.0), n2(q * 0.8 + 11.0)) * 1.6; float a = n2(q + w), b = n2(q * 2.3 + w * 1.4 - TIME * 0.004), c = n2(q * 5.1 + w * 2.0 + TIME * 0.006), d = n2(q * 11.0 + w * 3.0); return a * 0.52 + b * 0.27 + c * 0.14 + d * 0.07; }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; float h = banks(wp.xz); VERTEX.y += h * amp; wp.y += h * amp; }
void fragment() {
	float dist = length(CAMERA_POSITION_WORLD - wp), e = mix(2.5, 9.0, smoothstep(100.0, 600.0, dist)); float h = banks(wp.xz), hx = banks(wp.xz + vec2(e, 0.0)), hz = banks(wp.xz + vec2(0.0, e)); vec3 n = normalize(vec3((h - hx) * amp / e, 1.3, (h - hz) * amp / e));
	float l = clamp(dot(n, light_dir) * 0.75 + (h - 0.5) * 1.5 + 0.12, 0.0, 1.0); vec3 c = mix(shade_col, light_col, smoothstep(0.05, 0.95, l)); c = mix(c, horizon, smoothstep(160.0, 1100.0, dist) * 0.96); ALBEDO = vec3(0.0); EMISSION = c * power; ROUGHNESS = 1.0;
}
