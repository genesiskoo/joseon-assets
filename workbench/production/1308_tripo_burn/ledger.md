# #1308 Tripo 소진 — 3D 장부 (modeling_bible §6)

**바이블 칸** = 인물 사람형 · 몬스터(네발 · 다지 · 날개 · 긴 몸 · 큰 덩치) · **서비스** = Tripo 웹(§4, D-114) · **면 수** = Polycount 12,000 · Triangle · 텍스처 2K 생성 → 반입 1,024 · **예산** = PD 11-14 「2판대로 시작」 · 원화 15몸 「전부 추천대로」 — 1,240 + 여유 145 (잔액 1,385 · 11-16 만료).

설정(생성마다 눈으로 확인): H3.1 · Ultra 켬 · AI Complete 끔 · 2K · Remove Lighting 켬 · PBR 끔 · Triangle · 12,000 · Private · Parts · 8K 끔. 브라우저 = ego 브라우저(PD 로그인).

| 시각 | 몸 | 입력 | 방식 | 작업 id | 차감 | 잔액 | 결과 · 판정 |
|---|---|---|---|---|---:|---:|---|
| 11-14 | plague_villager_b | `plague_villager_b/plague_villager_b_apose.png` | HD · 사진 한 장 | `4ae5a2a0-8cc6-40aa-ac02-3ba72ca421c8` | 40 | 1,385 → 1,345 | Triangle 11,649 · 정점 8,378 · 앞·옆 통과 |
| 11-14 | plague_villager_b 리깅 | — | Rig · Humanoid · Mixamo | 같음 | 20 | 1,305 → 1,285 | 65뼈 · 채택 |
| 11-14 | town_resident_f | `town_resident_f/town_resident_f_apose.png` | HD · 사진 한 장 | `ffdc345e-9930-46a0-a6a3-e3ff0e7a4789` | 40 | 1,345 → 1,305 | Triangle 11,568 · 정점 8,609 · 앞 통과 |
| 11-14 | town_resident_f 리깅 | — | Rig · Humanoid · Mixamo | 같음 | 20 | → 1,265 | 채택 |
| 11-14 | town_resident_m | `town_resident_m/town_resident_m_apose.png` | HD · 사진 한 장 | `d775db3c-9841-4820-8116-b85696119bc1` | 40 + 리깅 20 | → 1,165 | Triangle 11,632 · 정점 7,748 · 앞·옆 통과 · 리깅 채택 |
| 11-14 | cheongyeon | `cheongyeon/cheongyeon_apose.png` | HD · 사진 한 장 | `a85121a9-f72e-418d-a155-33e58c5b02dc` | 40 + 리깅 20 | → 1,105 | Triangle 11,170 · 정점 8,217 · 앞·옆 통과(땋은 머리 등 뒤) · 리깅 채택 |
| 11-14 | gaksi_gwisin | `gaksi_gwisin/gaksi_gwisin_apose.png` | HD · 사진 한 장 | `46192318-76d5-462d-81c5-223554c2dde9` | 40 + 리깅 20 | → 1,085 | Triangle 11,735 · 정점 7,927 · 소매 손목·팔 떨어짐(옛 덩어리 풀림) · 리깅 채택 |
| 11-14 | seokho | `seokho/` front · side_left · side_right_mirror(옆 좌우 뒤집음) · back | HD · 여러 방향(큐브 아이콘) | `6e74525e-03ef-4ae5-b5b1-b5c83ebd553f` | 40 | → 1,045 | Triangle 11,963 · 정점 7,338 · 앞·옆 통과 · 리깅 = 우리 네발 |
| 11-14 | seogyang | `seogyang/` 같은 네 칸 | HD · 여러 방향 | `525839bf-241b-4451-af2e-fe7a323fb561` | 40 | → 1,005 | Triangle 11,880 · 정점 7,377 · 통과 · 우리 네발 |
| 11-14 | boar_plague | `boar_plague/` 네 칸 | HD · 여러 방향 | `b1ddd618-24b0-43a2-8d9e-acdcf30a4c45` | 40 | → 965 | Triangle 11,396 · 정점 9,223 · 통과 · 우리 네발 |
| 11-14 | mukeun_geomi | `mukeun_geomi/` 네 칸 | HD · 여러 방향 | `dc5d0d70-9a31-4b7a-8b8b-caed03ac1870` | 40 | → 925 | Triangle 11,349 · 정점 9,810 · 다리 여덟 떨어짐 · 고치 등짐 · 우리 arachnid_rig |
| 11-14 | okjwi | `okjwi/` 네 칸 | HD · 여러 방향 | `b3e634fa-8af3-473e-97ce-d26cd91ac235` | 40 | → 885 | Triangle 11,611 · 정점 8,923 · 통과 · 우리 네발 |
| 11-14 | sangdu_neok | `sangdu_neok/` 네 칸 | HD · 여러 방향 | `9bcb7271-1747-456b-b5de-084908f20b29` | 40 + 리깅 20 | → 745 | Triangle 11,491 · 정점 10,657 · 얼굴 넷 · 상여 등짐 · Humanoid Mixamo 리깅 채택 |
| 11-14 | jeopdong | `jeopdong/` front · side · side_right_mirror (뒤 없음) | HD · 여러 방향 | `f4d8db06-b362-4fc4-a7b3-bd9d1257cc21` | 40 | → 805 | Triangle 11,037 · 정점 10,887 · 날개 편 몸 · 우리 wing_rig |
| 11-14 | nangtteorojimae | `nangtteorojimae/` front · side · side_right_mirror | HD · 여러 방향 | `56010d2e-65ad-4842-a440-d87078a18bbe` | 40 | → 765 | Triangle 11,569 · 정점 9,896 · 우리 wing_rig |
| 11-14 | gaetge | `gaetge/front.png` (옆 그림 겹침 피함) | HD · 사진 한 장 | `0273323a-8377-4a19-a79e-d61624474af2` | 40 | → 705 | Triangle 11,920 · 정점 8,215 · 집게·다리 떨어짐 |
| 11-14 | daeipbaem | `daeipbaem/side.png` | HD · 사진 한 장 | `17bead83-62b0-4fa1-9659-a97ac55b5373` | 40 | → 665 | Triangle 11,828 · 정점 7,800 · 긴 몸 |

