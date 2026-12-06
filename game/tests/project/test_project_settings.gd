extends TestCase
## Settings the game cannot work without on a phone.


func test_motion_sensors_enabled() -> void:
	# Godot 4.4+ leaves the phone's sensors off unless enabled here; without them the bell tilt
	# would never ring on Android.
	for k in ["enable_accelerometer", "enable_gravity", "enable_gyroscope"]:
		check(bool(ProjectSettings.get_setting("input_devices/sensors/" + k, false)), k + " is on")


## The export leaves out the first, synthesized versions of the stops (a recording replaced each,
## 2026-10-28) to keep the phone app light (Daniele, 2026-12-02: "weight added up quite a lot").
## Every song a player can reach must still ship its music and its lift.
func test_export_keeps_every_playable_song() -> void:
	var cfg := ConfigFile.new()
	check_eq(cfg.load("res://export_presets.cfg"), OK, "export presets read")
	var reachable: Array[SongData] = SongLibrary.catalogue()
	if SongLibrary.tutorial() != null:
		reachable.append(SongLibrary.tutorial())
	check(reachable.size() >= 14, "the catalogue has the recorded songs")
	for sec in cfg.get_sections():
		if not sec.ends_with(".options") and cfg.has_section_key(sec, "exclude_filter"):
			var filters: Array = Array(str(cfg.get_value(sec, "exclude_filter")).split(",", false)).map(
				func(x: String) -> String: return x.strip_edges())
			check(filters.has("tests/*"), "%s leaves out the tests" % sec)
			for s in reachable:
				var path := s.audio_for(false).trim_prefix("res://")
				for p in [path, path.get_basename() + "_lift.ogg"]:
					for f: String in filters:
						check(not p.match(f), "%s ships %s (not left out by %s)" % [sec, p, f])
			var dropped := 0
			for s in SongLibrary.all():
				if not s in reachable and s.audio_for(false) != "":
					var p := s.audio_for(false).trim_prefix("res://")
					if filters.any(func(f: String) -> bool: return p.match(f)):
						dropped += 1
			check(dropped >= 6, "%s leaves out the unplayable first versions (%d)" % [sec, dropped])
