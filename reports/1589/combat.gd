extends E2eScenario

func timeout_sec() -> float:
	return 180.0

func run() -> void:
	await t.close_all()
	GameState.run_seed = 1
	t.main.load_area(&"hyeongung", 1, Level.SpawnHint.DEFAULT)
	await t.frames(8)
	var p = t.player()
	p.combat.invuln_left = 300.0
	var at := Vector3(32.5, 0.0, 57.5)
	await t.stand_at(at)
	var shade: Enemy = await t.spawn_enemy("res://data/enemies/gungnyeo_neok.tres", at + Vector3(-2.5,0,0), 9, {"state":Enemy.State.CHASE})
	t.check(shade._visual.is_model_loaded() and shade._visual.weapon_node() == null, "궁녀 소복 표시와 빈손")
	var wind: bool = await t.until_game(func(): return shade.state == Enemy.State.WINDUP, 6.0)
	t.check(wind and t.flat_dist(p.global_position,shade.global_position)<1.7,"궁녀의 넋 접근과 공격 예고")
	var swung: bool = await t.until_game(func(): return shade._cooldown > 0.0, 3.0)
	print("GHOST ",wind," ",swung," ",shade.attack_shares()," ",shade.shown_name())
	t.check(swung and shade.def.attack_element == &"cold" and shade.shown_name() == "궁녀의 넋", "냉기 공격과 이름")
	shade.queue_free()
	await t.frames(3)
	AoeField.clear_all()
	await t.stand_at(at)
	var guard: Enemy = await t.spawn_enemy("res://data/enemies/neungjigi.tres",at+Vector3(1.1,0,0),9,{"state":Enemy.State.CHASE})
	var spear: Node3D = guard._visual.weapon_node()
	t.check(guard._visual.is_model_loaded() and spear != null and spear.is_visible_in_tree() and guard.shown_name() == "역병 든 능지기", "능지기 창과 이름")
	var melee: bool = await t.until_game(func(): return guard.state==Enemy.State.WINDUP and not guard.strike_mod.has("cast"), 4.0)
	await t.frames(2)
	var clip: String = guard._visual._anim.current_animation
	print("GUARD ",guard.shown_name()," ",guard.attack_shares()," ",melee," ",clip)
	t.check(melee and "attack_spear" in clip, "능지기 첫 찌르기 동작")
	var armed: bool = await t.until_game(func(): return guard.state==Enemy.State.WINDUP and guard.strike_mod.has("cast"),6.0)
	t.check(armed and guard._fan != null and t.near(guard._fan.radius,1.4), "둘째 공격 원 예고")
	var cast: bool = await t.until_game(func(): return AoeField.count(&"spew") > 0,3.0)
	print("SPEW ",armed," ",cast," ",AoeField.count(&"spew"))
	t.check(cast and t.near(AoeField.live(&"spew")[0].sec,3.0), "3초 살 웅덩이")
