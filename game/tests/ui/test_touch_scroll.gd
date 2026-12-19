extends TestCase
## Drag scrolling in the menus (TouchScroll): a drag that starts on a row scrolls and opens nothing,
## a flick keeps gliding, a tap still opens the row.


func _mouse(vp: Viewport, pos: Vector2, down = null, rel := Vector2.ZERO) -> void:
	var e: InputEvent
	if down == null:
		var m := InputEventMouseMotion.new()
		m.position = pos
		m.global_position = pos
		m.relative = rel
		m.button_mask = MOUSE_BUTTON_MASK_LEFT
		e = m
	else:
		var b := InputEventMouseButton.new()
		b.button_index = MOUSE_BUTTON_LEFT
		b.pressed = down
		b.position = pos
		b.global_position = pos
		e = b
	vp.push_input(e)


func test_drag_on_a_row_scrolls_and_opens_nothing() -> void:
	UIHarness.fresh_profile()
	var app := UIHarness.make_app(tree, "settings")
	await UIHarness.frames(tree, 3)
	var screen := app.current()
	var sc := screen.find_child("*ScrollContainer*", true, false) as ScrollContainer
	if sc == null:
		for c in screen.find_children("*", "ScrollContainer", true, false):
			sc = c
			break
	if not check(sc != null, "settings scrolls"):
		UIHarness.free_app(app)
		return
	var vp := app.get_viewport()
	var opened := []
	for b: BaseButton in sc.find_children("*", "BaseButton", true, false):
		b.pressed.connect(func() -> void: opened.append(b.name))
	var start := sc.get_global_rect().get_center()
	sc.scroll_vertical = 0
	_mouse(vp, start, true)
	await tree.process_frame
	var p := start
	for i in 12:
		p += Vector2(0, -25)
		_mouse(vp, p, null, Vector2(0, -25))
		await tree.process_frame
	check(sc.scroll_vertical > 150, "the list follows the finger (%d px)" % sc.scroll_vertical)
	var held := sc.scroll_vertical
	_mouse(vp, p, false)
	await UIHarness.frames(tree, 3)
	check(opened.is_empty(), "nothing under the finger was opened or toggled (%s)" % str(opened))
	var ts := sc.get_node_or_null("TouchScroll") as TouchScroll
	if ts == null:
		for c in sc.get_children(true):
			if c is TouchScroll:
				ts = c
	check(ts != null and (ts.gliding() or sc.scroll_vertical > held), "a flick keeps the list gliding")
	await tree.create_timer(2.5).timeout
	check(ts != null and not ts.gliding(), "and the glide comes to rest")
	UIHarness.free_app(app)
	UIHarness.restore_profile()


func test_a_tap_still_opens_a_row() -> void:
	UIHarness.fresh_profile()
	var app := UIHarness.make_app(tree, "free_play")
	await UIHarness.frames(tree, 3)
	var fp := app.current()
	var row := fp.find_child("Song_" + SongLibrary.story()[4].id, true, false) as Control
	var vp := app.get_viewport()
	var c := row.get_global_rect().get_center()
	_mouse(vp, c, true)
	await tree.process_frame
	_mouse(vp, c + Vector2(0, 4), null, Vector2(0, 4))   # a tap wobbles a little
	await tree.process_frame
	_mouse(vp, c + Vector2(0, 4), false)
	await UIHarness.frames(tree, 2)
	check_eq((fp.get("song") as SongData).id, SongLibrary.story()[4].id, "the tapped row is picked")
	UIHarness.free_app(app)
	UIHarness.restore_profile()
