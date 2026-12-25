shader_type canvas_item;
// The mirror of the flooded floor (game/water.gd): rows of what is above the line, turned over, shifted a little by the ripple, darker and bluer below.

uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_nearest;
uniform float floor_line = 222.0;   // game px of the surface
uniform float hd = 2.0;             // px of the drawn picture for one of the game
uniform float camera_x = 0.0;
uniform float clock = 0.0;

void fragment() {
	float below = (SCREEN_UV.y / SCREEN_PIXEL_SIZE.y - floor_line * hd) / hd;
	if (below < 0.0) {
		discard;
	}
	float x = FRAGCOORD.x / hd + camera_x;
	float wave = sin(below * 1.1 + clock * 0.07) * min(0.4 + below * 0.10, 3.0) + sin(x * 0.09 + below * 0.6 - clock * 0.04) * min(below * 0.05, 1.5);
	vec2 from = vec2(SCREEN_UV.x + wave * hd * SCREEN_PIXEL_SIZE.x, (floor_line - 1.0 - below * 1.7) * hd * SCREEN_PIXEL_SIZE.y);
	vec3 c = texture(screen, clamp(from, vec2(0.0), vec2(1.0))).rgb;
	float deep = clamp(0.28 + below / 64.0, 0.0, 0.86);
	c = mix(c * vec3(0.86, 0.84, 1.0), vec3(0.05, 0.05, 0.14), deep);
	// thin lines of light that drift on it
	float row = 1.0 - smoothstep(0.0, 1.0, abs(mod(below, 7.0) - 3.5));
	float glint = sin(x * 0.11 + below * 1.9 + clock * 0.05) + sin(x * 0.037 - clock * 0.031 + below);
	c += vec3(0.30, 0.22, 0.14) * (1.0 - deep) * row * smoothstep(1.2, 1.8, glint);
	c = mix(c, vec3(0.98, 0.72, 0.48), 1.0 - smoothstep(0.3, 1.2, below));
	COLOR = vec4(c, 1.0);
}
