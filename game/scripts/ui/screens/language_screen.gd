extends Screen
## First launch, step 1: pick the language. The phone's language is offered first, as the red plate.
## The title's picture and logo above, the cream sheet below, all on the menus' low-res grid (PxSheet).


func build() -> void:
	var sheet := PxSheet.new()
	sheet.name = "Sheet"
	add_child(sheet)
	sheet.add_picture(Vector2.ZERO)
	var logo := Control.new()      # the name is drawn in the picture
	logo.name = "Logo"
	logo.mouse_filter = Control.MOUSE_FILTER_IGNORE
	sheet.add_child(logo)
	var y := 87.0
	sheet.cream_from = y
	y += 6.0
	var phone := I18n.system_locale()
	for code in ["en", "it"] if phone == "en" else ["it", "en"]:
		var first: bool = code == phone
		var label: String = tr("lang_name_" + code)
		var content := [PxSheet.line(label, Vector2(32, 4), PxSheet.C if first else PxSheet.K, "f5", 1)]
		var b := sheet.add_plate("Lang_" + code, Rect2(2, y, 64, 15), PxSheet.R if first else PxSheet.G,
			content, _choose.bind(code))
		b.tooltip_text = label
		y += 15.0 + 6.0
	sheet.fit(y + 3.0)


func _choose(code: String) -> void:
	# On the web the first tap may ask for the motion sensors, so the browser's question comes now,
	# with the choice, rather than in the middle of setup. Natively it does nothing.
	if OS.has_feature("web"):
		MotionReader.new().request_web_permission()
	Profile.set_setting("language", code)
	Profile.set_flag("language_chosen", true)
	I18n.set_locale(code)
	app.replace("headphones")


func on_back() -> void:
	pass
