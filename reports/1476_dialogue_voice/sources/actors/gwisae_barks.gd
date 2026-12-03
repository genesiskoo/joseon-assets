extends RefCounted
## 귀새 전투 바크 (#1255 · guisae_character_v1 §5 — 글 정본) — 탈 바꿀 때 한 마디 · 기력 모자람 · 막 내림 · 생명 30% 아래 첫 번.
## 부르는 곳 = GwisaeArts(cycle · tick · _finale) — 순수 static, 상태는 여기 static 칸(한 판에 귀새 하나).
## 왜 따로 떼었나: GwisaeArts 는 기술 셈 950줄이다 — 말 규칙(쉼·차례·마을 무음)이 셈과 섞이면 둘 다 읽기 어렵다.
## 대안 = PlayerCombat 에 바크 칸(도호 판에도 칸이 생김 — 기각) · 대본 띠(싸움을 멈춤 — D-082 ⑥, 기각).
## 음성 = data/audio/bark_lines_777.json BARK_GWISAE_* (녹음 #994 전 audio:false — 글만 뜬다).

## 탈 셋 — 넷씩 돌려 쓴다(§5.1). 노장 넷째 「…」 = 무음 줄(글만 · 음성 장부에서 빠짐).
const MASK_LINES := {
	&"gaksi": ["쉿, 곱게 가라.", "눈 감아라.", "자거라.", "달이 진다."],
	&"yangban": ["에헴, 물렀거라.", "판을 벌이렷다.", "다들 덤비거라.", "구경들 하거라."],
	&"nojang": ["거둔다.", "다음.", "조용히.", "…"],
}
## 그 밖(§5.2) — 레벨업 「흠.」은 목소리 효과음 길(#1248)이라 여기 없다.
const SHORT := ["아직.", "때가 아니다."]
const FINALE := ["막 내린다.", "무대는 끝났다."]
const LOW_HP := "흠. 베였다."
## 쉼(초) — 탈 바크는 앞 탈 바크에서 이만큼 안이면 건너뜀 · 나머지는 같은 칸 다시 말하기까지.
const MASK_GAP := 8.0
const SHORT_GAP := 30.0
const FINALE_GAP := 20.0
const LOW_HP_GAP := 60.0
const LOW_HP_RATIO := 0.3

static var _last := {}        # 칸 → 마지막으로 말한 때(GameClock)
static var _turn := {}        # 칸 → 다음 줄 번호
static var _low := false      # 30% 아래에 있는 동안 참(다시 올라가야 또 말한다)
static var said: Array[String] = []   # 시험 읽기 — 실제로 띄운 줄
static var _wired: WeakRef = null     # cast_rejected 를 이은 PlayerCombat


## 탈을 바꿨다 (GwisaeArts.cycle) — 마을에선 말하지 않는다(§5.3).
static func on_stance(c: Object, stance: StringName) -> void:
	if not MASK_LINES.has(stance) or GameState.is_town():
		return
	_say(c, "mask", MASK_GAP, MASK_LINES[stance], String(stance))


## 매 틱 (GwisaeArts.tick) — 생명 30% 아래로 처음 떨어진 순간 · 기력 모자람 신호를 한 번 잇는다.
static func tick(c: Object) -> void:
	if c.has_signal("cast_rejected") and (_wired == null or _wired.get_ref() != c):
		_wired = weakref(c)
		c.connect("cast_rejected", _on_reject.bind(c))
	var ratio := float(c.hp) / maxf(1.0, float(c.max_hp))
	if ratio >= LOW_HP_RATIO or float(c.hp) <= 0.0:
		_low = false
		return
	if not _low:
		_low = true
		_say(c, "low", LOW_HP_GAP, [LOW_HP])


## 막 내림을 썼다 (GwisaeArts._finale) — 벨 적이 있을 때만.
static func on_finale(c: Object) -> void:
	_say(c, "finale", FINALE_GAP, FINALE)


static func _on_reject(_skill_id: String, reason: String, c: Object) -> void:
	if reason == "mp":
		_say(c, "short", SHORT_GAP, SHORT)


static func _say(c: Object, slot: String, gap: float, pool: Array, turn_key: String = "") -> void:
	var now := GameClock.now
	if _last.has(slot) and now - float(_last[slot]) < gap:
		return
	var p: Node3D = c.get("_player") as Node3D
	if p == null or not p.is_inside_tree() or Bark.current(p) != null:
		return
	var key := turn_key if turn_key != "" else slot
	var i := int(_turn.get(key, 0))
	var text := String(pool[i % pool.size()])
	if Bark.say(p, text, GameState.class_def().bark_height) == null:
		return
	_turn[key] = i + 1
	_last[slot] = now
	said.append(text)


## 새 판 · 시험 사이 — 칸을 비운다.
static func reset() -> void:
	_last.clear()
	_turn.clear()
	_low = false
	said.clear()
