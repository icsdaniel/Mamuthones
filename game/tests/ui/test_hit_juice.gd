extends TestCase
## Hit juice (Daniele, 2026-11-30): the big verdict, bells and stomps heard on the player's hit and
## on the beat, the bell strike's flash and the stomp's blast.


func test_bell_and_stomp_sounds_load() -> void:
	var s := tree.root.get_node_or_null("Sound")
	if not check(s != null, "Sound autoload"):
		return
	var clangs: Array = s.get("_clangs")
	check_eq((clangs[0] as Array).size(), 2, "two clang takes for a tilt up")
	check_eq((clangs[1] as Array).size(), 2, "two clang takes for a tilt down")
	check_eq((s.get("_stomps") as Array).size(), 2, "two stomp takes")
	check_eq((s.get("_clang_octaves") as Array).size(), 2, "two octave bells for a chain")


func test_verdict_is_big_and_keeps_the_weaker_of_a_chord() -> void:
	var v := Verdict.new()
	tree.root.add_child(v)
	v.width_max = 660.0
	v.show_verdict("Perfect", "perfect", "", "", 1.0)
	check_eq(v.shown(), ["PERFECT/"] as Array[String], "the word in capitals, no hint on Perfect")
	check(v.call("_fit", "PERFECT", Verdict.SCALE) >= 7, "PERFECT fits at 7 px or more per type px")
	v.show_verdict("Good", "good", "late", "", 1.0)
	check(" ".join(v.shown()).contains("GOOD"), "a weaker verdict in the same chord replaces a Perfect")
	v.show_verdict("Perfect", "perfect", "", "", 1.0)
	check(" ".join(v.shown()).contains("GOOD"), "a stronger one in the same chord does not flatter it")
	check(v.call("_fit", "CORSIA SBAGLIATA", Verdict.SCALE) * 6 * 16 <= 700, "a long Italian word is set smaller to fit")
	v.free()


func test_strike_and_blast_draw_for_their_life() -> void:
	check(WoodcutSkin.STRIKE_LIFE <= StreetSkin.STRIKE_TIME, "the strike ends before the lanes let it go")
	check(WoodcutSkin.FLASH_SOLID < WoodcutSkin.FLASH_STRIPES and WoodcutSkin.FLASH_STRIPES <= 0.1,
		"the road flash is two frames solid, two striped, and gone in a tenth of a second")


func test_an_early_bell_waits_for_its_beat() -> void:
	UIHarness.fresh_profile()
	var app := UIHarness.make_app(tree, "play", {"song_id": "carnival", "difficulty": "hard"})
	await UIHarness.frames(tree, 3)
	var play := app.current()
	var c: Conductor = play.get("conductor")
	var t := c.song_time()
	var played := [0]
	play.call("_snap_sound", t + 0.12 + c.heard_delay(), func() -> void: played[0] += 1)
	check_eq(played[0], 0, "a bell tilted 120 ms early is not heard yet")
	check_eq((play.get("_snapped") as Array).size(), 1, "it waits for its beat")
	play.call("_tick_snapped", t + 0.13, 0.016)
	check_eq(played[0], 1, "and rings on the beat")
	play.call("_snap_sound", t - 0.05, func() -> void: played[0] += 1)
	check_eq(played[0], 2, "a late bell rings at once")
	UIHarness.free_app(app)
	UIHarness.restore_profile()
