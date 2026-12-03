extends RefCounted
## #777 · 승인 #770: 도착/봉밀굴 한마디를 기존 Bark로 잇는다. flags.story에 실제로 뜬 줄만 1회 기록한다.
## QuestWatch가 쥐는 작은 신호 수신자라 Main의 이동/입력 구조는 늘리지 않는다. 층 이동으로 지난 장소의 말은 버린다.
## 컷·대화·메뉴·먹 이동·다른 머리 위 글이 끝난 뒤 말한다. 음성은 Bark의 공통 경로가 맡는다.
## D-120 · #991: 이야기 바크(data/story_bark_lines.gd — 글은 #990)를 같은 줄 서기로 띄운다 — 한 장소에 여러 줄이면 차례로.
##   도호 혼잣말(장산범 처치 · 불씨/나무 새 줍기 · 비녀 건넨 뒤 · 봉밀굴 1층 메아리 뒤) · 주모 목소리(범굴 1·2층 · 봉밀굴 1~3층 — 환경 음성:
##   몸 없이 도호 앞 어둠에 뜬다) · 심굴 「달래」 마지막 한마디(쓰러진 자리).
## 왜 줄 서기인가: 봉밀굴 1층은 입장 한마디 → 주모 메아리 → 도호 대꾸가 한 걸음에 이어진다. 한 칸(옛 _key)으론 앞 줄이 뒤 줄을 덮는다.
## 대안 = 줄마다 따로 타이머(겹침 판단이 흩어진다 — 기각) · 대본 띠로 띄우기(머리 위 바크가 아니라 띠가 판을 멈춘다 — 기각).

const RESIDENTS := preload("res://world/town_residents.gd")
const APPROACH := preload("res://actors/npc_approach.gd")
const ENDING := preload("res://core/ending.gd")
const LINES := preload("res://data/story_bark_lines.gd")
const ARRIVAL := "거, 술 한잔할 데가 없구먼."
const BONGMIL_ENTRY := "발소리도 아껴야겠군."
const BONGMIL_LAST := "이 안이 끝이겠군."
const ARRIVAL_KEY := "bark/doho_arrival"
const ENTRY_KEY := "bark/bongmil_entry"
const LAST_KEY := "bark/bongmil_last"
const AFTER_ENTRY := 0.8
## 줄과 줄 사이 (앞 줄이 걷힌 뒤 숨 한 번).
const GAP := 0.6
## 주모 목소리가 뜨는 자리 — 도호 앞 어둠 (시야 OmniLight 끝쯤). 높이 = 사람 키.
const VOICE_AHEAD := 5.5
const VOICE_HEIGHT := 1.5
## 처치 · 줍기 → 도호 혼잣말 (EnemyDef.id / ItemDef.id → DOHO 키).
const KILL_LINES := {"boss_jangsanbeom": "beom_death"}
const PICK_LINES := {"seal_bulgasari": "seed_pickup", "namu_sae": "dallae_father"}
## 심굴 「달래」 (EnemyDef.id).
const DALLAE := "dallae_infected"
const DALLAE_HEIGHT := 1.1

static var armed: bool = true

var _main: Node
var _level: WeakRef
## 줄 — {key, text, who: "doho" | "voice" | "at", pos: Vector3}. 앞에서부터 하나씩.
var _lines: Array[Dictionary] = []
## 맨 앞 줄의 키 · 글 (시험 · 옛 한 칸 읽기 — dialogue_audit 가 `_key` 를 본다).
var _key: String:
	get:
		return String(_lines[0].key) if not _lines.is_empty() else ""
var _line: String:
	get:
		return String(_lines[0].text) if not _lines.is_empty() else ""
var _ready_at := 0.0
var _connected := false


func _init(main: Node) -> void:
	_main = main
	EventBus.level_loaded.connect(_on_level_loaded)
	EventBus.enemy_died.connect(_on_enemy_died)
	EventBus.item_picked.connect(_on_item_picked)


## e2e 러너만 기본으로 재운다. 정상 실행은 처음부터 true, dialogue_audit는 정상 오프닝 닫힘까지 같은 경로로 잰다.
static func set_armed(on: bool) -> void:
	armed = on
	RESIDENTS.armed = on
	APPROACH.armed = on   # 할매 다가오기(#1322)도 같은 스위치


