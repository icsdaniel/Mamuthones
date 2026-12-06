extends SceneTree
## Plays a whole song in Autoplay from the very start (the screen's load, the count-in and every
## first hit, bell and stomp included) and reports each frame that took much longer than usual, with
## what was judged in it, so a stall can be traced to the moment that caused it.
##   godot --path game --rendering-driver opengl3 --resolution 540x1200 -s res://tests/hitch_probe.gd -- \
##       [song] [difficulty] [secs=<n>] [anim=full|calm|off]
## With --headless it measures only the scripts (no drawing). Compare runs, not absolute numbers.

const PROFILE := "user://probe_profile.cfg"

var profile: Node
var _secs := 60.0
var _t0 := 0
var _last := 0
var _times: Array[float] = []
var _events: Array[String] = []     ## what was judged in each frame
var _pending := ""
var _hooked := false
var _load_ms := 0.0
var _first_frame_ms := 0.0


func _init() -> void:
	Engine.max_fps = 0
	OS.low_processor_usage_mode = false
	var a := OS.get_cmdline_user_args()
	var song_id := a[0] if a.size() > 0 and not "=" in a[0] else "suno_carnival"
	var diff := a[1] if a.size() > 1 and not "=" in a[1] else "expert"
	await process_frame
	profile = root.get_node("/root/Profile")
	profile.load_profile(PROFILE)
	profile.reset()
	for f in profile.FLAGS:
		profile.set_flag(f, true)
	for x in a:
		if x.begins_with("secs="):
			_secs = float(x.substr(5))
		elif x.begins_with("anim="):
			profile.set_setting("animations", x.substr(5))
	var start := {"song_id": song_id, "difficulty": diff, "remix": false, "autoplay": true, "human": false}
	var t := Time.get_ticks_usec()
	var app: Control = load("res://scenes/main.tscn").instantiate()
	app.set("start_screen", "play")
	app.set("start_args", start)
	root.add_child(app)
	_load_ms = (Time.get_ticks_usec() - t) / 1000.0
	_t0 = Time.get_ticks_msec()
	_last = Time.get_ticks_usec()
	process_frame.connect(_tick)


func _hook() -> void:
	var play: Node = root.find_child("Play", true, false)
	if play == null or play.get("session") == null:
		return
	var s: Object = play.get("session")
	s.connect("judged", func(n: Object, j: String, _o: float) -> void:
		var kind := "?"
		if n != null:
			kind = str(n.get("kind"))
			if n.call("is_bell"):
				kind = "bell"
		_pending += "%s:%s " % [kind, j])
	s.connect("stomp_landed", func(_n: Object, j: String, _o: float, _b: bool) -> void: _pending += "STOMP:%s " % j)
	_hooked = true


func _tick() -> void:
	var now := Time.get_ticks_usec()
	var dt := (now - _last) / 1000.0
	_last = now
	if not _hooked:
		_hook()
	if _times.is_empty():
		_first_frame_ms = dt
	_times.append(dt)
	_events.append(_pending)
	_pending = ""
	if Time.get_ticks_msec() - _t0 < _secs * 1000.0:
		return
	process_frame.disconnect(_tick)
	var sorted := _times.duplicate()
	sorted.sort()
	var med: float = sorted[sorted.size() / 2]
	var avg := 0.0
	for x in _times:
		avg += x
	avg /= _times.size()
	print("PROBE load=%.0fms first_frame=%.0fms frames=%d median=%.2fms avg=%.2fms p95=%.2fms p99=%.2fms worst=%.1fms" % [
		_load_ms, _first_frame_ms, _times.size(), med, avg, sorted[int(sorted.size() * 0.95)],
		sorted[int(sorted.size() * 0.99)], sorted[-1]])
	var over := 0
	for i in _times.size():
		if i < 3:
			continue
		if _times[i] > maxf(med * 2.5, med + 8.0):
			over += 1
			print("SPIKE frame %d at %.2fs: %.1f ms  [%s]  prev[%s]" % [i, _sum(i) / 1000.0, _times[i], _events[i].strip_edges(),
				_events[i - 1].strip_edges()])
	print("SPIKES %d" % over)
	# the cost of what follows a moment: frames in the 0.4 s after it against the median
	var after := {}
	for i in _times.size():
		for ev in _events[i].split(" ", false):
			var kind := str(ev).split(":")[0]
			var acc: Array = after.get(kind, [0.0, 0])
			var k := i + 1
			var span := 0.0
			while k < _times.size() and span < 400.0:
				span += _times[k]
				acc[0] += _times[k]
				acc[1] += 1
				k += 1
			after[kind] = acc
	for kind in after:
		print("AFTER %s: %.2f ms a frame over %d frames (median %.2f)" % [kind, after[kind][0] / maxf(1, after[kind][1]), after[kind][1], med])
	print("MEM static=%.1fMB video=%.1fMB textures=%.1fMB objects=%d" % [
		Performance.get_monitor(Performance.MEMORY_STATIC) / 1048576.0,
		Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0,
		Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED) / 1048576.0,
		Performance.get_monitor(Performance.OBJECT_COUNT)])
	if OS.get_cmdline_user_args().has("tex"):
		_cached("res://art")
		for vp in root.find_children("*", "SubViewport", true, false):
			print("VIEWPORT %s %s mode=%d" % [vp.get_path(), (vp as SubViewport).size, (vp as SubViewport).render_target_update_mode])
		var seen := {}
		for nd in root.find_children("*", "", true, false):
			for prop in nd.get_property_list():
				if prop.type == TYPE_OBJECT:
					var v = nd.get(prop.name)
					if v is ImageTexture and not seen.has(v):
						seen[v] = true
						print("IMGTEX %6.2fMB %s %s.%s" % [v.get_width() * v.get_height() * 4 / 1048576.0, v.get_size(), nd.get_path(), prop.name])
	profile.load_profile()
	quit()


func _sum(i: int) -> float:
	var s := 0.0
	for k in i:
		s += _times[k]
	return s


func _cached(dir: String) -> void:
	for d in DirAccess.get_directories_at(dir):
		_cached(dir.path_join(d))
	for f in DirAccess.get_files_at(dir):
		var p := dir.path_join(f)
		if (f.ends_with(".png") or f.ends_with(".webp")) and ResourceLoader.has_cached(p):
			var t: Texture2D = load(p)
			print("CACHED %6.2fMB %dx%d %s" % [t.get_width() * t.get_height() * 4 / 1048576.0, t.get_width(), t.get_height(), p])
