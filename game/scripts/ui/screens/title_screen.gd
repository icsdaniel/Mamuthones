extends Screen
## Title: the logo alone on the calm backdrop, then in the bottom half the red banner that always says
## what to do next (the next story stop), the four modes in two columns, a gold rule and Settings.
## No scene art. Scores are in free play, the calibration in Settings, and there is no Quit (phones
## close apps their own way; Android's back leaves from here) (graphics review, 2026-10-28).


var _play: Button
var sheet: PxSheet


const K := PxSheet.K
const C := PxSheet.C
const R := PxSheet.R
const G := PxSheet.G
const PIC_ROWS := 87.0          ## the picture strip, in cells (174 art px)


## "Controluce" (Daniele's main menu, review page rounds 1-23), all of it on the low-res grid like the
## agreed r23 mockup (tools/art/menu_alt/render_c.py draw_front_lo) and the play screen (Daniele,
## 2026-12-02): the Mamuthone's black mask lit from behind by the bonfire and the logo, then the
## cream sheet: the red Continue plate naming the next stop, Story and Songs, and Learn and the gear.
func build() -> void:
	Sound.stop_ambience()   # no background loops (Daniele, 2026-10-15)
	sheet = PxSheet.new()
	sheet.name = "Sheet"
	add_child(sheet)
	sheet.add_picture(Vector2.ZERO)
	var logo := Control.new()      # tests look for the logo: it is drawn in the picture
	logo.name = "Logo"
	logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sheet.add_child(logo)
	var sy := PIC_ROWS
	sheet.cream_from = sy

	# ---- the red plate: what to do next
	var kicker := tr("title_kicker_continue")
	var big := ""
	var name_text := ""
	var next_song := SongLibrary.get_song(Progression.next_stop())
	if lessons_first():
		kicker = tr("title_kicker_new")
		big = tr("title_learn_big")
		name_text = tr("title_learn_sub")
	elif next_song != null:
		big = tr("stop_n") % next_song.stop
		name_text = UIKit.song_title(next_song)
	else:
		big = tr("title_story")
		name_text = tr("title_procession")
	var pw := 64.0
	var face := "f5" if sheet.text_width(big, "f5") <= pw - 15 else "f3"
	var names := sheet.wrap(name_text, "f3", int(pw - 6))
	var ph := 19.0 + 6.0 * names.size()
	var content := [PxSheet.line(kicker, Vector2(3, 3), C), PxSheet.line(big, Vector2(3, 9), C, face)]
	for i in names.size():
		content.append(PxSheet.line(names[i], Vector2(3, 18 + 6 * i), C))
	content.append(PxSheet.icon(PxSheet.ICON_PLAY, Vector2(pw - 9, 9), C))
	var y := sy + 5.0
	_play = sheet.add_plate("PlayNext", Rect2(2, y, pw, ph), R, content, _play_next)
	_play.tooltip_text = "%s %s %s" % [kicker, big, name_text]

	# ---- Story and Songs
	y += ph + 5.0
	var bw := 30.0
	var bh := 13.0
	for i in 2:
		var item: Array = [["StoryMap", "title_story", func() -> void: app.open("story")],
			["FreePlay", "title_songs", func() -> void: app.open("free_play")]][i]
		var label := tr(item[1])
		sheet.add_plate(item[0], Rect2(2 + i * (bw + 4), y, bw, bh), G,
			[PxSheet.line(label, Vector2(bw * 0.5, 4), K, "f3", 1)], item[2])

	# ---- the small row: Learn, and the gear for Settings
	y += bh + 7.0
	sheet.add_rule(y - 3.0, 2.0, 66.0)
	sheet.add_tap("Tutorial", Rect2(1, y - 2.0, 34, 11),
		[PxSheet.icon(PxSheet.ICON_LEARN, Vector2(2, 2), K), PxSheet.line(tr("title_learn_short"), Vector2(9, 2), K)],
		func() -> void: app.open("tutorial"))
	sheet.add_tap("Settings", Rect2(54.5, y - 2.0, 12, 11),
		[PxSheet.icon(PxSheet.ICON_GEAR, Vector2(5, 2), K)], func() -> void: app.open("settings"))
	sheet.fit(y + 9.0)


## A new player's red banner leads to the lessons, not straight into a song with hearts (outside
## review, 2026-10-31). Once the lessons are done, or any stop is cleared, it names the next stop.
static func lessons_first() -> bool:
	if Profile.has_flag("tutorial_done"):
		return false
	for id in Progression.story_order():
		if Progression.cleared(id):
			return false
	return true


func _play_next() -> void:
	if lessons_first():
		app.open("tutorial")
		return
	var id := Progression.next_stop()
	if id == "" or SongLibrary.get_song(id) == null:
		app.open("story")
	else:
		app.open("stop_card", {"song_id": id})


## Tests set this to count quits instead of leaving.
static var quit_calls := 0
static var really_quit := true


func quit_game() -> void:
	quit_calls += 1
	Sound.stop_all()
	if really_quit:
		get_tree().quit()


func on_back() -> void:
	# The title is the bottom of the stack: Android back leaves the game.
	quit_game()
