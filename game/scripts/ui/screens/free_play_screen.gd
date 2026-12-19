extends Screen
## Free play: every song at every difficulty (all open from the start), any unlocked bell set, the
## remix when earned. The difficulties are tabs along the top; the song list under them shows each
## song's best score and grade at the open difficulty. Below, whether a ghost is there to race.

## The version and difficulty picked last, kept while the game runs: coming back to Free Play (after a
## song, or from the menu) opens on them instead of the original at Easy (Daniele, 2026-12-10: the
## remix "switched back" to the original).
static var last_song_id := ""
static var last_difficulty := "easy"

var song: SongData
var difficulty := "easy"
var use_remix := false
var _song_buttons := {}
var _tabs: HBoxContainer
var _info: Label
var _remix: CheckButton
var _versions: VBoxContainer
var _lead: SongData   ## the picked stop's row (song is the picked version of it)


func build() -> void:
	var cols := UIKit.column_with_footer(self, 14)
	var box := cols[0]
	var head := UIKit.header(box, tr("free_title"), on_back)
	# the scores (this phone's bests and the platform's ladders), off the title since 2026-10-28
	var scores := UIKit.button(tr("title_boards"), func() -> void: app.open("boards"), UIKit.QUIET)
	scores.name = "Leaderboards"
	scores.custom_minimum_size = Vector2(UIKit.TOUCH * 2.4, UIKit.TOUCH)
	head.add_child(scores)
	# The difficulties are tabs along the top; the songs below show their best at the open one.
	var items := []
	for d in SongData.DIFFICULTIES:
		items.append([d, tr("diff_" + d)])
	_tabs = UIKit.tabs(box, items, difficulty, _pick_diff)
	# one row per stop (its lead, like the story); the stop's other versions are tabs above Play
	for s in SongLibrary.story():
		var b := UIKit.list_row(str(s.stop), UIKit.song_title(s), "", GradeBadge.new(-1), "open", _pick_stop.bind(s))
		(b.get_child(0).get_child(b.get_child(0).get_child_count() - 1) as Control).name = "Grade"
		b.toggle_mode = true
		b.name = "Song_" + s.id
		box.add_child(b)
		_song_buttons[s.id] = b
	_remix = CheckButton.new()
	_remix.custom_minimum_size.y = UIKit.TOUCH
	_remix.focus_mode = Control.FOCUS_NONE
	_remix.toggled.connect(func(on: bool) -> void:
		use_remix = on
		_pick_song(song))
	_remix.name = "Remix"
	box.add_child(_remix)
	_info = UIKit.label("", UIKit.CAPTION)
	box.add_child(_info)
	# The versions sit in the footer just above Play: under the list they fell behind it (outside
	# review, 2026-10-31). The tabs name themselves (Original, Remix), so no heading.
	_versions = VBoxContainer.new()
	_versions.name = "VersionBox"
	_versions.add_theme_constant_override("separation", 8)
	cols[1].add_child(_versions)
	var play := UIKit.button(tr("stop_play"), _play, UIKit.PRIMARY)
	play.name = "Play"
	cols[1].add_child(play)
	var first := SongLibrary.get_song(Progression.next_stop())
	var last := SongLibrary.get_song(last_song_id)
	if last != null:
		first = _lead_of(last)
	if first == null and not SongLibrary.story().is_empty():
		first = SongLibrary.story()[0]
	_pick_diff(last_difficulty)
	if first != null:
		_pick_stop(first, last)


## A stop's row: its lead version, and the stop's versions as tabs above Play (when it has more).
func _pick_stop(lead: SongData, version: SongData = null) -> void:
	_lead = lead
	for id in _song_buttons:
		UIKit.row_select(_song_buttons[id], id == lead.id)
	for c in _versions.get_children():
		_versions.remove_child(c)
		c.queue_free()
	var vs := SongLibrary.versions(lead)
	if vs.size() > 1:
		var items := []
		for v in vs:
			items.append([v.id, tr("version_" + (v.version if v.version != "" else "original"))])
		var pick: SongData = version if version != null and version in vs else lead
		var tabs := UIKit.tabs(_versions, items, pick.id, func(id: String) -> void:
			UIKit.select_tab(_versions.get_node("Tabs"), id)
			_pick_song(SongLibrary.get_song(id)))
		tabs.name = "Tabs"
		_pick_song(pick)
		return
	_pick_song(lead)


## The stop row a version belongs to (its lead).
func _lead_of(v: SongData) -> SongData:
	for s in SongLibrary.story():
		if v in SongLibrary.versions(s):
			return s
	return null


func _pick_song(s: SongData) -> void:
	song = s
	last_song_id = s.id
	var remix_open := s.has_remix() and Progression.remix_unlocked(s.id)
	_remix.visible = s.has_remix()
	_remix.disabled = not remix_open
	_remix.text = tr("stop_remix") if remix_open else tr("stop_remix_locked")
	if not remix_open:
		use_remix = false
		_remix.set_pressed_no_signal(false)
	_show_bests()
	_refresh()


func _pick_diff(d: String) -> void:
	difficulty = d
	last_difficulty = d
	UIKit.select_tab(_tabs, d)
	_show_bests()
	_refresh()


## Every stop row shows the best grade reached on it (any difficulty, any version) and the best score
## at the chosen difficulty (the picked version's on the picked stop).
func _show_bests() -> void:
	for id in _song_buttons:
		var b: Button = _song_buttons[id]
		var sd := SongLibrary.get_song(id)
		if sd == _lead and song != null:
			sd = song
		var best: Dictionary = Profile.best(UIKit.board_song_id(sd, use_remix and sd == song), difficulty)
		# The badge is the best grade ever reached on the stop, at any difficulty and in any version
		# (Daniele, 2026-12-13); the caption is the score at the open difficulty.
		var top := -1
		var fc := false
		for v in SongLibrary.versions(SongLibrary.get_song(id)):
			top = maxi(top, UIKit.best_grade(v.id))
			fc = fc or UIKit.any_full_combo(v.id)
		_badge(b, top, UIKit.fmt_score(int(best.get("score", 0))) if not best.is_empty() else "", fc)


## The best score (caption) and grade (right end) of a song row.
func _badge(b: Button, grade: int, score: String, fc := false) -> void:
	var row := b.get_child(0) as HBoxContainer
	var old := row.get_node_or_null("Grade")
	if old != null:
		row.remove_child(old)
		old.queue_free()
	var badge := GradeBadge.new(grade, false, fc)
	badge.name = "Grade"
	badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
	row.add_child(badge)
	var text := row.get_child(1) as VBoxContainer
	if text.get_child_count() > 1:
		text.remove_child(text.get_child(1))
	if score != "":
		var l := UIKit.label(score, UIKit.CAPTION, false)
		l.name = "Score"
		l.mouse_filter = Control.MOUSE_FILTER_IGNORE
		l.add_theme_color_override("font_color", PixelPalette.GOLD[5])
		text.add_child(l)


func _refresh() -> void:
	if song == null:
		return
	var best: Dictionary = Profile.best(UIKit.board_song_id(song, use_remix), difficulty)
	if best.is_empty():
		_info.text = tr("stop_no_best")
	else:
		_info.text = tr("stop_best") % [UIKit.fmt_score(int(best.get("score", 0))), Session.grade_name(UIKit.grade_of(best))]
		if Profile.has_ghost(UIKit.board_song_id(song, use_remix), difficulty):
			_info.text += "\n" + tr("free_ghost")


func _play() -> void:
	if song == null:
		return
	app.open("play", {
		"song_id": song.id,
		"difficulty": difficulty,
		"remix": use_remix,
	})
