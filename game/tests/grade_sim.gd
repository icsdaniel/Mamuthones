extends SceneTree
func _init() -> void:
	var songs := ["suno_fires", "suno_piazza"]
	print("sigma skip | n  P%  G%  Ok%  miss  acc  rank")
	for sigma in [0.025, 0.04, 0.06]:
		for skip in [0.0, 0.01, 0.03, 0.06, 0.10]:
			for d in ["medium", "hard"]:
				var acc := 0.0
				var lost := 0.0
				var p := 0.0
				var g := 0.0
				var ok := 0.0
				var n := 0.0
				var ranks := {}
				var tim := 0.0
				var hr := 0.0
				var cb := 0.0
				for id in songs:
					for r in 2:
						var s := Session.new(SongData.load_file("res://data/songs/%s.json" % id), d, {"health": false})
						var rng := RandomNumberGenerator.new()
						rng.seed = r * 31 + 7
						var ev := []
						var tid := 1
						for nt in s.notes:
							if nt.kind == Note.Kind.REST:
								continue
							if rng.randf() < skip:
								continue
							var at: float = nt.t + rng.randfn(0.0, sigma)
							if nt.is_bell():
								ev.append([at, "ring", 0, 0])
								if nt.kind == Note.Kind.BELL:
									continue
							ev.append([at, "tap", nt.lane, tid])
							var up: float = at + 0.06
							if nt.kind == Note.Kind.HOLD:
								up = nt.end_t
							ev.append([up, "up", nt.lane, tid])
							if nt.kind == Note.Kind.STOMP:
								ev.append([at + 0.03, "tap", nt.lane, tid + 1])
								ev.append([at + 0.09, "up", nt.lane, tid + 1])
								tid += 1
							tid += 1
						ev.sort_custom(func(x, y): return x[0] < y[0])
						var t := s.notes[0].t - 1.0
						var i := 0
						while i < ev.size() or t < s.end_time():
							t += 1.0 / 20.0
							while i < ev.size() and ev[i][0] <= t:
								var e: Array = ev[i]
								if e[1] == "tap": s.tap(e[2], e[0], e[3])
								elif e[1] == "up": s.release(e[0], e[3])
								else: s.ring(e[0])
								i += 1
							s.update(t)
						var tot := float(s.stats.total)
						acc += s.accuracy(); lost += s.lost_notes(); n += 1
						p += s.stats.perfect / tot; g += s.stats.good / tot; ok += (s.stats.early + s.stats.late) / tot
						var hits := float(s.stats.perfect + s.stats.good + s.stats.early + s.stats.late)
						tim += (s.stats.perfect + 0.75 * s.stats.good + 0.4 * (s.stats.early + s.stats.late)) / maxf(hits, 1.0)
						hr += hits / tot
						cb += float(s.max_combo) / tot
						var gname := s.grade()
						ranks[gname] = ranks.get(gname, 0) + 1
				print("%2d %4.2f %-6s | lost%5.1f timing %.3f hits %.3f combo %.3f %s" % [roundi(sigma*1000), skip, d, lost/n, tim/n, hr/n, cb/n, ranks])
	quit()
