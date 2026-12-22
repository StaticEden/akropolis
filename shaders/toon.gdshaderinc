// Anime light model shared by characters, monsters and the world.
// Bands instead of gradients. Shadow colour comes from toon_ambient, never from black.
global uniform vec4 toon_ambient : source_color;
global uniform vec4 toon_sky : source_color;
float toon_band(float x, float edge, float soft) { return smoothstep(edge - soft, edge + soft, x); }
// ndl = dot(N, L), att = attenuation incl. shadow. Returns the lit amount in two steps.
float toon_ramp(float ndl, float att, float edge, float soft, bool dir) {
	if (dir) { float s = toon_band(ndl, edge, soft) * toon_band(att, 0.45, 0.12); float s2 = toon_band(ndl, edge - 0.28, soft) * toon_band(att, 0.45, 0.12); return s * 0.78 + s2 * 0.22; }
	float r = clamp(ndl * 0.5 + 0.5, 0.0, 1.0) * att; return (toon_band(r, 0.10, 0.03) * 0.35 + toon_band(r, 0.34, 0.04) * 0.65) * min(att * 2.0, 1.0);
}
