from __future__ import annotations

GAME_TITLE = "전투"

START_STATE = {
    "player": {
        "name": "생존자",
        "hp": 50,
        "max_hp": 50,
        "level": 1,
        "xp": 0,
        "gun": "낡은 권총",

    },

    "location": "lobby",

    "inventory": [
        "낡은 권총",
        "구급상자",
        "권총 탄약"
    ],

    "flags": {},

    "affection": {},

    "battle": None,

    "journal": [
        "버려진 시설 안으로 들어왔다."
    ],

    "character_history": {},

    "turn": 0,
}

MAP = {
    "lobby": {
        "name": "폐허 로비",
        "description": "전등이 깜빡인다.",
        "exits": {
            "북": "hall",
            "남": "forest",
            "동": "square",
            "서": "storage",


        },
        "items": ["권총 탄약"],
        "characters": [],
    },

    "hall": {
        "name": "어두운 복도",
        "description": "핏자국이 이어져 있다.",
        "exits": {
            "남": "lobby",
            "북": "lab"
        },
        "items": ["구급상자"],
        "characters": [],
        "battle": "mutant",
    },

    "lab": {
        "name": "폐기된 실험실",
        "description": "실험체가 움직이고 있다.",
        "exits": {
            "남": "hall"
        },
        "items": [],
        "characters": [],
        "battle": "boss",
    },
   
    "square": {
        "name": "광장",
        "description": "무언가 움직이는것이 느껴진다",
        "exits": {
            "서": "lobby"
        },
        "items": [],
        "characters": [],
        "battle": "mutant3",
        },

    "storage": {
        "name": "창고",
        "description": "큰 그림자가 보인다",
        "exits": {
            "동": "lobby"
        },
        "items": [],
        "characters": [],
        "battle": "mutant2",
    },
    "forest": {
        "name": "실험 기지 뒤 어두운 숲",
        "description": "뭔가 있는 것 같다",
        "exits": {
            "북": "lobby"
        },
        "items": [],
        "characters": [],
        "battle": "mutant4",
    },
}

CHARACTERS = {}

LORE = {
    "낡은 권총": "오래됐지만 아직 쓸 수 있다.",
    "RPG": "매우 강력한 피해를 준다",
    "권총 탄약": "6발 들어 있다.",
    "구급상자": "체력을 회복한다.",
    "RPG 탄약": "1발이 있다",
}

PUZZLES = {}

ENEMIES = {

    "mutant": {
        "name": "돌연변이",
        "hp": 25,
        "attack": 5,
        "xp": 10,
        "weakness": "낡은 권총",
        "loot": ["권총 탄약", "RPG"],
    },

    "mutant2": {
        "name": "보안관 골렘",
        "hp": 50,
        "attack": 15,
        "xp": 30,
        "weakness": "수류탄",
        "loot": ["권총 탄약","RPG 탄약"],
    },

    "mutant3": {
        "name": "저글링",
        "hp": 20,
        "attack": 8,
        "xp": 8,
        "weakness": "낡은 권총",
        "loot": ["RPG 탄약"],
    },

    "mutant4": {
        "name": "질럿",
        "hp": 15,
        "attack": 18,
        "xp": 28,
        "weakness": "낡은 권총",
        "loot": ["RPG 탄약","수류탄"],
    },


    "boss": {
        "name": "실험체-X",
        "hp": 120,
        "attack": 15,
        "xp": 80,
        "weakness": "RPG",
        "loot": [],
    },
}