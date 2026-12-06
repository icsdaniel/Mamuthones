class_name PxSheet
extends Control
## The menus' low-res canvas (Daniele, 2026-12-02: the start screen and main menu "should be low res
## pixel as the play screen"). Everything on it is set on one grid of cells, each cell two of the
## play screen's art pixels, like the agreed main screen (tools/art/menu_alt/render_c.py, r23): the
## picture, the cream sheet, the plates, the type (woodcut5 = 5x7, woodcut3 = 3x5, one type pixel per
## cell) and the icons. The grid is fitted to the screen, so a screen lays itself out once, in cells.
##
## A screen adds items in cells, then calls fit(rows). Buttons stay real Buttons (tests press them by
## name, the touch targets stay big): they are see-through and the sheet draws their plate, sunk onto
## its shadow while held.

const COLS := 67.5                  ## the grid's width in cells: the play street's 135 art px
const K := Color("#141014")
const C := Color("#efe6d2")
const R := Color("#c8352a")
const G := Color("#c9bba0")
const B := Color("#4a3c38")
const F5 := "res://fonts/woodcut5.fnt"
const F3 := "res://fonts/woodcut3.fnt"
## per face: native size, cap height, cap top below the line's top
const FACE := {"f5": [12, 7, 2], "f3": [9, 5, 2]}

## The title's picture strip (tools/art/menu_alt/render_c.py via export_game.py): 60 frames of a
## two-second loop, each 135 x 174 art px.
const STRIP := "res://art/woodcut/title_strip.png"
const STRIP_FRAME := Vector2(135.0, 174.0)
const STRIP_FRAMES := 60
const STRIP_LOOP := 2.0
## The logo's red band in the picture (tools/art/logo/drafts.py logo_band, placed by
## export_title_strip.py), in cells below the picture's top: one black edge row, the red rows, then
## a black edge and its shadow. add_picture(at, true) carries it on past the picture to both screen
## edges (Daniele, 2026-12-05: "fit the logo in the whole horizontal space").
const BAND_TOP := 69.0
const BAND_RED := 12.0
const BAND_BELOW := 3.0

## Icons, one cell per "#" (render_c.py's _LO icons).
const ICON_PLAY := ["#...", "##..", "###.", "####", "###.", "##..", "#..."]
const ICON_LEARN := [".##.", "#..#", "..#.", "....", "..#."]
const ICON_GEAR := ["#.#.#", ".###.", "##.##", ".###.", "#.#.#"]

var cell := 8.0                     ## screen px per cell
var origin := Vector2.ZERO          ## screen position of cell (0, 0)
var rows := 100.0                   ## the content's height in cells
var cream_from := -1.0              ## the sheet's top edge in cells (-1: no sheet, all black)

var _items: Array = []
var _fonts := {}
var _strip: Texture2D
var _t := 0.0
var _animated := false


func _init() -> void:
	set_anchors_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	texture_filter = CanvasItem.TEXTURE_FILTER_NEAREST
	resized.connect(_layout)


func font(face: String) -> Font:
	if not _fonts.has(face):
		_fonts[face] = load(F5 if face == "f5" else F3)
	return _fonts[face]


## Width of a line in cells.
func text_width(s: String, face := "f3") -> int:
	if s == "":
		return 0
	return int(round(font(face).get_string_size(s.to_upper(), HORIZONTAL_ALIGNMENT_LEFT, -1, FACE[face][0]).x)) - 1


## Splits `s` into lines of at most `max_w` cells.
func wrap(s: String, face: String, max_w: int) -> PackedStringArray:
	var out := PackedStringArray()
	var line := ""
	for w in s.split(" ", false):
		var t := w if line == "" else line + " " + w
		if line != "" and text_width(t, face) > max_w:
			out.append(line)
			line = w
		else:
			line = t
	if line != "":
		out.append(line)
	return out


# ---------------------------------------------------------------- items (all in cells)

func add_picture(at: Vector2, band := true) -> void:
	_strip = load(STRIP)
	_animated = true
	if band:
		_items.append({"kind": "band", "at": at})
	_items.append({"kind": "picture", "at": at})