func _on_level_loaded(level: Node3D) -> void:
	_level = weakref(level)
	_lines.clear()
	_ready_at = GameClock.now + AFTER_ENTRY
	if not _connected:
		_main.get_tree().physics_frame.connect(_tick)
		_connected = true
	if GameState.is_town():
		if armed:
			var residents := RESIDENTS.new()
			residents.name = "TownResidents"
			residents.configure(_main)
			level.add_child(residents)
		var story := DialogueStory.new(GameState.flags)
		if GameState.town_visits <= 1 and not ENDING.begun(GameState.flags) and not story.flag("jumo_met") and not story.flag("event/shaman_quest"):
			_queue(ARRIVAL_KEY, String(LINES.pick("arrival", ARRIVAL)))
		return
	if ENDING.begun(GameState.flags):
		return
	for line in place_lines(GameState.flags, String(GameState.area_id), GameState.floor_no):
		_queue(line.key, line.text, line.who)


## 장소에 들어선 걸음에 띄울 줄 (순수 — 시험이 값만 넣어 부른다). 이미 뜬 줄(story 키)은 뺀다.
## 봉밀굴: 1층 입장 → 주모 메아리 → 도호 「누가 국 끓이나」 · 2·3층 메아리(D-115 L4) · 구미원 마지막 한마디.
## 범굴 1·2층: 주모 목소리 「살려 주시우」(장산범이 살아 있는 동안 — 구미호 자신, storyline §2.3 [추천 ③]).
static func place_lines(flags: Dictionary, area: String, floor_no: int) -> Array[Dictionary]:
	var out: Array[Dictionary] = []
	var story := DialogueStory.new(flags)
	var add := func(key: String, text: String, who: String) -> void:
		if not story.flag(key):
			out.append({"key": key, "text": text, "who": who})
	if area == "bongmil_gul":
		var def := AreaDb.get_def(&"bongmil_gul")
		var boss_floor: int = def.boss_floor if def != null else 4
		if floor_no == 1:
			add.call(ENTRY_KEY, String(LINES.pick("bongmil_entry", BONGMIL_ENTRY)), "doho")
		if floor_no >= 1 and floor_no < boss_floor and floor_no <= 3:
			var echo_key := "bongmil_%df" % floor_no
			var echo: Array = LINES.pick("call/jumo_" + echo_key, LINES.JUMO_VOICE[echo_key])
			add.call("bark/jumo_echo_%d" % floor_no, String(echo[0]), "voice")
		if floor_no == 1:
			add.call("bark/doho_echo_1f", hero_line("bongmil_echo_1f"), "doho")
		if floor_no == boss_floor:
			add.call(LAST_KEY, String(LINES.pick("bongmil_last", BONGMIL_LAST)), "doho")
	elif area == "beomgul" and floor_no in [1, 2] and not Quest.den_cleared(flags, "beomgul"):
		var pool: Array = LINES.pick("call/jumo_beomgul", LINES.JUMO_VOICE["beomgul"])
		add.call("bark/jumo_beomgul_%d" % floor_no, String(pool[(floor_no - 1) % pool.size()]), "voice")
	return out


## 처치 → 혼잣말 · 심굴 「달래」의 마지막 한마디(쓰러진 자리에서 바로 — 줄 맨 앞).
func _on_enemy_died(enemy: Node, _xp: int) -> void:
	var id := String(enemy.def.id) if enemy != null and "def" in enemy and enemy.def != null else ""
	if id == DALLAE and enemy is Node3D:
		var at := (enemy as Node3D).global_position
		if not DialogueStory.new(GameState.flags).flag("bark/dallae_last"):
			_lines.push_front({"key": "bark/dallae_last", "text": String(LINES.pick("call/dallae_last", LINES.DALLAE_LAST)), "who": "at", "pos": at})
			_ready_at = minf(_ready_at, GameClock.now + 0.3)
	elif KILL_LINES.has(id):
		_queue("bark/doho_" + String(KILL_LINES[id]), hero_line(KILL_LINES[id]))


