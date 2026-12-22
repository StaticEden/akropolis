shader_type spatial;
render_mode unshaded, shadows_disabled;
// Shadow-only copy of hats: still shades the ground and the body, never blacks out the face below the brim.
void vertex() { VERTEX += vec3(0.0);   // writing VERTEX keeps Godot from swapping in its shared shadow material
	if (IN_SHADOW_PASS) { POSITION = PROJECTION_MATRIX * (MODELVIEW_MATRIX * vec4(VERTEX, 1.0) + vec4(0.0, 0.0, -0.58, 0.0)); } }
void fragment() { ALBEDO = vec3(0.0); }
