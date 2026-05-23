from __future__ import annotations

from typing import Literal

from .game_data import ENEMIES, LORE, MAP, PUZZLES
from .state import load_state, public_state, reset_state, save_state


Direction = Literal["북", "남", "동", "서"]
BattleAction = Literal["공격", "방어", "도구", "도망"]


def _room(state: dict) -> dict:
    return MAP[state["location"]]


def _append_journal(state: dict, text: str) -> None:
    if text and (not state["journal"] or state["journal"][-1] != text):
        state["journal"].append(text)


def _public_room(room: dict) -> dict:
    return {
        "name": room["name"],
        "description": room["description"],
        "exits": room.get("exits", {}),
        "puzzle": room.get("puzzle"),
    }


def _visible_puzzle(puzzle: dict | None) -> dict | None:
    if not puzzle:
        return None

    return {
        "name": puzzle["name"],
        "description": puzzle["description"],
    }


def _level_up_if_needed(state: dict) -> list[str]:
    logs = []

    player = state["player"]

    while player["xp"] >= player["level"] * 10:
        player["xp"] -= player["level"] * 10
        player["level"] += 1
        player["max_hp"] += 10
        player["hp"] = player["max_hp"]

        logs.append(
            f"{player['name']}의 레벨이 {player['level']}로 상승했다!"
        )

    return logs


def inspect_area() -> dict:
    state = load_state()

    room = _room(state)

    puzzle = None

    if room.get("puzzle"):
        puzzle = PUZZLES.get(room["puzzle"])

    return {
        "state": public_state(state),
        "room": _public_room(room),
        "visible_puzzle": _visible_puzzle(puzzle),
        "room_items": state.get(
            "world_items",
            {},
        ).get(
            state["location"],
            [],
        ),
    }


def reset_game() -> dict:
    state = reset_state()

    return {
        "message": "새 게임을 시작했다.",
        "state": public_state(state),
        "area": inspect_area(),
    }


def move(direction: Direction) -> dict:
    state = load_state()

    if state.get("battle"):
        return {
            "ok": False,
            "message": "전투 중에는 이동할 수 없다.",
            "state": public_state(state),
        }

    room = _room(state)

    exits = room.get("exits", {})

    if direction not in exits:
        return {
            "ok": False,
            "message": f"{direction}쪽 길이 없다.",
        }

    target = exits[direction]

    state["location"] = target
    state["turn"] += 1

    target_room = _room(state)

    enemy_id = target_room.get("battle")

    if (
        enemy_id
        and enemy_id not in state.get(
            "defeated_enemies",
            [],
        )
    ):
        enemy = ENEMIES[enemy_id]

        state["battle"] = {
            "enemy_id": enemy_id,
            "enemy_hp": enemy["hp"],
            "guarding": False,
        }

        _append_journal(
            state,
            f"{enemy['name']}가 나타났다.",
        )

    save_state(state)

    return {
        "ok": True,
        "message": f"{target_room['name']}으로 이동했다.",
        "area": inspect_area(),
    }


def take_item(item_name: str) -> dict:
    state = load_state()

    room = _room(state)

    world_items = state.setdefault(
        "world_items",
        {},
    )

    items = world_items.setdefault(
        state["location"],
        list(room.get("items", [])),
    )

    if item_name not in items:
        return {
            "ok": False,
            "message": f"{item_name}이 없다.",
        }

    items.remove(item_name)

    state["inventory"].append(item_name)

    state["turn"] += 1

    save_state(state)

    return {
        "ok": True,
        "message": f"{item_name} 획득!",
        "state": public_state(state),
    }


ITEM_DAMAGE = {
    "낡은 권총": 20,
    "RPG": 50,
    "수류탄": 40,
}


def use_item(item_name: str, target: str = "") -> dict:
    state = load_state()

    if item_name not in state["inventory"]:
        return {
            "ok": False,
            "message": f"{item_name}이 인벤토리에 없다.",
        }

    player = state["player"]

    if item_name == "구급상자":
        player["hp"] = min(
            player["max_hp"],
            player["hp"] + 40,
        )
        state["inventory"].remove(item_name)
        save_state(state)
        return {
            "ok": True,
            "message": "체력을 회복했다.",
            "state": public_state(state),
        }

    if item_name == "낡은 권총":
        if "권총 탄약" not in state["inventory"]:
            return {
                "ok": False,
                "message": "권총 탄약이 인벤토리에 없다.",
            }

        state["inventory"].remove("권총 탄약")
        save_state(state)

        if state.get("battle"):
            return battle_action("도구", item_name)

        return {
            "ok": True,
            "message": "낡은 권총을 사용했다.",
            "state": public_state(state),
        }

    if item_name == "RPG":
        if "RPG 탄약" not in state["inventory"]:
            return {
                "ok": False,
                "message": "RPG 탄약이 인벤토리에 없다.",
            }

        state["inventory"].remove("RPG 탄약")
        save_state(state)

        if state.get("battle"):
            return battle_action("도구", item_name)

        return {
            "ok": True,
            "message": "RPG를 사용했다.",
            "state": public_state(state),
        }

    if item_name == "수류탄":
        state["inventory"].remove("수류탄")
        save_state(state)

        if state.get("battle"):
            return battle_action("도구", item_name)

        return {
            "ok": True,
            "message": "수류탄을 던졌다.",
            "state": public_state(state),
        }

    if state.get("battle"):
        return battle_action("도구", item_name)

    return {
        "ok": True,
        "message": f"{item_name}을 사용했다.",
        "state": public_state(state),
    }
