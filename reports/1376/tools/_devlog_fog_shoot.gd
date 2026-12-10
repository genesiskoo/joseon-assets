extends "res://tests/e2e/scenarios/_skill_stage_audit.gd"
## 개발일지 쇼츠 소재 촬영 (보드 #1500) — #1376 짙은 안개 전/후 세로 영상.
## 게임 저장소에 커밋하지 않는다: 촬영용 작업 트리(전 = dd462fc0f · 후 = 3675ba8cd)에만 복사해 쓰는 미추적 대본.
## 쓰는 법(작업 트리에서): godot --path . --write-movie <out>.avi --fixed-fps 60 --resolution 1080x1920 --position X,Y
##                         -- --e2e=_devlog_fog_shoot   (JOSEON_AUDIT_STAGE=grass|cave|day · JOSEON_AUDIT_ZOOM=배율)
## 전·후가 같은 대본·무대·시드·카메라를 쓴다. HUD는 끈다(세로 창에서 가로용 배치가 깨진다 · 개발일지 규칙 「개발 UI 끔」).
## MARK 줄 = 영상 자를 프레임 번호(그린 프레임 수 = Movie Maker 프레임).

const PRE_SEC := 1.5    # 안개 전 무리만 보이는 구간
const HOLD_SEC := 6.6   # 안개 6초 + 걷히는 꼬리


func timeout_sec() -> float:
	return 300.0


func run() -> void:
	_p = t.player()
	_pc = _p.combat
	_v5_on()
	var learned := {}
	for id in ALL_SKILLS:
		learned[id] = 1
	GameState.character.skills = learned
	_reload_skills()
	for st in _stages():
		if not await _enter(st):
			continue
		var hud := t.main.get_node_or_null("HUD")
		if hud != null:
			hud.set("visible", false)
		await _ready_case(14)
		t.camera().zoom_to(_zoom(), 0.0)
		var pack := await _pack(7)
		await t.wait_game(PRE_SEC)
		print("MARK %s pre frame=%d" % [st.name, Engine.get_frames_drawn()])
		var f := await _weather("fog", _c)
		print("MARK %s cast frame=%d ok=%s" % [st.name, Engine.get_frames_drawn(), str(f != null)])
		await t.wait_game(HOLD_SEC)
		print("MARK %s end frame=%d" % [st.name, Engine.get_frames_drawn()])
		AoeField.clear_all()
		for e in pack:
			if is_instance_valid(e):
				e.queue_free()
		await t.wait_game(0.5)
		if hud != null:
			hud.set("visible", true)
	await _clear_scene()
	_v5_off()
