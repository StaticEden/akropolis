// Shared helpers for all Akropolis world shaders.
uniform sampler2DArray tex_alb : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2DArray tex_nrm : filter_linear_mipmap_anisotropic, repeat_enable;
float hash21(vec2 p) { p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vnoise(vec2 p) { vec2 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f); return mix(mix(hash21(i), hash21(i + vec2(1, 0)), f.x), mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), f.x), f.y); }
// how much snow lies on top of things at this place (north of the city, more with height)
float snow_zone(vec3 w) { return clamp(smoothstep(-96.0, -165.0, w.z + (vnoise(w.xz * 0.05) - 0.5) * 30.0) + smoothstep(66.0, 88.0, w.y) * smoothstep(80.0, 20.0, w.z), 0.0, 1.0); }
vec2 wind_at(vec3 w, float t) { float g = 0.55 + 0.45 * sin(t * 0.7 + w.x * 0.05 + w.z * 0.035) + 0.35 * sin(t * 1.9 + w.x * 0.21 - w.z * 0.16); return vec2(0.8, 0.35) * g; }
