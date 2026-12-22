shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled, depth_draw_never, blend_add, fog_disabled;
// Painted sun shafts: tall cards laid along the light, soft at both ends, fading in and out one by one.
uniform vec3 col : source_color = vec3(1.0, 0.93, 0.70); uniform float power = 0.0;
varying float seed; varying float near;
void vertex() { seed = INSTANCE_CUSTOM.x; near = smoothstep(2.0, 9.0, length((MODELVIEW_MATRIX * vec4(VERTEX, 1.0)).xyz)); }
void fragment() { float x = abs(UV.x - 0.5) * 2.0; float a = smoothstep(1.0, 0.35, x) * smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.45, UV.y); a *= 0.55 + 0.45 * sin(TIME * 0.5 + seed * 40.0); a *= 0.75 + 0.25 * step(0.5, fract(UV.x * 3.0 + seed)); ALBEDO = col * a * power * near; }
