extends TestCase
## Forward and back through the menus, first launch into the tutorial, and the pause menu.


func test_first_launch_leads_to_the_menu() -> void:
	UIHarness.fresh_profile(false)
	Profile.set_setting("language", "")
	var app := UIHarness.make_app(tree)
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "language_screen", "a fresh install starts on the language choice")
	check(UIHarness.press(app, "Lang_it"), "Italian can be picked")
	await UIHarness.frames(tree, 2)
	check_eq(TranslationServer.get_locale().substr(0, 2), "it", "the language changes at once")
	check_eq(app.current().screen_name(), "headphones_screen", "then the headphone suggestion")
	check(UIHarness.press(app, "Continue"), "headphones: continue")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "calibration_screen", "then the calibration, since this phone is not calibrated")
	check(UIHarness.press(app, "UseSlam"), "calibration: the buttons instead (no sensors here)")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "latency_screen", "then the sound delay test")
	check(UIHarness.press(app, "Skip"), "delay test: skip")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "title_screen", "then the menu: the tutorial is optional")
	check_eq(app.stack.size(), 1, "the title is the bottom of the stack")
	for b in ["Tutorial", "Settings"]:
		check(app.current().find_child(b, true, false) != null, "the menu offers %s" % b)
	var next := Progression.next_stop()
	check(next != "" and SongLibrary.get_song(next).kind != "tutorial", "Continue leads to the first song, not the tutorial (%s)" % next)
	check(Progression.is_unlocked(SongLibrary.story()[1].id), "the first song is open without the tutorial")
	UIHarness.free_app(app)
	TranslationServer.set_locale("en")
	# A second launch goes straight to the title.
	var again := UIHarness.make_app(tree)
	await UIHarness.frames(tree, 2)
	check_eq(again.current().screen_name(), "title_screen", "the headphone tip shows once")
	UIHarness.free_app(again)
	UIHarness.restore_profile()


## A phone that was never calibrated starts at the calibration, even after the first-run steps.
func test_uncalibrated_phone_starts_at_calibration() -> void:
	UIHarness.fresh_profile()
	Profile.set_flag("calibrated", false)
	var app := UIHarness.make_app(tree)
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "calibration_screen", "an uncalibrated phone opens on the calibration")
	check(UIHarness.press(app, "UseSlam"), "calibration: the buttons instead")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "latency_screen", "then the delay test")
	UIHarness.free_app(app)
	var again := UIHarness.make_app(tree)
	await UIHarness.frames(tree, 2)
	check_eq(again.current().screen_name(), "title_screen", "once calibrated, the title")
	UIHarness.free_app(again)
	UIHarness.restore_profile()


## The calibration is redone from Settings (off the title since 2026-10-28).
func test_calibrate_from_the_menu() -> void:
	UIHarness.fresh_profile()
	var app := UIHarness.make_app(tree)
	await UIHarness.frames(tree, 2)
	check(UIHarness.press(app, "Settings"), "title: Settings")
	await UIHarness.frames(tree, 2)
	check(UIHarness.press(app.current(), "Calibrate"), "settings: Calibrate")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "calibration_screen", "the tilt calibration first")
	check(UIHarness.press(app.current(), "UseSlam"), "no sensor here: play with buttons")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "settings_screen", "back to the settings")
	check(UIHarness.press(app.current(), "Latency"), "settings: the delay test")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "latency_screen", "then the delay test")
	check(UIHarness.press(app.current(), "Start"), "the delay test starts")
	await UIHarness.frames(tree, 2)
	check(UIHarness.press(app.current(), "Skip"), "Skip stays on screen while the test runs")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "settings_screen", "and leads back to the settings")
	UIHarness.free_app(app)
	UIHarness.restore_profile()


func test_quit_leaves() -> void:
	UIHarness.fresh_profile()
	var app := UIHarness.make_app(tree)
	await UIHarness.frames(tree, 2)
	var title: GDScript = load("res://scripts/ui/screens/title_screen.gd")
	var before: int = title.quit_calls
	# no Quit button since 2026-10-28 (phones leave with back or home): back on the title leaves
	check(app.current().find_child("Quit", true, false) == null, "the title has no Quit button")
	app.current().on_back()
	check_eq(title.quit_calls, before + 1, "back on the title closes the game")
	# Quit from the pause menu inside a tutorial lesson leaves the tutorial.
	check(UIHarness.press(app, "Tutorial"), "title: Tutorial")
	await UIHarness.frames(tree, 2)
	var tut := app.current()
	check_eq(tut.screen_name(), "tutorial_screen", "the tutorial opens")
	check(UIHarness.press(tut, "Try"), "a lesson starts")
	await UIHarness.frames(tree, 3)
	var lesson := tut.find_child("Lesson", true, false)
	check(lesson != null, "the lesson is playing")
	if lesson != null:
		lesson.call("pause")
		await UIHarness.frames(tree, 2)
		check(UIHarness.press(lesson, "Quit"), "the lesson's pause menu has Quit")
		await UIHarness.frames(tree, 2)
		check_eq(app.current().screen_name(), "title_screen", "Quit leaves the tutorial for the menu")
	UIHarness.free_app(app)
	UIHarness.restore_profile()


