class_name TouchScroll
extends Node
## Phone-style drag scrolling for a ScrollContainer (Daniele, 2026-12-13: "scrolling is very bad").
##
## Godot's own touch drag only starts when the press reaches the ScrollContainer itself, but the
## menus are lists of full-width buttons that take the press first: a drag that began on a row did
## not scroll, or scrolled and then opened the row on release, and nothing kept moving after a flick.
## This node reads the touches before the buttons do (_input): past DEADZONE of vertical travel it
## takes over, cancels the press of the button under the finger (so lifting the finger opens
## nothing), follows the finger 1:1, and on release keeps gliding with the flick's speed, slowing by
## FRICTION. A tap while gliding only stops the glide. Godot's own drag is switched off.
## Add with TouchScroll.attach(scroll_container).

const DEADZONE := 14.0      ## px of travel before a touch becomes a drag (a tap wobbles less)
const FRICTION := 4.5       ## glide slows by e^(-FRICTION * t)
const MIN_SPEED := 30.0     ## px/s: the glide stops under this
const MAX_SPEED := 6000.0
const SAMPLE := 0.08        ## s of recent motion the flick's speed is read from

var sc: ScrollContainer
var _down := false
var _dragging := false
var _start := Vector2.ZERO
var _start_scroll := 0.0
var _samples: Array = []     ## [time, y]
var _speed := 0.0
var _cancelled: BaseButton = null
var _swallow_tap := false


static func attach(p_sc: ScrollContainer) -> TouchScroll:
	var t := TouchScroll.new()
	t.name = "TouchScroll"
	t.sc = p_sc
	p_sc.scroll_deadzone = 1 << 20   # Godot's own drag never starts: this node scrolls
	p_sc.add_child(t, false, Node.INTERNAL_MODE_BACK)
	return t


func _ready() -> void:
	set_process(false)


func _input(event: InputEvent) -> void:
	if sc == null or not sc.is_visible_in_tree():
		return
	var mb := event as InputEventMouseButton
	if mb != null and mb.button_index == MOUSE_BUTTON_LEFT:
		if mb.pressed:
			if not sc.get_global_rect().has_point(mb.position):
				return
			_swallow_tap = _speed != 0.0
			_stop_glide()
			_down = true
			_dragging = false
			_start = mb.position
			_start_scroll = sc.scroll_vertical
			_samples = [[_now(), mb.position.y]]
			if _swallow_tap:
				get_viewport().set_input_as_handled()   # a tap that stops a glide opens nothing
		elif _down:
			_down = false
			if _dragging:
				_dragging = false
				get_viewport().set_input_as_handled()
				_speed = clampf(_flick_speed(), -MAX_SPEED, MAX_SPEED)
				if absf(_speed) >= MIN_SPEED:
					set_process(true)
				else:
					_speed = 0.0
			elif _swallow_tap:
				get_viewport().set_input_as_handled()
			_swallow_tap = false
		return
	var mm := event as InputEventMouseMotion
	if mm == null or not _down:
		return
	var d := mm.position - _start
	if not _dragging:
		if absf(d.y) < DEADZONE or absf(d.y) < absf(d.x):
			return
		_dragging = true
		_cancel_press()
		_start = mm.position   # follow from here: no jump by the deadzone
		_start_scroll = sc.scroll_vertical
		d = Vector2.ZERO
	sc.scroll_vertical = int(roundf(_start_scroll - d.y))
	_samples.append([_now(), mm.position.y])
	while _samples.size() > 2 and _now() - float(_samples[0][0]) > SAMPLE:
		_samples.pop_front()
	get_viewport().set_input_as_handled()


func _process(delta: float) -> void:
	if _speed == 0.0:
		set_process(false)
		return
	var before := sc.scroll_vertical
	sc.scroll_vertical = int(roundf(sc.scroll_vertical - _speed * delta))
	_speed *= exp(-FRICTION * delta)
	if absf(_speed) < MIN_SPEED or sc.scroll_vertical == before and absf(_speed * delta) >= 1.0:
		_stop_glide()


## Whether the list is gliding after a flick (tests).
func gliding() -> bool:
	return _speed != 0.0


func _stop_glide() -> void:
	_speed = 0.0
	set_process(false)


# The finger's speed over the last SAMPLE seconds, in px/s (positive = finger moving down).
func _flick_speed() -> float:
	if _samples.size() < 2:
		return 0.0
	var a: Array = _samples[0]
	var b: Array = _samples[-1]
	if _now() - float(b[0]) > SAMPLE:
		return 0.0   # the finger rested before lifting: no flick
	var dt := float(b[0]) - float(a[0])
	return (float(b[1]) - float(a[1])) / dt if dt > 0.001 else 0.0


# The button under the finger lets go of its press, so lifting the finger after a drag opens nothing.
func _cancel_press() -> void:
	var c := get_viewport().gui_get_hovered_control()
	while c != null and not (c is BaseButton) and c != sc:
		c = c.get_parent_control()
	if c is BaseButton and not (c as BaseButton).disabled:
		_cancelled = c
		_cancelled.disabled = true   # clears its press (BaseButton.set_disabled)...
		_restore_button.call_deferred()   # ...and it is back at once, its press gone


func _restore_button() -> void:
	if _cancelled != null and is_instance_valid(_cancelled):
		_cancelled.disabled = false
	_cancelled = null


func _now() -> float:
	return Time.get_ticks_usec() / 1_000_000.0