## 동작 (Tripo 웹 Animate)

| 몸 | 붙인 것 | 종류 | 크레딧 |
|---|---|---|---:|
| cheongyeon | Shaman Dance Idle · Bell Ritual Dance · Ritual Spin Dance · Talisman Throw · Kendo Shomen Strike · Swordsmanship Diagonal Cut · Samurai Katana Lunge · Sword Strike Leap · Sleeve Whip Attack | 옛 AI 다시 걸기 | 0 |
| cheongyeon | 프리셋 cast_a_spell · slash · standing_relax (idle · walk · run · hit_to_body_02 · fall은 목록에서 눌리지 않음 — 무료라 반입 때 다시) | 프리셋 | 0 |
| cheongyeon | **Ritual Bell Shake**(방울 평타 · 2초) · **Gathering Spirits Prayer**(넋 거두기 · 2초) · **Ritual Bell Ceremony**(강신 들어가기 · 2초) · **Shamanic Stomp**(발구르기 · 2초) · **Shaman Standing Idle**(두 손 대기 · 4초) · **Downward Blade Strike**(작두 내려찍기 · 3초) | 새 AI 6 | 120 (665 → 545) |
| sangdu_neok | **Ghost Charging Forward**(돌진 · 3초) · **Ghost Slam**(두 주먹 내려찍기 · 2초) | 새 AI 2 | 40 (545 → 505) |