## 주인공 혼잣말 — DOHO 칸을 지금 판 사전에서 (#1255). 키(bark/doho_…)는 세이브 표시라 클래스와 상관없이 그대로 둔다.
static func hero_line(key: String) -> String:
	return String(LINES.pick(key, LINES.DOHO[key]))


func _on_item_picked(item: RefCounted) -> void:
	if item == null or not ("def" in item) or item.def == null:
		return
	var id := String(item.def.id)
	if PICK_LINES.has(id):
		_queue("bark/doho_" + String(PICK_LINES[id]), hero_line(PICK_LINES[id]))


func _queue(key: String, text: String, who: String = "doho") -> void:
	if DialogueStory.new(GameState.flags).flag(key):
		return
	for l in _lines:
		if l.key == key:
			return
	_lines.append({"key": key, "text": text, "who": who})


func _tick() -> void:
	if not armed or GameClock.now < _ready_at or not RESIDENTS.can_speak(_main):
		return
	_watch_flags()
	if _lines.is_empty():
		return
	var level: Node = _level.get_ref() if _level != null else null
	if level == null or not level.is_inside_tree() or level != _main.current_level:
		_lines.clear()
		return
	var story := DialogueStory.new(GameState.flags)
	# 기다리는 사이 그 줄 키가 이미 섰으면(장면이 같은 줄을 흡수 — #1030 prelude 끝 줄이 도착 바크) 꺼내지 않는다
	if ENDING.begun(GameState.flags) or story.flag(String(_lines[0].key)) or (_key == ARRIVAL_KEY and (story.flag("jumo_met") or story.flag("event/shaman_quest"))):
		_lines.pop_front()   # 기다리는 사이 이야기 단계가 바뀌면 지난 말은 꺼내지 않는다.
		return
	var player := _main.get_tree().get_first_node_in_group("player") as Node3D
	if player == null or Bark.current(player) != null:
		return
	var line: Dictionary = _lines[0]
	var label := _say(level, player, line)
	if label == null:
		return
	story.put(String(line.key))
	SaveSystem.save_now("story bark")
	_lines.pop_front()
	_ready_at = GameClock.now + Bark.display_sec(label) + GAP


## 대화 · 줍기 뒤 표시로만 서는 줄 — 비녀를 갑돌이 주모에게 건넨 뒤(jumo.dialogue binyeo_given) 도호 혼잣말 한 번.
## 각시귀신 자리 여우털 줄(CP-06)은 아직 코드에 없어 조건은 「건넸다」 하나(storyline §5.1-6 — CP-06 이 서면 그 표시를 더 본다).
func _watch_flags() -> void:
	if not GameState.is_town():
		return   # 비녀는 마을 대화가 건넨다
	var story := DialogueStory.new(GameState.flags)
	if story.flag("binyeo_given") and not story.flag("bark/doho_binyeo_aside"):
		_queue("bark/doho_binyeo_aside", hero_line("binyeo_aside"))


## 한 줄 띄우기 — 도호 머리 위 · 주모 목소리(도호 앞 어둠의 빈 자리) · 쓰러진 자리(달래).
func _say(level: Node, player: Node3D, line: Dictionary) -> Label3D:
	match String(line.who):
		"voice":
			var ahead := -player.global_transform.basis.z
			ahead.y = 0.0
			ahead = ahead.normalized() if ahead.length() > 0.01 else Vector3.FORWARD
			return _say_at(level, player.global_position + ahead * VOICE_AHEAD, String(line.text), VOICE_HEIGHT)
		"at":
			return _say_at(level, line.pos, String(line.text), DALLAE_HEIGHT)
	return Bark.say(player, String(line.text), GameState.class_def().bark_height)


## 몸 없는 목소리 — 빈 노드를 그 자리에 세우고 글이 걷히면 같이 치운다.
func _say_at(level: Node, at: Vector3, text: String, height: float) -> Label3D:
	var spot := Node3D.new()
	spot.name = "StoryVoice"
	level.add_child(spot)
	spot.global_position = at
	var label := Bark.say(spot, text, height)
	if label == null:
		spot.queue_free()
		return null
	spot.get_tree().create_timer(Bark.display_sec(label) + Bark.FADE_SEC + 0.2).timeout.connect(spot.queue_free)
	return label
