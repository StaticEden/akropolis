class_name EmotesWindow
extends GameWindow
## Every gesture you know, with its chat command. Click to perform; the window stays open.


func _init() -> void:
	super("emotes", "Emotes", Vector2(330, 0), Vector2(0.86, 0.36))


func build() -> void:
	for i: String in Game.EMOTES:
		var b := RowPick.new(false, func() -> void: ChatBox.emote(i), Vector2(8, 4))
		b.row.add_child(UITip.Framed.new(ActionBlock._emote_icon(i), 34))
		b.row.add_child(Ui.ellipsis(Ui.label(Game.EMOTES[i], Ui.S_BODY, Ui.IVORY)))
		b.row.add_child(Ui.label("/" + i, Ui.S_SMALL, Ui.MUTED))
		body.add_child(b)
	body.add_child(Ui.wrap(Ui.label("Pick a target first and you will do it at them.", Ui.S_SMALL, Ui.FAINT), 290))
