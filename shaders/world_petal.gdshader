shader_type spatial;
render_mode cull_disabled, unshaded, shadows_disabled, depth_draw_always;
// Drifting petals, leaves and snow: small bent cards, flat colour, lit by the mood of the map.
uniform float bright = 1.0;
varying vec4 c;
void vertex() { c = COLOR; }
void fragment() { if (c.a < 0.35) { discard; } ALBEDO = c.rgb * bright * (FRONT_FACING ? 1.0 : 0.82); ALPHA = 1.0; }
