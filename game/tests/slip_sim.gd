extends SceneTree
## Slip recovery: a steady player (timing spread `sigma`) who now and then slips on one note: skips
## it, hits it far too late, or double taps it. Counts the damage the RULES add beyond the slipped
## note itself: notes the player hit inside their window that were judged miss, taps given to
## another note than the one aimed at, and combo breaks (stray/wrong) from honest taps.
##   godot --headless --path game -s res://tests/slip_sim.gd -- [difficulty] [runs] [slip_rate]

func _init() -> void:
	var a := OS.get_cmdline_user_args()
	var diffs := [a[0]] if a.size() > 0 and a[0] != "all" else ["hard", "expert"]
	var runs := int(a[1]) if a.size() > 1 else 20
	var rate := float(a[2]) if a.size() > 2 else 0.03
	var total := {}
	for f in DirAccess.get_files_at("res://data/songs"):
		if not f.begins_with("suno_"):
			continue
		var song := SongData.load_file("res://data/songs/" + f)
		for d in diffs:
			if not d in song.difficulties():
				continue
			var tot := {}
			for r in runs:
				var st := play(song, d, 0.028, rate, 500 + r)
				for k in st:
					tot[k] = tot.get(k, 0.0) + float(st[k])
			var line := "%-28s %-6s" % [f.get_basename(), d]
			for k in ["slips", "collateral", "stolen", "lost_hits", "honest_breaks", "hb_stray", "hb_wrong", "hb_locked"]:
				line += " %s=%.2f" % [k, tot.get(k, 0.0) / runs]
				total[k] = total.get(k, 0.0) + tot.get(k, 0.0) / runs
			print(line)
	print("TOTAL per run, summed over charts: ", total)
	quit()


static func play(song: SongData, diff: String, sigma: float, rate: float, seed_: int) -> Dictionary:
	var s := Session.new(song, diff, {"health": false})
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_
	var ev: Array = []   # [t, kind, lane, id, note index, honest]
	var id := 1
	var slipped := {}
	var slips := 0
	var fluster := 0.0   # extra lateness right after a slip, fading over the next notes
	for n in s.notes:
		if n.kind == Note.Kind.REST:
			continue
		if n.is_bell():
			ev.append([n.t + rng.randfn(0.0, 0.015), "ring", -1, 0, n.index, true])
			if n.kind == Note.Kind.BELL:
				continue
		var at := n.t + rng.randfn(0.0, sigma) + fluster
		fluster *= 0.5
		var honest := true
		if n.kind == Note.Kind.STEP and rng.randf() < rate:
			slips += 1
			slipped[n.index] = true
			fluster = rng.randf_range(0.03, 0.07)
			match rng.randi() % 3:
				0:
					continue                                     # skipped
				1:
					at = n.t + rng.randf_range(0.14, 0.24)       # far too late
					honest = false
				2:
					ev.append([at, "tap", n.lane, id, n.index, true])   # a double tap
					ev.append([at + 0.07, "up", n.lane, id, n.index, true])
					id += 1
					at += rng.randf_range(0.09, 0.13)
					honest = false
		ev.append([at, "tap", n.lane, id, n.index, honest])
		var up := at + 0.06
		if n.kind == Note.Kind.HOLD:
			up = n.end_t + rng.randfn(0.0, 0.02)
		ev.append([up, "up", n.lane, id, n.index, honest])
		if n.kind == Note.Kind.STOMP:
			ev.append([at + 0.03, "tap", n.lane, id + 1, n.index, honest])
			ev.append([at + 0.09, "up", n.lane, id + 1, n.index, honest])
			id += 1
		id += 1
	ev.sort_custom(func(x, y): return x[0] < y[0])
	var out := {"slips": slips, "stolen": 0, "lost_hits": 0, "honest_breaks": 0, "collateral": 0}
	var t := s.notes[0].t - 1.0
	var step := 1.0 / 60.0
	var i := 0
	while i < ev.size() or t < s.end_time():
		t += step
		while i < ev.size() and ev[i][0] <= t:
			var e: Array = ev[i]
			match e[1]:
				"tap":
					var res := s.tap(e[2], e[0], e[3])
					if e[5]:
						if res.judgement in ["stray", "wrong", "locked"]:
							out.honest_breaks += 1
							out["hb_" + res.judgement] = out.get("hb_" + res.judgement, 0) + 1
						elif res.note != null and res.note.index != e[4] and not slipped.has(res.note.index):
							out.stolen += 1
						elif res.note != null and res.note.index != e[4]:
							out.stolen += 1
						if OS.has_environment("SLIP_DEBUG") and (res.judgement in ["stray", "wrong"] or (res.note != null and res.note.index != e[4])):
							var aim: Note = s.notes[e[4]]
							var near := []
							for q in s.notes:
								if q.lane == aim.lane and absf(q.t - aim.t) < 0.6:
									near.append("%d@%+.3f%s%s" % [q.index, q.t - e[0], "*" if slipped.has(q.index) else "", q.judgement])
							print("tap lane %d aim %d off %+.3f -> %s %s | %s" % [e[2], e[4], e[0] - aim.t, res.judgement, res.note.index if res.note != null else -1, near])
				"up":
					s.release(e[0], e[3])
				"ring":
					s.ring(e[0])
			i += 1
		s.update(t)
	for n in s.notes:
		if n.kind == Note.Kind.REST or slipped.has(n.index) or not n.uses_lane():
			continue
		if n.judgement in ["miss", "wrong"]:
			out.lost_hits += 1
	out.collateral = out.stolen + out.lost_hits + out.honest_breaks
	return out
