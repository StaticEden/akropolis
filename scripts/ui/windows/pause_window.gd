class_name PauseWindow
extends GameWindow
## Esc menu. Pauses the tree while open.

var _menu: VBoxContainer
var _settings: Control
var _saved: Label


func _init() -> void:
	super("pause", "Paused", Vector2(460, 0))


func build() -> void:
	_menu = UIStyle.vbox(10)
	body.add_child(_menu)
	_menu.add_child(UIStyle.button("Resume", close))
	_menu.add_child(UIStyle.button("Settings", _show.bind(true)))
	_menu.add_child(UIStyle.button("Save game", _save))
	_menu.add_child(UIStyle.button("Save and return to title", func() -> void: close(); Game.return_to_title()))
	_menu.add_child(UIStyle.button("Save and quit", func() -> void: Game.save_game(); get_tree().quit()))
	_saved = UIStyle.label("", UIStyle.S_SMALL, UIStyle.GOOD, 700)
	_saved.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	_menu.add_child(_saved)
	_settings = UIStyle.vbox(14)
	_settings.add_child(SettingsPanel.new())
	_settings.add_child(UIStyle.button("Back", _show.bind(false)))
	body.add_child(_settings)
	_settings.visible = false


func _show(settings: bool) -> void:
	_menu.visible = not settings
	_settings.visible = settings
	_title.text = "Settings" if settings else "Paused"
	custom_minimum_size.x = 640 if settings else 460
	reset_size()
	_center.call_deferred()


func _save() -> void:
	Game.save_game()
	_saved.text = "Saved. The gods took notes."


func open() -> void:
	_placed = false
	_saved.text = ""
	_show(false)
	super()
	get_tree().paused = true


func close() -> void:
	if visible:
		get_tree().paused = false
	super()