def present_enemy_choice() -> dict:
    state = load_state()

    battle = public_state(state).get("battle")

    if not battle:
        return {
            "ok": False,
            "message": "적이 없다.",
        }

    enemy_name = (
        battle.get("enemy_name")
        or battle.get("enemy_id")
        or "적"
    )

    return {
        "ok": True,
        "enemy": battle,
        "ui_event": {
            "type": "enemy_choice",

            "title": "적이 나타났다",
            "enemy": {
                "id": battle.get("enemy_id"),
                "name": enemy_name,
                "hp": battle.get("enemy_hp"),
                "attack": battle.get("enemy_attack"),
                "guarding": battle.get("guarding", False),
            },
            "choices": [
                {
                    "label": "싸운다",
                    "text": "공격한다",
                },
                {
                    "label": "도망친다",
                    "text": "도망친다",
                },
            ],
        },
    }




ITEM_DAMAGE = {
    "낡은 권총": 20,
    "RPG": 50,
}


def battle_action(
    action: BattleAction,
    item_name: str = "",
) -> dict:
    state = load_state()

    battle = state.get("battle")

    if not battle:
        return {
            "ok": False,
            "message": "전투 중이 아니다.",
        }

    player = state["player"]

    enemy = ENEMIES[battle["enemy_id"]]

    logs = []

    enemy_defeated = False

    if action == "공격":
        damage = round(700 * player["level"] * 0.5)

        battle["enemy_hp"] -= damage

        logs.append(
            f"{enemy['name']}에게 {damage} 피해!"
        )

    elif action == "방어":
        battle["guarding"] = True

        logs.append("방어 자세!")

    elif action == "도구":
        if item_name == enemy["weakness"]:
            damage = ITEM_DAMAGE.get(item_name, 20)

            battle["enemy_hp"] -= damage

            logs.append(
                f"{item_name} 약점 공격! {damage} 피해!"
            )

    elif action == "도망":
        state["battle"] = None
        state["location"] = "lobby"

        save_state(state)

        return {
            "ok": True,
            "message": "도망쳤다.",
            "state": public_state(state),
        }

    if battle["enemy_hp"] <= 0:
        enemy_defeated = True

        state["battle"] = None

        player["xp"] += enemy["xp"]

        state.setdefault(
            "defeated_enemies",
            [],
        ).append(
            battle["enemy_id"]
        )

        logs.append(
            f"{enemy['name']} 처치!"
        )

        # 루트 아이템 획득
        loot = enemy.get("loot", [])
        for item in loot:
            state["inventory"].append(item)
            logs.append(f"{item} 획득!")

        logs.extend(
            _level_up_if_needed(state)
        )

    else:
        damage = enemy["attack"]

        if battle.get("guarding"):
            damage = max(
                1,
                damage // 2,
            )

            battle["guarding"] = False

        player["hp"] -= damage

        logs.append(
            f"{enemy['name']}의 공격! {damage} 피해!"
        )

    save_state(state)

    return {
        "ok": True,
        "logs": logs,
        "enemy_defeated": enemy_defeated,
        "state": public_state(state),
    }


def examine(target: str) -> dict:
    state = load_state()

    room = _room(state)

    if target in {
        "방",
        "주변",
        room["name"],
    }:
        return {
            "ok": True,
            "target": room["name"],
            "lore": room["description"],
        }

    for key, text in LORE.items():
        if key in target or target in key:
            return {
                "ok": True,
                "target": key,
                "lore": text,
            }

    return {
        "ok": False,
        "message": "특별한 건 없다.",
    }


def add_journal(note: str) -> dict:
    state = load_state()

    _append_journal(
        state,
        note,
    )

    save_state(state)

    return {
        "ok": True,
        "journal": state["journal"][-8:],
    }


TOOLS = [
    inspect_area,
    reset_game,
    move,
    take_item,
    use_item,
    present_enemy_choice,
    battle_action,
    examine,
]
