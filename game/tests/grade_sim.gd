extends SceneTree
func _init() -> void:
	var songs := ["suno_fires", "suno_rope", "suno_piazza", "suno_carnival"]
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
				for id in songs:
					for r in 3:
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
							t += 1.0 / 60.0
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
						var gname := s.grade()
						ranks[gname] = ranks.get(gname, 0) + 1
				print("%2d %4.2f %-6s | P%3d G%3d Ok%3d lost%5.1f acc %.3f %s" % [roundi(sigma*1000), skip, d, roundi(100*p/n), roundi(100*g/n), roundi(100*ok/n), lost/n, acc/n, ranks])
	quit()
