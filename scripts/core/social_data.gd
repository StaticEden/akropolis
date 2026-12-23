class_name SocialData
## Words and wardrobes for the simulated adventurers. All names are made up.
const FIRST_M := ["Corvin", "Halvard", "Dorian", "Bastian", "Osric", "Lucan", "Evander", "Cassian", "Tiber", "Alaric", "Ronan", "Silas", "Leoric", "Theron", "Maddox", "Idris", "Caelum", "Joren", "Varric", "Emeric", "Castor", "Renzo", "Mikkel", "Tobias"]
const FIRST_F := ["Ariadne", "Mirelle", "Tamsin", "Isaura", "Yvaine", "Seraphine", "Nerys", "Calista", "Odile", "Rosalind", "Vesna", "Thalia", "Liora", "Freya", "Ondine", "Sunniva", "Elspeth", "Marisol", "Ilse", "Kaia", "Delphine", "Runa", "Petra", "Noor"]
const LAST := ["Voss", "Reyne", "Okta", "Ashgrove", "Bell", "Pell", "Lind", "Crow", "Marsh", "Fenn", "Halloway", "Thorne", "Vantar", "Sable", "Merrow", "Quill", "Harrow", "Vale", "Stormgaard", "Castellan", "Ravn", "Duskmere", "Locke", "Wynter", "Hale", "Orsini", "Greyward", "Skov", "Bramble", "Nightingale"]
const HANDLE := ["Soup Of Doom", "Mild Peril", "Left Boot", "Gravy Knight", "Two Coats", "Almost Awake", "Sir Regret", "Wet Sandal", "Lord Bread", "Quiet Goat", "Big Tuesday", "Free Hugs", "Nice Hat", "Old Milk"]
const TITLES := ["Keeper of the Ninth Step", "Statue of Limitations", "Of the Silver Awning", "Professional Bystander", "Unpaid Intern", "Warden of the Good Bench", "Late Again", "Three Drachma Hero", "Listener at Doors", "Second Favourite", "The Unfinished", "Friend of Crabs", "Slayer of Mondays", "Technically a Wizard", "The Overdressed", "Survivor of Stairs", "Harbour Rat", "The Well Rested", "Nobody's Tank", "Heaven's Lost Property", "Bringer of Snacks", "Seventh Wheel", "The Glamorous", "Moonlit Accountant", "Here for the Hat", ""]
const GUILDS := {"OWL": {"name": "Order of the Overdue Owl", "motto": "Wisdom, eventually."}, "SALT": {"name": "Saltwater Society", "motto": "We swim after raids."}, "BREAD": {"name": "Bread and Circuses", "motto": "Mostly bread."}, "NOON": {"name": "The High Noon Choir", "motto": "Loud at twelve. Quiet at one."}, "VEIL": {"name": "Velvet Eclipse", "motto": "Dress code strictly enforced."}, "": {}}
const ICONS := ["", "", "", "stat_new", "stat_mentor", "stat_away", "stat_party", ""]
const HAIR_M := [1, 5, 8, 10, 13, 16, 16, 1, 6, 9, 3, 15]
const HAIR_F := [2, 3, 4, 7, 11, 12, 14, 14, 15, 10, 16, 12]
const HAIR_COL := ["0f0e11", "17120f", "241812", "3a2417", "5a3a22", "7a5734", "b79a6c", "d8cbb0", "e6e3de", "a9a6a8", "6b1f1a", "3b1014", "1c2536", "2a1f35", "8c4a24"]
const TIPS := ["", "", "", "5e1518", "e8e0d2", "2f4666", "5a3a78", "b9803a", "7f8f98"]
const EYES := ["5d7690", "7e96a6", "5f7a4e", "86703a", "6b4326", "8a6a9a", "a23c34", "b89448", "40696a"]
const DYES := [["1a1a1d", "2a2422"], ["4a1216", "17110f"], ["1d2733", "2b2320"], ["2e2a24", "1a1614"], ["c9c2b4", "3a2c22"], ["22303a", "8a7a5e"], ["3a1f33", "1b1518"], ["1f2b22", "2c241c"], ["55504a", "1c1b1c"], ["7a6a52", "2a201a"], ["0f0f12", "5a1a1c"], ["d9d4c8", "1b1b1e"]]
const CLASS_SET := {"vagabond": ["ragged"], "samurai": ["ronin", "ronin", "blackguard"], "crackhead": ["tweaker", "tweaker", "techwear"], "dancer": ["hype", "hype", "royal"], "wizard": ["shadow", "shadow", "eclipse"], "magical": ["intern", "intern", "royal"], "grill": ["grill", "blackguard", "hoplite"]}
const GLAM := ["longcoat", "blackguard", "royal", "techwear", "cafe", "yukata", "skylander", "eclipse", "frost", "grove", "longcoat", "ronin", "shadow"]
const BIO := ["Looking for a bench with a view and people who do not count the wine.", "Tank by accident. Fashion on purpose.", "I log in to stand here.", "Will trade gossip for potions.", "Casual. Dramatic. Usually late.", "If found, return to the plaza.", "Ask me about my coat.", "Here since the stairs were shorter."]
## ordinary talk. {n} = somebody's first name, {p} = you
const SAY := ["nice coat", "is that dye oxblood or just blood", "anyone else fall off the belvedere today", "i have been sitting here for an hour and it is the best content", "whose cat is this", "the light is so good right now, screenshots", "brb soup", "do not jump off the lighthouse. the view is great but the end is not", "who parked an airship on the plaza", "gonna level grill next, i like yelling at food",
	"wait you can sit on the fountain?", "this hat has seen things", "one more dungeon and then bed", "that is what you said four dungeons ago", "{n} take the hat off please", "what is a good first class", "samurai. always samurai", "wizard if you like standing still", "the crabs respawn faster when you complain", "ok but the boots though", "my glamour is finished and so is my wallet"]
