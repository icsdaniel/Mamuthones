extends TestCase
## Bests stay in the profile, their ghosts in small files beside it (2026-12-06: with every ghost
## inside, the profile grew to about 0.5 MB, rewritten at each song's end and each time the app was
## left).


func test_results_save_and_reload_with_ghosts_outside() -> void:
	UIHarness.fresh_profile()
	var expect := {}
	var songs := SongLibrary.story()
	for s: SongData in [songs[1], songs[3], songs[5]]:
		for v in SongLibrary.versions(s):
			for d in ["easy", "expert"]:
				for k in 2:
					var se := Session.new(v, d, {"health": false})
					var ap := Autoplay.new(se, true, 77 + k, 0.05 * k)
					var t := se.notes[0].t - 1.0
					while t < se.end_time():
						t += 1.0 / 30.0
						ap.update(t)
					Profile.record_result(se)
					var key: String = se.song_key() + ":" + d
					expect[key] = maxi(int(expect.get(key, 0)), se.score)
	Profile.load_profile(UIHarness.PROFILE)
	check_eq(Profile.load_status, "ok", "the profile reloads from its main file")
	var size := FileAccess.get_file_as_bytes(UIHarness.PROFILE).size()
	check(size < 20000, "the profile stays small (%d bytes for %d bests)" % [size, expect.size()])
	for key in expect:
		var parts: PackedStringArray = key.split(":")
		check_eq(int(Profile.best(parts[0], parts[1]).get("score", -1)), expect[key], "%s best kept" % key)
		var g := Ghost.from_dict(Profile.ghost(parts[0], parts[1]))
		check(not g.is_empty() and g.final_score == expect[key], "%s ghost kept with the best" % key)
		check(not Profile.best(parts[0], parts[1]).has("ghost"), "%s ghost not inside the profile" % key)
	UIHarness.restore_profile()


func test_old_profile_ghosts_move_out() -> void:
	UIHarness.fresh_profile()
	var cfg := ConfigFile.new()
	cfg.set_value("meta", "version", Profile.VERSION)
	cfg.set_value("bests", "values", {"suno_rope:hard": {"score": 1234, "plays": 1,
		"ghost": {"v": 1, "t": [1.0, 2.0], "s": [300, 1234], "final": 1234}}})
	Profile.write_sealed(cfg, UIHarness.PROFILE)
	Profile.load_profile(UIHarness.PROFILE)
	check_eq(int(Profile.best("suno_rope", "hard").get("score", 0)), 1234, "the best is read")
	check_eq(Ghost.from_dict(Profile.ghost("suno_rope", "hard")).final_score, 1234, "its ghost moved to its own file")
	check(not FileAccess.get_file_as_string(UIHarness.PROFILE).contains("\"ghost\""), "and the profile was saved without it")
	UIHarness.restore_profile()
