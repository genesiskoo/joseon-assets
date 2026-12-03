extends Node3D
## #777 · 승인 #772: 기존 영감/촌장 몸 두 종을 색으로 나눠 주거 거리에 세운다. 사람 수 = StoryLine.villagers(6 → 칸마다 하나씩 줄어 3 · 엔딩에도 안 돌아온다, D-120).
## 주민은 서비스·클릭·충돌·내비 장애물 없이 기존 모델과 Bark만 쓴다. 가까운 한 사람이 한 걸음에 단계별 한 번만 말한다.
## 전용 주민 모델을 새로 생성하는 대안은 아트 선행을 늘리므로 기각. 실제 NPC 정의와 분리해 좌판·대화 호출에 섞이지 않는다.
## D-120 · #991: 칸 = StoryLine.villager_stage(가면 사다리 — 사람 수도 칸마다 하나씩 준다) · 글 = data/story_bark_lines.gd VILLAGER(#990).
## 갑돌(NPC 몸 — group npc, def.id gapdol)도 여기서 말한다: 연막은 아이보다 눈에 띄어야 해서 곁을 지나면 한 걸음에 여러 줄(StoryLine.gapdol_stage · GAPDOL 풀).

const FLAT := preload("res://core/flat.gd")
const AV := preload("res://actors/actor_visual.gd")
const MODELS := [preload("res://data/models/merchant_v2.tres"), preload("res://data/models/elder_v2.tres")]
const TINTS := [Color(0.74, 0.83, 0.80), Color(0.83, 0.73, 0.69), Color(0.70, 0.75, 0.86)]
const SPOTS := [Vector3(-10.4, 0, -4.4), Vector3(-14.2, 0, -7.2), Vector3(-14.2, 0, -0.7), Vector3(-11.3, 0, 4.4),
	Vector3(-14.2, 0, 8.4), Vector3(-8.5, 0, 11.6), Vector3(-11.1, 0, -8.6), Vector3(-10.9, 0, 8.5)]
const BEFORE := ["어이쿠, 도사 양반이 오셨네.", "옆 마을도 문 닫은 지 오래라던디…", "밤엔 문 꼭 걸어요. 바람 소리도 수상하니.", "장터 열리면 두부부터 사야지."]
const AFTER_HEUKRANG := ["굴 쪽이 잠잠해졌다더니, 장터에 장돌뱅이 하나 들어왔더군. 보따리에 별게 다 들었다던데.", "이제 좀 살겠구먼."]
const LINES := preload("res://data/story_bark_lines.gd")
const GAPDOL_ID := "gapdol"
const RADIUS := 3.0
const INTERVAL := 10.0

static var armed: bool = true

var _main: Node
var _people: Array[Node3D] = []
var _said: Dictionary = {}
var _next_at := 0.0


func configure(main: Node) -> void:
	_main = main


func _ready() -> void:
	add_to_group("town_residents")
	_refresh_people()
	_next_at = GameClock.now + 4.0


func _physics_process(_delta: float) -> void:
	if not armed:
		return
	_refresh_people()
	if GameClock.now < _next_at or not can_speak(_main):
		return
	var player := get_tree().get_first_node_in_group("player") as Node3D
	if player == null or Bark.current(player) != null:
		return
	if _gapdol_bark(player):
		return
	var index := nearest_index(player.global_position)
	if index < 0:
		return
	if _tale_bark(index):
		return
	var stage := StoryLine.villager_stage(GameState.flags)
	var key := "%s/%d" % [stage, index]
	if _said.has(key):
		return
	var line := line_for(stage, index)
	var read_sec := maxf(Bark.SEC, float(line.length()) * 0.06 + 1.2)
	if Bark.say(_people[index], line, MODELS[index % 2].target_height, read_sec) == null:
		return
	_said[key] = true
	_next_at = GameClock.now + INTERVAL


static func can_speak(main: Node) -> bool:
	if main == null or not is_instance_valid(main) or not main.is_inside_tree():
		return false
	var tree := main.get_tree()
	if tree.paused or not main._started or main._dying or main._traveling or main._travel_held or main.fade_alpha() > 0.02:
		return false
	var band := DialogueBand.find(tree)
	if band != null and band.is_open():
		return false
	for panel in tree.get_nodes_in_group("panel_ui"):
		# HUD도 PanelUi지만 항상 표시되는 하단 판이다. 실제로 여닫는 창만 한마디를 기다리게 한다.
		if panel is PanelUi and panel.closable_by_esc and panel.is_visible_in_tree():
			return false
	return true