## A line of type, its capitals' top-left at `at`. align: 0 left, 1 centre on at.x, 2 right end at at.x.
func add_text(s: String, at: Vector2, ink: Color, face := "f3", align := 0) -> void:
	_items.append({"kind": "text", "s": s.to_upper(), "at": at, "ink": ink, "face": face, "align": align})


func add_icon(bitmap: Array, at: Vector2, ink: Color) -> void:
	_items.append({"kind": "icon", "bm": bitmap, "at": at, "ink": ink})


## A dotted rule, B and cream every other cell.
func add_rule(y: float, x0: float, x1: float) -> void:
	_items.append({"kind": "rule", "y": y, "x0": x0, "x1": x1})


## A bitmap whose letters pick the inks (K C R G B, "." clear).
func add_picture_bm(bitmap: Array, at: Vector2) -> void:
	_items.append({"kind": "bm", "bm": bitmap, "at": at})


## A pressable hard-shadow plate (render_c.py block): 1-cell black outline, `fill` inside, the shadow
## straight down; held, it sinks onto its shadow. `content` items (text/icon dicts from line() and
## icon()) are placed relative to the plate and sink with it. Returns the Button.
func add_plate(node_name: String, rect: Rect2, fill: Color, content: Array, on_press: Callable, shadow := 2) -> Button:
	var b := _button(node_name, on_press)
	_items.append({"kind": "plate", "rect": rect, "fill": fill, "content": content, "button": b, "shadow": shadow})
	return b


## A see-through touch area over words or icons drawn on the sheet; held, they turn red.
func add_tap(node_name: String, rect: Rect2, content: Array, on_press: Callable) -> Button:
	var b := _button(node_name, on_press)
	_items.append({"kind": "tap", "rect": rect, "content": content, "button": b})
	return b


static func line(s: String, at: Vector2, ink: Color, face := "f3", align := 0) -> Dictionary:
	return {"kind": "text", "s": s.to_upper(), "at": at, "ink": ink, "face": face, "align": align}


static func icon(bitmap: Array, at: Vector2, ink: Color) -> Dictionary:
	return {"kind": "icon", "bm": bitmap, "at": at, "ink": ink}


func _button(node_name: String, on_press: Callable) -> Button:
	var b := Button.new()
	b.name = node_name
	b.flat = true
	b.focus_mode = Control.FOCUS_NONE
	b.add_theme_font_size_override("font_size", PxType.LINE * 2)
	for st in ["normal", "hover", "pressed", "hover_pressed", "focus", "disabled"]:
		b.add_theme_stylebox_override(st, StyleBoxEmpty.new())
	b.pressed.connect(func() -> void:
		Sound.ui("tap")
		on_press.call())
	for sig in [b.button_down, b.button_up, b.mouse_exited]:
		sig.connect(queue_redraw)
	add_child(b)
	return b


# ---------------------------------------------------------------- fitting

## Fits `content_rows` cells of height and COLS of width into the screen above the bottom safe area,
## centred across, resting on the bottom.
func fit(content_rows: float) -> void:
	rows = content_rows
	_layout()


func _layout() -> void:
	if size.x <= 0.0 or size.y <= 0.0:
		return
	var safe := UIKit.safe_margins(self)
	var avail := size.y - safe.y - safe.w - 8.0
	cell = minf(size.x / COLS, avail / rows)
	origin = Vector2(roundf((size.x - COLS * cell) * 0.5), roundf(size.y - safe.w - rows * cell))
	for it in _items:
		if it.has("button"):
			var r: Rect2 = it.rect
			if it.kind == "plate":
				r.size.y += it.shadow
			var a := _px(r.position)
			var b := _px(r.end)
			var btn: Button = it.button
			btn.position = a
			btn.size = b - a
	queue_redraw()


func _px(p: Vector2) -> Vector2:
	return (origin + p * cell).round()


func _process(delta: float) -> void:
	if not _animated or UIKit.animations_off():
		return
	_t = fposmod(_t + delta, STRIP_LOOP)
	queue_redraw()


# ---------------------------------------------------------------- drawing

