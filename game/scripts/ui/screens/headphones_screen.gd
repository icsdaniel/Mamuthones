extends Screen
## First launch, step 2: suggest headphones. One tap on to the calibration when this phone has not
## been calibrated yet, else to the title. Drawn on the menus' low-res grid (PxSheet): the carved
## headphones with a sonazzo between the cups, the heading, then the cream sheet with the reason and
## the red Continue plate.

## The headphones, one cell per letter (inks K C R G B; tools: drawn in code, 2026-12-02).
const HEADPHONES := [
	"............................................",
	".................KKKKKKKKKK.................",
	".............KKKKKBBBBBBBBKKKKK.............",
	"...........KKKBBBBBGGGGGGBBBBBKKK...........",
	"..........KKBBBGGGGGBBBBGGGGBBBBKK..........",
	".........KKBBGGGBBBBBBBBBBBBBBBBBKK.........",
	".......KKKBBGGBBBBKKKKKKKKBBBBBBBBKKK.......",
	"......KKBBGGBBBKKKK......KKKKBBBBBBBKK......",
	"......KBBGGBBBKK............KKBBBBBBBK......",
	".....KKBGGBBKKK..............KKKBBBBBKK.....",
	"....KKBGGBBKK..................KKBBBBBKK....",
	"....KBBGBBKK....................KKBBBBBK....",
	"...KKBGBBKK......................KKBBBBKK...",
	"...KGGGBBK........................KBBGGGK...",
	"..KKGGGBKK........................KKBGGGKK..",
	"..KBGGGBK..........................KBGGGBK..",
	"..KBGGGKK..........................KKGGGBK..",
	".KKBGGGKKK........................KKKGGGBKK.",
	".KBBBBBBBKK......................KKBBBBBBBK.",
	"KKBBBBBBRRKK.......KKKKKK.......KKRRBBBBBBKK",
	"KBGBBBBRRRRK.......KBBBBK.......KRRRRBBBGBBK",
	"KBGBBBBRRRRK......KKBBBBKK......KRRRRBBBGBBK",
	"KBGBBCBRRRRK......KGGGGGGK......KRRRRBCBGBBK",
	"KBGBBBBRRRRK......KGCGGGGK......KRRRRBBBGBBK",
	"KBGBBCBRRRRK......KGCGGGGK......KRRRRBCBGBBK",
	"KBGBBBBRRRRK.....KKGCGGGGKK.....KRRRRBBBGBBK",
	"KBGBBCBRRRRK.....KGGCGGGGGK.....KRRRRBCBGBBK",
	"KBGBBBBRRRRK.....KGGCGGGGGK.....KRRRRBBBGBBK",
	"KBGBBCBRRRRK....KKGGCGGGGGKK....KRRRRBCBGBBK",
	"KBGBBBBRRRRK....KGGGCGGGGGGK....KRRRRBBBGBBK",
	"KBGBBCBRRRRK....KGGGCGGGGGGK....KRRRRBCBGBBK",
	"KBGBBBBRRRRK....KGGGCGGGGGGK....KRRRRBBBGBBK",
	"KBBBBBBRRRRK...KKGGGGGGGGGGKK...KRRRRBBBBBBK",
	"KKBBBBBBRRKK...KGKKKKKKKKKKGK...KKRRBBBBBBKK",
	".KBBBBBBBKK....KKKKKKRRKKKKKK....KKBBBBBBBK.",
	".KKKBBBKKK..........KRRK..........KKKBBBKKK.",
	"...KKKKK............KKKK............KKKKK...",
	"............................................",
]


func build() -> void:
	var sheet := PxSheet.new()
	sheet.name = "Sheet"
	add_child(sheet)
	var art := Control.new()
	art.name = "Headphones"
	art.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sheet.add_child(art)
	sheet.add_picture_bm(HEADPHONES, Vector2(12, 4))
	var y := 4.0 + HEADPHONES.size() + 6.0
	for l in sheet.wrap(tr("hp_title"), "f5", 64):
		sheet.add_text(l, Vector2(34, y), PxSheet.C, "f5", 1)
		y += 9.0
	y += 3.0
	sheet.cream_from = y
	y += 6.0
	for l in sheet.wrap(tr("hp_body"), "f3", 62):
		sheet.add_text(l, Vector2(3, y), PxSheet.K)
		y += 7.0
	y += 4.0
	var go := sheet.add_plate("Continue", Rect2(2, y, 64, 15), PxSheet.R,
		[PxSheet.line(tr("hp_continue"), Vector2(4, 4), PxSheet.C, "f5"),
		PxSheet.icon(PxSheet.ICON_PLAY, Vector2(55, 4), PxSheet.C)], _next)
	go.tooltip_text = tr("hp_continue")
	sheet.fit(y + 15.0 + 2.0 + 5.0)


func _next() -> void:
	Profile.set_flag("headphones_seen", true)
	if Profile.has_flag("calibrated"):
		app.reset("title")
	else:
		app.replace("calibration", {"first_run": true})


func on_back() -> void:
	app.replace("language")
