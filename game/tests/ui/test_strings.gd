extends TestCase
## Every string key used by the UI exists in English and Italian, and no Italian cell is a copy of the
## English one where a translation is expected.

const KEEP_SAME := ["lang_name_en", "lang_name_it", "date_fmt",
	"ms_signed", "lat_count", "boards_online", "unlock_remix", "section_intro",
	"app_title"]   # the game's name, Sardinian in both


func _table() -> Dictionary:
	var f := FileAccess.open("res://i18n/strings.csv", FileAccess.READ)
	var out := {}
	f.get_csv_line()
	while not f.eof_reached():
		var row := f.get_csv_line()
		if row.size() >= 3 and row[0] != "":
			out[row[0]] = [row[1], row[2]]
	return out


func test_every_key_has_both_languages() -> void:
	var t := _table()
	check(t.size() > 200, "the string table loads")
	for k in t:
		check(t[k][0].strip_edges() != "", "%s has English" % k)
		check(t[k][1].strip_edges() != "", "%s has Italian" % k)
		if not k in KEEP_SAME and t[k][0].length() > 6:
			check(t[k][0] != t[k][1], "%s is translated, not copied" % k)
		check(t[k][0].count("%") == t[k][1].count("%"), "%s: same placeholders in both" % k)


func test_every_used_key_exists() -> void:
	var t := _table()
	var re := RegEx.create_from_string("tr_?\\(\"([a-z0-9_]+)\"\\)")
	for path in _scripts("res://scripts/ui"):
		var src := FileAccess.get_file_as_string(path)
		for m in re.search_all(src):
			check(t.has(m.get_string(1)), "%s uses missing key %s" % [path.get_file(), m.get_string(1)])
	# Keys built from parts.
	for topic in ["steps", "lanes", "bells", "holds", "still", "stomps", "full"]:
		for pat in ["tut_%s_title", "tut_%s", "tut_%s_short", "tut_fail_%s"]:
			check(t.has(pat % topic), "tutorial key %s" % (pat % topic))
	for i in 5:
		check(t.has("grade_%d" % i), "grade %d" % i)
	for d in ["easy", "medium", "hard", "expert"]:
		check(t.has("diff_" + d), "difficulty %s" % d)


func test_no_historical_claims() -> void:
	# Daniele (2026-12-06): a small release with no community check, so no in-game text makes
	# historical or cultural claims about the tradition (no stop facts, dates or respect note).
	var t := _table()
	for k in t:
		check(not (k.begins_with("stop_fact_") or k.begins_with("stop_date_") or k.begins_with("cred_respect")
			or k == "cred_check"), "no historical text key %s" % k)
		if k.begins_with("month_"):
			continue  # calendar names for dates, not claims
		for s in t[k]:
			check(not ("Mamoiada" in s or "January" in s or "gennaio" in s or "tradition" in s or "tradizion" in s),
				"%s makes no claim about the tradition" % k)


func _scripts(dir: String) -> Array[String]:
	var out: Array[String] = []
	for sub in DirAccess.get_directories_at(dir):
		out.append_array(_scripts(dir.path_join(sub)))
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"):
			out.append(dir.path_join(f))
	return out