func test_menus_forward_and_back() -> void:
	UIHarness.fresh_profile()
	var app := UIHarness.make_app(tree)
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "title_screen", "a returning player starts on the title")
	var routes := [
		["StoryMap", "story_screen"], ["FreePlay", "free_play_screen"],
		["Settings", "settings_screen"], ["Tutorial", "tutorial_screen"],
	]
	check(app.current().find_child("Workshop", true, false) == null, "no Workshop on the title (removed 2026-10-31)")
	for r in routes:
		check(UIHarness.press(app, r[0]), "title has %s" % r[0])
		await UIHarness.frames(tree, 2)
		check_eq(app.current().screen_name(), r[1], "%s opens" % r[0])
		check(UIHarness.press(app.current(), "Back"), "%s has a back button" % r[1])
		await UIHarness.frames(tree, 2)
		check_eq(app.current().screen_name(), "title_screen", "back from %s returns to the title" % r[1])
	# The scores are in free play (off the title since 2026-10-28).
	UIHarness.press(app, "FreePlay")
	await UIHarness.frames(tree, 2)
	check(UIHarness.press(app.current(), "Leaderboards"), "free play has Leaderboards")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "boards_screen", "Leaderboards opens")
	check(UIHarness.press(app.current(), "Back"), "boards_screen has a back button")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "free_play_screen", "back from the boards returns to free play")
	app.back()
	await UIHarness.frames(tree, 2)
	# Deeper: title -> story -> stop card -> play -> pause -> quit -> stop card -> back -> story.
	UIHarness.press(app, "StoryMap")
	await UIHarness.frames(tree, 2)
	check(UIHarness.press(app.current(), "Stop1"), "the first stop is open")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "stop_card_screen", "a stop opens its card")
	check(UIHarness.press(app.current(), "Play"), "the card has Play")
	await UIHarness.frames(tree, 3)
	var play := app.current()
	check_eq(play.screen_name(), "play_screen", "Play starts the song")
	play.call("pause")
	await UIHarness.frames(tree, 2)
	check(play.find_child("PauseMenu", true, false) != null, "pause shows the menu")
	check(play.find_child("Resume", true, false) != null and play.find_child("Restart", true, false) != null
		and play.find_child("Quit", true, false) != null, "pause menu: resume, restart, quit")
	check(UIHarness.press(play, "Quit"), "quit from pause")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "stop_card_screen", "quit returns to the card")
	app.back()
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "story_screen", "back again to the map")
	# Settings -> credits -> back.
	app.reset("settings")
	await UIHarness.frames(tree, 2)
	check(UIHarness.press(app.current(), "Credits"), "settings has credits")
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "credits_screen", "credits open")
	check(app.current().find_child("Respect", true, false) == null, "credits carry no note on the tradition")
	app.current().on_back()
	await UIHarness.frames(tree, 2)
	check_eq(app.current().screen_name(), "settings_screen", "back to settings")
	UIHarness.free_app(app)
	UIHarness.restore_profile()


func test_pause_resume_counts_back_in_from_a_bar_line() -> void:
	UIHarness.fresh_profile()
	var song := SongLibrary.story()[0]
	var app := UIHarness.make_app(tree, "play", {"song_id": song.id, "difficulty": "easy"})
	await UIHarness.frames(tree, 3)
	var play := app.current()
	var c: Conductor = play.get("conductor")
	c.use_manual_clock(true)
	for i in 30:
		c.advance(0.1)
		await tree.process_frame
	play.call("pause")
	var t := c.song_time()
	await UIHarness.frames(tree, 10)
	c.advance(1.0)
	check_near(c.song_time(), t, 0.001, "song time stands still while paused")
	UIHarness.press(play, "Resume")
	await UIHarness.frames(tree, 2)
	check(play.get("paused"), "resume first counts in")
	var bar_t: float = play.call("resume_bar_time", t)
	check_near(c.song_time(), bar_t, 0.001, "the count-in waits on the bar line one to two bars back")
	check(c.song_time() <= t + 0.001, "never ahead of where the player paused")
	var waited := 0.0
	while play.get("paused") and waited < 6.0:
		await tree.create_timer(0.1).timeout
		waited += 0.1
	check(not play.get("paused"), "the song resumes after the count-in")
	UIHarness.free_app(app)
	UIHarness.restore_profile()


