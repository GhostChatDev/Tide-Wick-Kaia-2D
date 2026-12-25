shader_type canvas_item;
// The mirror of the flooded floor (game/water.gd): rows of what is above the line, turned over, shifted a little by the ripple, darker and bluer below.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
uniform float floor_line = 222.0;   // picture px of the surface
uniform float camera_x = 0.0;
uniform float clock = 0.0;

void fragment() {
	float below = floor(SCREEN_UV.y / SCREEN_PIXEL_SIZE.y - floor_line);
	if (below < 0.0) {
		discard;
	}
	float x = floor(FRAGCOORD.x) + camera_x;
	float wave = floor(sin(below * 1.3 + clock * 0.07 + floor(below / 3.0) * 2.1) * min(0.6 + below * 0.14, 4.0) + 0.5);
	vec2 from = vec2(SCREEN_UV.x + wave * SCREEN_PIXEL_SIZE.x, (floor_line - 1.0 - floor(below * 1.7)) * SCREEN_PIXEL_SIZE.y);
	vec3 c = texture(screen, clamp(from, vec2(0.0), vec2(1.0))).rgb;
	float deep = clamp(0.28 + below / 64.0, 0.0, 0.86);
	c = mix(c * vec3(0.86, 0.84, 1.0), vec3(0.05, 0.05, 0.14), deep);
	// thin lines of light that drift on it
	float row = mod(below, 7.0);
	float glint = sin(x * 0.11 + below * 1.9 + clock * 0.05) + sin(x * 0.037 - clock * 0.031 + below);
	if (row == 3.0 && glint > 1.45) {
		c += vec3(0.30, 0.22, 0.14) * (1.0 - deep);
	}
	if (below == 0.0) {
		c = vec3(0.98, 0.70, 0.45);
	} else if (below == 1.0) {
		c = mix(c, vec3(0.45, 0.22, 0.38), 0.7);
	}
	COLOR = vec4(c, 1.0);
}
