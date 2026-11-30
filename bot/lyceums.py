from __future__ import annotations

from collections.abc import Iterable, Mapping
from typing import NamedTuple


LYCEUMS = {
    "undecided": {
        "title": {"ru": "Ещё не решил", "uz": "Hali qaror qilmadim"},
        "passing_scores": None,
    },
    "westminster": {
        "title": {"ru": "Westminster", "uz": "Westminster"},
        "passing_scores": {"ru": 142.7, "uz": 143.8},
    },
    "interhouse_tashkent": {
        "title": {"ru": "Interhouse Tashkent", "uz": "Interhouse Tashkent"},
        "passing_scores": {"ru": 139.5, "uz": 140.6},
    },
    "diplomacy": {
        "title": {"ru": "Diplomacy", "uz": "Diplomacy"},
        "passing_scores": {"ru": 136.2, "uz": 137.3},
    },
    "turin": {
        "title": {"ru": "Turin", "uz": "Turin"},
        "passing_scores": {"ru": 131.1, "uz": 132.2},
    },
    "gubkina": {
        "title": {"ru": "Gubkina", "uz": "Gubkina"},
        "passing_scores": {"ru": 108.0, "uz": 110.0},
    },
    "tatu": {
        "title": {"ru": "TATU", "uz": "TATU"},
        "passing_scores": {"ru": 108.0, "uz": 110.0},
    },
    "international_business": {
        "title": {
            "ru": "International Business (Narxoz)",
            "uz": "International Business (Narxoz)",
        },
        "passing_scores": {"ru": 115.0, "uz": 118.0},
    },
    "international_finance": {
        "title": {
            "ru": "International Finance (Narxoz)",
            "uz": "International Finance (Narxoz)",
        },
        "passing_scores": {"ru": 110.0, "uz": 112.0},
    },
}

DTM_POINTS = {"mathematics": 3.1, "english": 3.1, "iq": 1.1}


class DtmGoal(NamedTuple):
    lyceum: str
    language: str
    target: float
    remaining: float
    reached: bool


def get_lyceum_title(lyceum: str, language: str) -> str:
    selected = LYCEUMS.get(lyceum, LYCEUMS["undecided"])
    return selected["title"].get(language, selected["title"]["ru"])


def get_passing_score(lyceum: str, language: str) -> float | None:
    selected = LYCEUMS.get(lyceum, LYCEUMS["undecided"])
    passing_scores = selected["passing_scores"]
    return passing_scores.get(language) if passing_scores else None


def get_dtm_goal(score: float, lyceum: str, language: str) -> DtmGoal | None:
    target = get_passing_score(lyceum, language)
    if target is None:
        return None
    return DtmGoal(
        lyceum=get_lyceum_title(lyceum, language),
        language="UZB" if language == "uz" else "RUS",
        target=target,
        remaining=max(0.0, round(target - score, 1)),
        reached=score >= target,
    )


def calculate_dtm_score(answers: Iterable[Mapping[str, object]]) -> float:
    score = sum(
        DTM_POINTS.get(str(answer.get("subject")), 0.0)
        for answer in answers
        if answer.get("is_correct")
    )
    return round(score, 1)