## 칸 → 줄 풀. before = 옛 BEFORE 넷 그대로 · after_heukrang = 옛 AFTER_HEUKRANG 둘 다음에 새 줄(범인 찾기가 빗나간다).
static func pool_for(stage: String) -> Array:
	match stage:
		"before":
			return LINES.pick("call/villager_before", BEFORE)   # 귀새 판 = 불길한 것으로 수군댄다 (#1281)
		"after_heukrang":
			return LINES.pick("call/villager_after_heukrang", AFTER_HEUKRANG + LINES.VILLAGER["after_heukrang"])
		"ending":
			return LINES.pick("call/villager_ending", LINES.VILLAGER["ending"])
	return LINES.VILLAGER.get(stage, BEFORE)


static func line_for(stage: String, index: int) -> String:
	var pool := pool_for(stage)
	return String(pool[index % pool.size()])


## 갑돌 한 줄 — 곁(RADIUS)에 들면 칸 풀에서 차례로, 한 걸음에 풀 크기만큼(마을 걸음마다 시작 줄을 밀어 같은 줄만 반복하지 않는다). 말했으면 true.
func _gapdol_bark(player: Node3D) -> bool:
	var gapdol := gapdol_body()
	if gapdol == null or FLAT.dist(player.global_position, gapdol.global_position) > RADIUS or Bark.current(gapdol) != null:
		return false
	var pool: Array = LINES.GAPDOL[StoryLine.gapdol_stage(GameState.flags)]
	var n := int(_said.get(GAPDOL_ID, 0))
	if n >= pool.size():
		return false
	var line := String(pool[(GameState.town_visits + n) % pool.size()])
	var h: float = gapdol.def.height if "def" in gapdol and gapdol.def != null else 1.7
	var read_sec := maxf(Bark.SEC, float(line.length()) * 0.06 + 1.2)
	if Bark.say(gapdol, line, h, read_sec) == null:
		return false
	_said[GAPDOL_ID] = n + 1
	_next_at = GameClock.now + INTERVAL
	return true


## 옛이야기 소문 · 뒷말 한 줄 (D-136 · folktale_sidequests §1.1 ① · #1457) — 가까운 사람이 받기 전 소문(QuestDef.rumor_line) 또는 끝난 뒤 한 줄(after_line)을
## 한 걸음에 편마다 한 번. 소문이 실제로 뜨면 「들음」(Quest.hear) → 기록 창 흐린 줄 · 저장(quest_changed). 말했으면 true.
func _tale_bark(index: int) -> bool:
	var pick := Quest.town_tale_line(GameState.flags, _said)
	if pick.is_empty():
		return false
	var line := String(pick.line)
	var read_sec := maxf(Bark.SEC, float(line.length()) * 0.06 + 1.2)
	if Bark.say(_people[index], line, MODELS[index % 2].target_height, read_sec) == null:
		return false
	_said[String(pick.key)] = true
	_next_at = GameClock.now + INTERVAL
	if bool(pick.rumor) and Quest.hear(GameState.flags, String(pick.id)):
		EventBus.quest_changed.emit()
	return true


## 마을의 갑돌 몸 (없으면 null).
func gapdol_body() -> Node3D:
	for n in get_tree().get_nodes_in_group("npc"):
		if n is Node3D and not n.is_queued_for_deletion() and "def" in n and n.def != null and String(n.def.id) == GAPDOL_ID:
			return n
	return null


func nearest_index(at: Vector3) -> int:
	var best := -1
	var distance := RADIUS
	for i in _people.size():
		var d := FLAT.dist(at, _people[i].global_position)
		if d < distance:
			distance = d
			best = i
	return best


func people() -> Array[Node3D]:
	return _people.duplicate()


func _refresh_people() -> void:
	var wanted := StoryLine.villagers(GameState.flags)   # D-120 · #991 — 칸마다 하나씩 줄고 엔딩에도 안 돌아온다(옛 6 · 엔딩 8 갈음)
	while _people.size() < wanted:
		_add_person(_people.size())


func _add_person(index: int) -> void:
	var person := Node3D.new()
	person.name = "Resident%d" % (index + 1)
	add_child(person)
	var level := get_parent() as Level
	person.global_position = level.walkable_point(SPOTS[index]) if level != null else SPOTS[index]
	person.rotation.y = deg_to_rad(45.0 + float(index % 3) * 75.0)
	var visual := AV.new()
	visual.name = "Visual"
	visual.albedo_tint = TINTS[floori(index / 2.0) % TINTS.size()]
	visual.model = MODELS[index % 2]
	person.add_child(visual)
	visual.freeze_idle(0.35 + float(index % 3) * 0.4)
	_people.append(person)
