extends TestCase

func test_every_result_saves_and_reloads() -> void:
	UIHarness.fresh_profile()
	var expect := {}
	for s in SongLibrary.story():
		for v in SongLibrary.versions(s):
			for d in v.difficulties():
				for k in 2:
					var se := Session.new(v, d, {"health": false})
					var ap := Autoplay.new(se, true, 77 + k, 0.05 * k)
					var t := se.notes[0].t - 1.0
					while t < se.end_time():
						t += 1.0 / 60.0
						ap.update(t)
					var r := Profile.record_result(se)
					var key := se.song_key() + ":" + d
					expect[key] = maxi(int(expect.get(key, 0)), se.score)
					check(is_finite(se.accuracy()), "%s accuracy finite" % key)
	Profile.load_profile(UIHarness.PROFILE)
	check_eq(Profile.load_status, "ok", "the profile reloads from its main file")
	for key in expect:
		var parts: PackedStringArray = key.split(":")
		check_eq(int(Profile.best(parts[0], parts[1]).get("score", -1)), expect[key], "%s best kept" % key)
	print("profile bytes: ", FileAccess.get_file_as_bytes(UIHarness.PROFILE).size())
	UIHarness.restore_profile()
