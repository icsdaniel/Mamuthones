class_name Verdict
extends Control
## The hit's verdict, big, in the middle of the road just above the hit rings (Daniele, 2026-11-30:
## "I don't see the feedback on the timing for the hit. It's too small and minimal"). One word at a
## time, in the woodcut's pixel type at 7-8 screen px per type px: PERFECT cream on a red block
## shadow, GOOD cream, EARLY and LATE in their own colours (the Ok band), MISS grey. A Good that was
## off centre says its side underneath in the small caps, with an arrow (up = early, down = late).
## The word pops in two whole-pixel steps bigger, sits, then drops out; a new word replaces it at
## once. Bigger moments (a stomp, a bell rung on time) stamp a headline over the verdict: STOMP!
## or RING!, with the timing word under it.
##
## Two notes judged together (a chord) show one verdict: the weaker of the two, so the word never
## flatters.

const LIFE := 0.5                  ## seconds a verdict stays up
const OUT := 0.08                  ## ... the last of them shrinking away
const POP := [2, 1]                ## extra type px over the first frames (whole px: no blur)
const POP_STEP := 0.035            ## seconds each pop step shows
const SCALE := 8                   ## screen px per type px for the word
const SMALL := 3                   ## ... for the side hint and the timing word under a headline
const RANK := {"perfect": 5, "held": 4, "good": 3, "early": 2, "late": 2, "miss": 0, "wrong": 0, "one_thumb": 1}

const K := Color("#141014")
const C := Color("#efe6d2")
const R := Color("#c8352a")
const G := Color("#c9bba0")
const B := Color("#4a3c38")

var word := ""
var quality := ""
var side := ""                     ## "early" / "late" / ""
var headline := ""                 ## STOMP! / RING! over the word, or ""
var centre := Vector2.ZERO         ## where the word's centre sits (this control's coordinates)
var width_max := 640.0             ## the word is set smaller when it would be wider than this
var _t0 := -9.0
var _clock := 0.0
var _shown_at := -9.0              ## _clock the current verdict came up
var _note_t := NAN                 ## the time of the note it judged (for chords)


func _init() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE


## Shows a verdict. q: perfect, good, early, late, held, miss, wrong, one_thumb. s: the side hint.
## note_t: the judged note's time; verdicts for notes of one time (a chord) merge.
func show_verdict(text: String, q: String, s := "", head := "", note_t := NAN) -> void:
	var chord := not is_nan(note_t) and absf(note_t - _note_t) < 0.002
	_note_t = note_t
	if chord and visible_now() and head == "" and headline == "":
		# a chord: keep the weaker verdict
		if int(RANK.get(q, 3)) >= int(RANK.get(quality, 3)):
			return
	word = text.to_upper()
	quality = q
	side = s
	headline = head.to_upper()
	_t0 = _clock
	_shown_at = _clock
	queue_redraw()


func clear() -> void:
	word = ""
	headline = ""
	queue_redraw()


func visible_now() -> bool:
	return word != "" and _clock - _t0 < LIFE


func age() -> float:
	return _clock - _t0


func _process(delta: float) -> void:
	_clock += delta
	if word != "" and _clock - _t0 < LIFE + 0.05:
		queue_redraw()


## The word's ink, its outline, and its block shadow (none: transparent).
static func inks(q: String) -> Array:
	match q:
		"perfect", "held":
			return [C, K, R]
		"good":
			return [C, K, B]
		"early":
			return [UIKit.EARLY, K, B]
		"late":
			return [UIKit.LATE, K, Color(0, 0, 0, 0)]
		"miss", "one_thumb":
			return [G, K, Color(0, 0, 0, 0)]
		"wrong":
			return [R, K, Color(0, 0, 0, 0)]
	return [C, K, Color(0, 0, 0, 0)]


## The type px size that fits `text` in width_max, at most `want`.
func _fit(text: String, want: int) -> int:
	var s := want
	while s > 2 and _text_w(text, s) > width_max:
		s -= 1
	return s


static func _text_w(text: String, s: int) -> float:
	var f := PxType.font()
	return f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, PxType.LINE * s).x