- 청연 동작 16 짝(Y4 #1232): 대기 = Shaman Dance Idle/standing_relax · 걷기·달리기·맞음·죽음 = 프리셋(반입 때) · 평타 = Ritual Bell Shake · 방울 소리 = Bell Ritual Dance · 주술 던지기 = Talisman Throw / cast_a_spell · 넋 거두기 = Gathering Spirits Prayer · 강신 들어가기 = Ritual Bell Ceremony · 강신 평타 = Kendo Shomen Strike / slash · 신칼 = Swordsmanship Diagonal Cut · 발구르기 = Shamanic Stomp · 작두 = Downward Blade Strike / Sword Strike Leap · 신칼 돌진 = Samurai Katana Lunge · 두 손 대기 = Shaman Standing Idle. 판정은 반입 뒤 영상(PD).

## 여유분 (계획 §2 「남으면 독나방 · 서책 좀벌레 · 역신 순」)

| 시각 | 몸 | 입력 | 방식 | 작업 id | 차감 | 잔액 | 결과 · 판정 |
|---|---|---|---|---|---:|---:|---|
| 11-14 | dongnabang | `dongnabang/` front · side_left · side_right_mirror | HD · 여러 방향 | `386aea4a-181b-41cc-9e0b-83cf05e2effa` | 40 | 505 → 465 | Triangle 11,445 · 정점 10,276 · 날개 V · 우리 wing_rig |
| 11-14 | seochaek_jombeolle | `seochaek_jombeolle/` front · side_left · side_right_mirror | HD · 여러 방향 | `3a56108a-c0b8-49fc-849d-ef673928685d` | 40 | → 425 | Triangle 11,281 · 정점 8,202 · 다리 여섯 떨어짐 |
| 11-14 | yeoksin_b | `yeoksin_b/` apose · side_left · side_right_mirror (D-120 넋 덩어리 B안 · PD 「추천대로」) | HD · 여러 방향 | `543bb40e-4db2-4aa8-a988-b8e8f7cfd2f8` | 40 + 리깅 20 | → 365 | Triangle 11,673 · 정점 10,762 · Humanoid Mixamo 리깅 |
| 11-14 | mongdal | `mongdal/mongdal_apose.png` (EA 여부 미정 · 몸만 남김) | HD · 사진 한 장 | `5438f74b-dca6-49a0-9d6e-4c5602b251fd` | 40 + 리깅 20 | → 305 | Triangle 11,554 · 정점 9,734 · Humanoid Mixamo 리깅 |
| 11-14 | 마을 집 셋 (#1081) | `1081_town_houses/concept/` 신당 · 점방 · 촌장댁 | HD · 사진 한 장 | 장부 = `1081_town_houses/ledger.md` | 120 | 265 → 145 | 10,442 · 10,557 · 11,299 |

| 몸 | 붙인 것 | 종류 | 크레딧 |
|---|---|---|---:|
| plague_villager_b | **plague_claw**(한 손씩 할퀴기 · 2초) · **plague_grab_bite**(두 손 잡아 물기 · 2초) | 새 AI 2 | 40 (305 → 265) |

- 11-14 저녁 잔액 **145** = 다시 뽑기 여유(계획 §2). 11-16 리셋 전 판정에서 다시 뽑기가 안 나오면 사라진다.

## 11-16 만료 전 소진 (PD 11-16 「둘 다 추천대로」 · 잔액 145)

| 몸 | 붙인 것 | 종류 | 크레딧 |
|---|---|---|---:|
| yeoksin_b | **Poisonous Breath Attack**(역병 숨 · 2초) · **Ghostly Arm Swing**(넋 덩어리 휘두르기 · 2초) · **Summoning Spirits**(불러내기 · 3초) | 새 AI 3 | 60 (145 → 85) |
| gaksi_gwisin | Sleeve Whip Attack · Ghost Bride Idle · Eerie Drifting Walk · Lunging Embrace · Eerie Lunge Motion · Sorrowful Ghost Drift | 옛 AI 다시 걸기 | 0 |
| mongdal | **Ghost Pounce and Rise**(내려 덮치기 · 2초) · **Ghost Strangling Hug**(끌어안아 조르기 · 2초) · **Limp Ghost Idle**(축 늘어진 대기 · 4초) | 새 AI 3 (각시 몫 40을 돌림) | 60 (85 → 25) |
| sangdu_neok | **Swaying Bell Ringer**(요령 흔들며 부르기 → 내지르기 · 3초) | 새 AI 1 | 20 (25 → 5) |

- 잔액 **5** = 소멸. AI 동작은 계정 목록에 남아 다른 몸에도 무료로 다시 걸 수 있다. 내보내기 · 손질 · 반입은 리셋 뒤 각 카드.

## 12-03 내보내기 (#1311 NPC P0 · 크레딧 0 · 잔액 23,205 그대로)

| 몸 | 붙인 프리셋(무료) | 내보내기 | 파일 | SHA-256 |
|---|---|---|---|---|
| town_resident_f | idle · walk · sit · standing_relax · dig | GLB · 2k · 뼈대 켬 · 동작 5 · stay in place | `town_resident_f/tripo_web_1311/town_resident_f_tripo_anim5.glb` | `138f5c0f57369830ed086071a410fd6ec2cdf339d12f264aef500258c3228a9f` |
| town_resident_m | 같음 | 같음 | `town_resident_m/tripo_web_1311/town_resident_m_tripo_anim5.glb` | `ec3693266c651832209cc2ffcffbad222305401905ff51a2799896f51cd265e3` |

- 둘 다 65뼈 `mixamorig:*` · 메시 1 · 동작 5(채널 195). 손질(albedo_ops shrink · matte) · 반입은 #1311 자리에서.