## No song makes the player sit through its whole intro or outro: the music starts on a bar line
## (so the beat grid is untouched) between 4.5 s (the play screen's LEAD_MIN) and about eight seconds before the first note,
## and a whole run ends a couple of seconds after its last note.
func test_short_intros_and_outros() -> void:
	UIHarness.fresh_profile()
	var ids: Array = []
	for sd in SongLibrary.story():
		ids.append(sd.id)
	for id in ids:
		var diff := "hard"
		var app := UIHarness.make_app(tree, "play", {"song_id": id, "difficulty": diff})
		await UIHarness.frames(tree, 3)
		var play := app.current()
		var s: Session = play.get("session")
		var sd: SongData = play.get("song")
		var first: float = s.notes[0].t
		var start: float = play.call("intro_start_time")
		var lead := first - start
		check(lead >= 4.5 - 0.001 and lead < 8.0, "%s: %.1f s from the music's start to the first note" % [id, lead])
		var sb := sd.beat_at(start)
		check(start == 0.0 or absf(sb - roundf(sb / 4.0) * 4.0) < 0.001, "%s: starts on a bar line (beat %.2f)" % [id, sb])
		var last := 0.0
		for n in s.notes:
			last = maxf(last, n.end_t)
		check(s.end_time() - last <= Session.END_PAD + 0.001, "%s: ends %.1f s after the last note" % [id, s.end_time() - last])
		UIHarness.free_app(app)
	UIHarness.restore_profile()


## The first played note comes well under a minute after launch: seven taps (language, headphones,
## buttons-or-tilt, skip delay, try), and the only waits the game itself adds are the screen
## transitions and the tutorial's one-bar lead-in. Reading time is the player's; this checks the
## game leaves most of the minute for it.
func test_first_note_within_a_minute() -> void:
	UIHarness.fresh_profile(false)
	Profile.set_setting("language", "")
	var app := UIHarness.make_app(tree)
	await UIHarness.frames(tree, 2)
	var t0 := Time.get_ticks_msec()
	# Language, headphones, calibration, delay test, then the red banner: a new player's leads to the
	# first lesson (outside review, 2026-10-31), whose Try starts it.
	for b in ["Lang_en", "Continue", "UseSlam", "Skip", "PlayNext", "Try"]:
		check(UIHarness.press(app.current(), b), "first run: %s" % b)
		await UIHarness.settle(tree)
	var play: Node = null
	for n in [app.current()] + app.current().find_children("*", "", true, false):
		if n.get("session") is Session and n.get("conductor") is Conductor:
			play = n
	check(play != null, "the first song is playing")
	if play != null:
		var s: Session = play.get("session")
		var c: Conductor = play.get("conductor")
		var first := INF
		for n in s.notes:
			first = minf(first, n.t)
		while c.song_time() < first and Time.get_ticks_msec() - t0 < 60000:
			await tree.process_frame
		var secs := (Time.get_ticks_msec() - t0) / 1000.0
		check(c.song_time() >= first, "the first note arrives")
		print("  first note %.1f s after launch with instant taps" % secs)
		check(secs < 15.0, "the game's own waits before the first note stay short (%.1f s)" % secs)
	UIHarness.free_app(app)
	UIHarness.restore_profile()


## A returning player is two taps from a song (title -> stop card -> play), and on the play screen the
## lanes (note-reading space) take most of the height at every store size; the procession scene sits
## above them and never eats into it.
func test_two_taps_to_a_song_and_lanes_dominate() -> void:
	for sz in [Vector2i(720, 1440), Vector2i(720, 1280), Vector2i(720, 1600), Vector2i(1536, 2048)]:
		UIHarness.fresh_profile()
		var app := UIHarness.make_app(tree, "", {}, sz)
		await UIHarness.frames(tree, 2)
		check(UIHarness.press(app, "PlayNext"), "title: one tap on the next stop")
		await UIHarness.settle(tree)
		check(UIHarness.press(app.current(), "Play"), "stop card: second tap plays")
		await UIHarness.settle(tree)
		var play := app.current()
		check_eq(play.screen_name(), "play_screen", "two taps reach the song")
		var lanes: LaneView = play.get("lanes")
		var street: StreetBackdrop = play.get("scene")
		var h := play.size.y
		print("  %s: lanes %.0f%% of height, %.0f%% of width" % [sz, lanes.size.y / h * 100.0, lanes.size.x / play.size.x * 100.0])
		check(lanes.size.y >= h * 0.8, "%s: the lanes are the stage (%.0f%% of the height)" % [sz, lanes.size.y / h * 100.0])
		check(lanes.size.x >= minf(play.size.x * 0.95, 890.0), "%s: the road's near end fills the width (%.0f px)" % [sz, lanes.size.x])
		check(street != null, "%s: the woodcut street is behind the lanes" % sz)
		UIHarness.free_app(app)
		UIHarness.restore_profile()