const GUILD := ["morning birds", "who took the guild ladder. it was a gift", "{n} just hit 20!!", "grats!!", "gratz {n}", "chest has potions, take some, leave some", "hunt train tonight?", "count me in", "i am bringing snacks", "can someone craft me a belt. mine is ceremonial", "welcome {p}, sit anywhere", "somebody tell {n} the boss is the other way", "ty for the help earlier", "new screenshots are on the wall by the bar"]
const SHOUT := ["LFM Kolossus, need one tank and one optimist", "selling junk tusks, slightly used", "cove party after the hunt, bring swimwear", "lost: one left boot. sentimental value", "Velvet Eclipse is recruiting. bring a mirror", "anyone for the sky islands? leaving in five", "buying marble noses. do not ask"]
const PARTY := ["o/", "ready", "i am ready, i was born ready, i need to repair", "pull whenever", "nice", "that hit me for a lot", "out of the red pls", "good pull", "lol", "one sec drinking potion", "that was clean", "my fault", "it was not my fault"]
const PARTY_JOIN := ["o/ ty for the invite", "hey {p}!", "hi all, what are we killing", "yo. lead the way", "finally someone with a plan"]
const REPLY := {"hello": ["hey {p}!", "o/", "hi hi", "evening"], "help": ["press J, it lists what to do. i lived without it for a week", "follow the marker. it is rarely wrong", "talk to Theano up at the temple, she knows classes"], "thanks": ["np", "any time", "<3"], "party": ["i can come, invite me", "sure, inv", "what for? also yes"], "hunt": ["when it shows up everybody goes. just follow the crowd", "stand behind it. never in front. NEVER in front"], "bye": ["cya {p}", "gn!", "take care o/"], "coat": ["thank you i worked very hard on this", "madame chroma, top shelf"], "other": ["true", "haha", "mood", "real", "honestly same", "?"]}
const KEYS := {"hello": ["hi", "hey", "hello", "yo", "o/", "sup", "hej"], "help": ["help", "how", "where", "what do"], "thanks": ["thx", "thanks", "ty", "thank"], "party": ["party", "group", "invite", "lfg", "join"], "hunt": ["hunt", "boss", "kerberon", "boreas", "keraunos"], "bye": ["bye", "gn", "night", "cya"], "coat": ["coat", "outfit", "glam", "nice", "cool", "look"]}
const HUNTS := [{"id": "hunt_south", "beast": "hunt_kerberon", "rank": "A", "zone": "Southern Groves", "map": "akropolis"}, {"id": "hunt_north", "beast": "hunt_boreas", "rank": "S", "zone": "Northern Pass", "map": "akropolis"}, {"id": "hunt_sky", "beast": "hunt_keraunos", "rank": "S", "zone": "Hesperid Skylands", "map": "skylands"}]
## world bosses for the hunts
const BEASTS := {
"hunt_kerberon": {"id": "hunt_kerberon", "name": "Kerberon", "boss": true, "hunt": true, "r": 2.4, "h": 5.6, "speed": 6.5, "reach": 6.0, "aggro": 0.0, "hp": 1.0, "dmg": 0.8, "drops": ["potion"], "special": {"name": "", "shape": "circle", "size": 11.0, "cast": 3.0, "mult": 2.2, "cd": 8.0}, "title": "Three Opinions, One Dog",
	"moves": [
		{"name": "Heel", "shape": "circle", "size": 11.0, "cast": 3.0, "mult": 2.3, "cd": 8.0, "anim": "slam"},
		{"name": "Tail and Teeth", "shape": "cone", "size": 16.0, "width": 140.0, "cast": 2.6, "mult": 2.1, "cd": 7.0, "anim": "sweep"},
		{"name": "Three Barks", "shape": "fan", "size": 24.0, "width": 34.0, "count": 3, "cast": 2.6, "mult": 2.1, "cd": 7.0, "anim": "special"},
		{"name": "Fetch", "shape": "line", "size": 26.0, "width": 6.0, "cast": 2.2, "mult": 2.2, "cd": 8.0, "anim": "attack", "dash": true, "phase": 1},
		{"name": "Buried Bones", "shape": "rain", "size": 4.6, "count": 9, "cast": 2.4, "mult": 1.9, "cd": 7.0, "anim": "slam", "phase": 1}]},
"hunt_boreas": {"id": "hunt_boreas", "name": "Boreas", "boss": true, "hunt": true, "r": 2.3, "h": 4.6, "speed": 5.5, "reach": 6.0, "aggro": 0.0, "hp": 1.0, "dmg": 0.8, "drops": ["potion"], "special": {"name": "", "shape": "circle", "size": 11.0, "cast": 3.0, "mult": 2.2, "cd": 8.0}, "title": "The Reason You Own a Coat",
	"moves": [
		{"name": "Cold Front", "shape": "cone", "size": 20.0, "width": 110.0, "cast": 2.8, "mult": 2.2, "cd": 7.0, "anim": "special"},
		{"name": "First Snow", "shape": "circle", "size": 11.0, "cast": 3.0, "mult": 2.3, "cd": 8.0, "anim": "slam"},
		{"name": "Long Tail of Winter", "shape": "donut", "size": 18.0, "inner": 6.0, "cast": 2.7, "mult": 2.2, "cd": 7.0, "anim": "sweep"},
		{"name": "Hail", "shape": "rain", "size": 4.2, "count": 10, "cast": 2.2, "mult": 1.8, "cd": 6.0, "anim": "enrage", "phase": 1},
		{"name": "Draught Under the Door", "shape": "line", "size": 30.0, "width": 7.0, "cast": 2.4, "mult": 2.2, "cd": 7.0, "anim": "special", "phase": 1}]},
"hunt_keraunos": {"id": "hunt_keraunos", "name": "Keraunos", "boss": true, "hunt": true, "r": 2.4, "h": 4.4, "speed": 6.0, "reach": 6.0, "aggro": 0.0, "hp": 1.0, "dmg": 0.8, "drops": ["potion"], "special": {"name": "", "shape": "circle", "size": 11.0, "cast": 3.0, "mult": 2.2, "cd": 8.0}, "title": "Struck Twice, Out of Spite",
	"moves": [
		{"name": "Thunderclap", "shape": "circle", "size": 12.0, "cast": 2.8, "mult": 2.3, "cd": 7.0, "anim": "slam"},
		{"name": "Forked Tongue", "shape": "line", "size": 32.0, "width": 6.0, "cast": 2.2, "mult": 2.2, "cd": 6.0, "anim": "special"},
		{"name": "Wingbeat", "shape": "cone", "size": 18.0, "width": 160.0, "cast": 2.6, "mult": 2.1, "cd": 7.0, "anim": "sweep"},
		{"name": "Eye of the Storm", "shape": "donut", "size": 22.0, "inner": 6.5, "cast": 2.8, "mult": 2.3, "cd": 7.0, "anim": "enrage", "phase": 1},
		{"name": "Static", "shape": "rain", "size": 4.0, "count": 12, "cast": 2.0, "mult": 1.8, "cd": 6.0, "anim": "slam", "phase": 1}]},
}
