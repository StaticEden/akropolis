class_name PauseWindow
extends GameWindow
## Esc menu. Pauses the tree while open.

var _menu: VBoxContainer
var _settings: Control
var _saved: Label


func _init() -> void:
	super("pause", "System", Vector2(320, 0))


func build() -> void:
	_menu = Ui.vbox(7)
	body.add_child(_menu)
	for b: Array in [["Resume", close], ["Settings", _show.bind(true)], ["Arrange interface", func() -> void:
			close()
			HUD.inst.arrange.start()], ["Save game", _save], ["Save and return to title", func() -> void: close(); Game.return_to_title()], ["Save and quit", func() -> void: Game.save_game(); get_tree().quit()]]:
		_menu.add_child(Ui.button(b[0], b[1], 0, 36))
	_saved = Ui.label("", Ui.S_SMALL, Ui.GOOD)
	_saved.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_menu.add_child(_saved)
	_settings = Ui.vbox(10)
	_settings.add_child(SettingsPanel.new())
	_settings.add_child(Ui.button("Back", _show.bind(false), 0, 36))
	body.add_child(_settings)
	_settings.visible = false


func _show(on: bool) -> void:
	_menu.visible = not on
	_settings.visible = on
	title = "Settings" if on else "System"
	custom_minimum_size.x = 540 if on else 320
	_settle = 3


func _save() -> void:
	Game.save_game()
	_saved.text = "Saved. The gods took notes."


func open() -> void:
	_saved.text = ""
	_show(false)
	super()
	get_tree().paused = true


func close() -> void:
	if visible:
		get_tree().paused = false
	super()
