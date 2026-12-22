shader_type spatial;
render_mode cull_disabled, depth_draw_never, shadows_disabled, skip_vertex_transform;
// Rain and driving snow: stretched cards in a box that wraps round the camera. INSTANCE_CUSTOM.xyz = place in the box, w = random.
uniform float amount = 0.0; uniform float fall = 13.0; uniform vec3 slant = vec3(0.12, 0.0, 0.05); uniform float len = 0.55; uniform float width = 0.008; uniform vec3 box = vec3(22.0, 14.0, 22.0); uniform vec3 col : source_color = vec3(0.75, 0.82, 0.90); uniform float alpha = 0.28; uniform float glow = 0.12;
varying float al;
void vertex() {
	vec4 c = INSTANCE_CUSTOM; vec3 cam = CAMERA_POSITION_WORLD; vec3 vel = vec3(slant.x * fall, -fall, slant.z * fall) * mix(0.8, 1.2, c.w); vec3 p = c.xyz * box + vel * TIME; p = mod(p - cam + box * 0.5, box) - box * 0.5; vec3 w = cam + p; vec3 d = normalize(vel); vec3 s = normalize(cross(d, w - cam) + 1e-5); float dist = length(p);
	w += s * VERTEX.x * width * max(1.0, dist * 0.22) + d * VERTEX.y * len; al = step(c.w, amount) * smoothstep(1.0, 2.5, dist) * smoothstep(box.x * 0.5, box.x * 0.32, dist); if (al < 0.01) { w = vec3(0.0, -900.0, 0.0); } VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz; NORMAL = vec3(0.0, 0.0, 1.0);
}
void fragment() { float a = (1.0 - abs(UV.x * 2.0 - 1.0)) * smoothstep(0.0, 0.3, UV.y) * smoothstep(1.0, 0.7, UV.y); ALBEDO = col; EMISSION = col * glow; ALPHA = a * al * alpha; ROUGHNESS = 0.3; }
