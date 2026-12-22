shader_type canvas_item;
// Two-tone fill for big lettering: hard band at height `split` (local y), used by the logo.
uniform vec4 hi : source_color = vec4(1.0, 0.97, 0.88, 1.0);
uniform vec4 lo : source_color = vec4(1.0, 0.78, 0.33, 1.0);
uniform float split = 0.0;
uniform float shine = -1.0; // x position of the travelling glint, -1 = off
varying vec2 lp;
void vertex() { lp = VERTEX; }
void fragment() {
	vec4 t = COLOR;
	vec3 c = lp.y < split ? hi.rgb : lo.rgb;
	float g = smoothstep(46.0, 40.0, abs(lp.x + lp.y * 0.5 - shine));
	COLOR = vec4(mix(c, vec3(1.0), g), t.a);
}