func _rect(r: Rect2, ink: Color) -> void:
	var a := _px(r.position)
	var b := _px(r.end)
	if b.x > a.x and b.y > a.y:
		draw_rect(Rect2(a, b - a), ink)


func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), K)
	if cream_from >= 0.0:
		var y := _px(Vector2(0, cream_from)).y
		draw_rect(Rect2(0, y, size.x, size.y - y), C)
		draw_rect(Rect2(0, y, size.x, _px(Vector2(0, cream_from + 1)).y - y), K)
	for it in _items:
		_draw_item(it, Vector2.ZERO)


func _held(b: Button) -> bool:
	var m := b.get_draw_mode()
	return m == BaseButton.DRAW_PRESSED or m == BaseButton.DRAW_HOVER_PRESSED


func _draw_item(it: Dictionary, off: Vector2) -> void:
	match it.kind:
		"band":
			var top: float = it.at.y + off.y + BAND_TOP
			var y0 := _px(Vector2(0, top)).y
			var y1 := _px(Vector2(0, top + 1)).y
			var y2 := _px(Vector2(0, top + 1 + BAND_RED)).y
			var y3 := _px(Vector2(0, top + 1 + BAND_RED + BAND_BELOW)).y
			draw_rect(Rect2(0, y0, size.x, y1 - y0), K)
			draw_rect(Rect2(0, y1, size.x, y2 - y1), R)
			draw_rect(Rect2(0, y2, size.x, y3 - y2), K)
		"picture":
			if _strip == null:
				return
			var i := clampi(int(_t / STRIP_LOOP * STRIP_FRAMES), 0, STRIP_FRAMES - 1)
			var at: Vector2 = it.at + off
			var a := _px(at)
			var b := _px(at + STRIP_FRAME * 0.5)
			draw_texture_rect_region(_strip, Rect2(a, b - a), Rect2(i * STRIP_FRAME.x, 0.0, STRIP_FRAME.x, STRIP_FRAME.y))
		"text":
			var face: String = it.face
			var f := font(face)
			var at: Vector2 = it.at + off
			if it.align == 1:
				at.x -= floorf(text_width(it.s, face) * 0.5)
			elif it.align == 2:
				at.x -= text_width(it.s, face)
			var fsz: int = FACE[face][0]
			var base: float = at.y - FACE[face][2] + f.get_ascent(fsz)
			draw_set_transform(origin, 0.0, Vector2(cell, cell))
			draw_string(f, Vector2(at.x, base), it.s, HORIZONTAL_ALIGNMENT_LEFT, -1, fsz, it.ink)
			draw_set_transform(Vector2.ZERO)
		"icon":
			var bm: Array = it.bm
			var at: Vector2 = it.at + off
			for y in bm.size():
				var row: String = bm[y]
				for x in row.length():
					if row[x] == "#":
						_rect(Rect2(at + Vector2(x, y), Vector2.ONE), it.ink)
		"bm":
			var inks := {"K": K, "C": C, "R": R, "G": G, "B": B}
			var bm: Array = it.bm
			var at: Vector2 = it.at + off
			for y in bm.size():
				var row: String = bm[y]
				var x := 0
				while x < row.length():
					var ch := row[x]
					var n := 1
					while x + n < row.length() and row[x + n] == ch:
						n += 1
					if inks.has(ch):
						_rect(Rect2(at + Vector2(x, y), Vector2(n, 1)), inks[ch])
					x += n
		"rule":
			var x: float = it.x0
			while x < it.x1:
				_rect(Rect2(Vector2(x, it.y) + off, Vector2.ONE), B)
				x += 2.0
		"plate":
			var r: Rect2 = it.rect
			r.position += off
			var sh: float = it.shadow
			var held := _held(it.button)
			if held:
				r.position.y += sh
			else:
				_rect(Rect2(r.position + Vector2(0, sh), r.size), K)
			_rect(r, K)
			_rect(r.grow(-1.0), it.fill)
			for c in it.content:
				_draw_item(c, r.position)
		"tap":
			var held := _held(it.button)
			for c in it.content:
				var c2: Dictionary = c.duplicate()
				if held:
					c2.ink = R
				_draw_item(c2, (it.rect as Rect2).position + off)