## Draws text centred on c (its cap height's middle), s screen px per type px: a K outline one type
## px all round, a block shadow `drop` type px down-right, the ink on top.
func _stamp(text: String, c: Vector2, s: int, ink: Color, edge: Color, shadow: Color, drop := 1) -> void:
	var f := PxType.font()
	var fs := PxType.LINE * s
	var w := f.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x
	# the caps are 7 type px tall, their top 2 px below the line's top (woodcut5: ascent 9)
	var base := Vector2(roundf(c.x - w * 0.5), roundf(c.y + 3.5 * s))
	var d := float(s)
	if shadow.a > 0.0:
		for o: Vector2 in [Vector2(drop + 1, drop + 1), Vector2(drop, drop + 1), Vector2(drop + 1, drop)]:
			draw_string(f, base + o * d, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, K)
		draw_string(f, base + Vector2(drop, drop) * d, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, shadow)
	for o: Vector2 in [Vector2(-1, -1), Vector2(0, -1), Vector2(1, -1), Vector2(-1, 0), Vector2(1, 0),
			Vector2(-1, 1), Vector2(0, 1), Vector2(1, 1)]:
		draw_string(f, base + o * d, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, edge)
	draw_string(f, base, text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs, ink)


## The side arrow: a small pixel chevron, up for early, down for late, s px per pixel.
func _arrow(c: Vector2, s: int, up: bool, col: Color) -> void:
	var rows := ["..#..", ".###.", "#####"] if up else ["#####", ".###.", "..#.."]
	var o := (c - Vector2(2.5, 1.5) * s).round()
	for j in rows.size():
		for i in 5:
			if rows[j][i] == "#":
				draw_rect(Rect2(o + Vector2(i, j) * s - Vector2(s, s) * 0.34, Vector2(s, s) * 1.68), K)
	for j in rows.size():
		for i in 5:
			if rows[j][i] == "#":
				draw_rect(Rect2(o + Vector2(i, j) * s, Vector2(s, s)), col)


func _draw() -> void:
	if word == "":
		return
	var a := _clock - _t0
	if a >= LIFE:
		return
	var pop := 0
	var k := int(a / POP_STEP)
	if k < POP.size() and not UIKit.reduced_motion():
		pop = POP[k]
	var shrink := 0
	if a > LIFE - OUT:
		shrink = 2
	var ink: Array = inks(quality)
	var c := centre
	if quality == "miss" and a < 0.16 and not UIKit.reduced_motion():
		# a miss shudders sideways
		c.x += roundf(sin(a * 90.0) * 6.0 * (1.0 - a / 0.16))
	if headline != "":
		var hs := _fit(headline, SCALE + 2) + pop - shrink
		var hy := c.y - 7.0 * float(SCALE) * 0.5 - 6.0
		var hcol := R if headline != "RING!" else C
		var hsh := C if hcol == R else R
		_stamp(headline, Vector2(c.x, hy), maxi(hs, 2), hcol, K, hsh, 1)
		# the timing word under it, smaller
		var ws := SMALL + 1 - (1 if shrink > 0 else 0)
		_stamp(word, Vector2(c.x, hy + 7.0 * float(hs) * 0.5 + 7.0 * float(ws) * 0.5 + float(hs) * 2.5), ws, ink[0], ink[1], ink[2], 1)
		return
	var s := _fit(word, SCALE) + pop - shrink
	s = maxi(s, 2)
	_stamp(word, c, s, ink[0], ink[1], ink[2], 1)
	if side != "":
		var hint := tr("judge_hint_" + side).to_upper()
		var hy := c.y + 7.0 * float(s) * 0.5 + 7.0 * float(SMALL) * 0.5 + float(s) * 2.0
		var hc := UIKit.side_color(side)
		var hw := _text_w(hint, SMALL)
		_stamp(hint, Vector2(c.x + 6.0 * SMALL, hy), SMALL, hc, K, Color(0, 0, 0, 0))
		_arrow(Vector2(c.x - hw * 0.5 - 2.0 * SMALL + 6.0 * SMALL - 8.0, hy), SMALL, side == "early", hc)


## What the verdict shows right now, as "WORD/HINT" ("" when nothing shows), for tests.
func shown() -> Array[String]:
	if not visible_now():
		return []
	var hint := tr("judge_hint_" + side).to_upper() if side != "" else ""
	return [(headline + " " if headline != "" else "") + word + "/" + hint]