## At every store size an outer lane's note at the hit line is well on the screen (the lanes are laid
## longer below the fire when needed), and the lanes follow the street's painted lines up to the fire.
func test_outer_notes_stay_on_screen() -> void:
	for sz in [Vector2i(720, 1440), Vector2i(720, 1280), Vector2i(720, 1600), Vector2i(1080, 1920), Vector2i(1536, 2048)]:
		UIHarness.fresh_profile()
		var app := UIHarness.make_app(tree, "", {}, sz)
		await UIHarness.frames(tree, 2)
		UIHarness.press(app, "PlayNext")
		await UIHarness.settle(tree)
		UIHarness.press(app.current(), "Play")
		await UIHarness.settle(tree)
		var play := app.current()
		var lanes: LaneView = play.get("lanes")
		var street: StreetBackdrop = play.get("scene")
		var f := lanes.field_rect()
		var hl := LaneSkin.hit_line_y(f)
		var to_street := street.get_global_transform().affine_inverse() * lanes.get_global_transform()
		var nearest := INF
		for s in 2:
			var cx := lanes.lane_center(0 if s == 0 else 2).x
			var at: Vector2 = to_street * lanes.project(Vector2(cx, hl))
			var gap := at.x if s == 0 else street.size.x - at.x
			nearest = minf(nearest, gap)
			check(gap >= street.size.x * 0.08, "%s: an outer note at the hit line is well on the screen (%.0f px)" % [sz, gap])
			var far: Vector2 = to_street * lanes.project(Vector2(cx, 0.0))
			var fire := street.pic_point(StreetBackdrop.FIRE_BASE)
			check(absf(far.y - fire.y) < street.size.y * 0.06, "%s: lane %d starts at the fire" % [sz, s * 2])
		print("  %s: outer notes at least %.0f px in from the edge at the hit line" % [sz, nearest])
		UIHarness.free_app(app)
		UIHarness.restore_profile()


## Leaving the app while a song is still loading: the music that starts once it is loaded waits
## under the pause menu instead of playing while the notes stand still; Resume counts in.
func test_leaving_the_app_while_a_song_loads() -> void:
	UIHarness.fresh_profile()
	var song := SongLibrary.story()[1]
	var app := UIHarness.make_app(tree, "play", {"song_id": song.id, "difficulty": "easy"})
	var play := app.current()
	play.call("pause")   # before its first frame: the song has not started yet
	await tree.process_frame
	check(play.find_child("PauseMenu", true, false) != null, "the pause menu is up")
	await UIHarness.frames(tree, 4)
	var c: Conductor = play.get("conductor")
	check(c.is_paused(), "the music that started after loading is held")
	UIHarness.press(play, "Resume")
	await UIHarness.frames(tree, 2)
	check(play.find_child("PauseMenu", true, false) == null, "Resume closes the menu")
	var waited := 0.0
	while play.get("paused") and waited < 8.0:
		await tree.create_timer(0.1).timeout
		waited += 0.1
	check(not play.get("paused") and c.is_playing(), "and after the count-in the song plays")
	UIHarness.free_app(app)
	UIHarness.restore_profile()


## Free Play keeps the picked version through difficulty changes and when it is opened again.
func test_free_play_keeps_the_remix() -> void:
	UIHarness.fresh_profile()
	var app := UIHarness.make_app(tree, "free_play")
	await UIHarness.frames(tree, 2)
	var fp := app.current()
	var lead: SongData = SongLibrary.story()[2]
	fp.call("_pick_stop", lead)
	var vs := SongLibrary.versions(lead)
	check(UIHarness.press(fp, "Tab_" + vs[1].id), "the remix tab")
	for d in ["hard", "expert", "medium"]:
		check(UIHarness.press(fp, "Tab_" + d), d)
		check_eq((fp.get("song") as SongData).id, vs[1].id, "the remix stays picked at %s" % d)
	app.back()
	await UIHarness.frames(tree, 2)
	var again := app.open("free_play")
	await UIHarness.frames(tree, 2)
	check_eq((again.get("song") as SongData).id, vs[1].id, "opened again, Free Play is still on the remix")
	check_eq(again.get("difficulty"), "medium", "and on the difficulty picked last")
	UIHarness.free_app(app)
	UIHarness.restore_profile()
