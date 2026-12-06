extends Screen
## Credits: how the game, music and art were made, fonts, engine and privacy.


func build() -> void:
	var box := UIKit.column(self, true, 16)
	UIKit.header(box, tr("cred_title"), on_back)
	for key in ["cred_made", "cred_music", "cred_sound", "cred_art", "cred_fonts", "cred_engine"]:
		box.add_child(UIKit.label(tr(key + "_h"), UIKit.SUB))
		box.add_child(UIKit.label(tr(key), ""))
	box.add_child(UIKit.label(tr("cred_privacy"), UIKit.CAPTION))
