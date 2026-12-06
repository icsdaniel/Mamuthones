extends SceneTree
## Saves the street with its procession at a few fixed beats (user args: out folder), to compare the
## figures' drawing before and after a change pixel for pixel.

func _init() -> void:
	var out := OS.get_cmdline_user_args()[0]
	await process_frame
	var sb: Control = load("res://scripts/ui/street_backdrop.gd").new()
	sb.size = Vector2(1080, 2400)
	root.add_child(sb)
	sb.set_process(false)
	var n := 0
	for b in [10.0, 10.07, 10.21, 10.33, 10.45, 37.9]:
		sb.beat = b
		sb.set("_ring_at", sb.get("_clock") if n % 2 == 0 else -9.0)
		sb.dim = 0.3 if n == 5 else 0.0
		sb.queue_redraw()
		for c in sb.get_children():
			if c is CanvasItem:
				c.queue_redraw()
		await process_frame
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("%s/shot_%d.png" % [out, n])
		n += 1
	quit()
