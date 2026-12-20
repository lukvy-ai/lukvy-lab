#!/usr/bin/env python3
"""保存した Gemini の答えを、元の正解の印で採点する。"""

import json
from pathlib import Path


DATA = Path(__file__).resolve().parent / "data"
CONDITIONS = (
    ("B", "台本なし・1行ずつ", 3),
    ("S", "台本あり・1行ずつ", 6),
    ("L", "台本あり・1つのファイル", 6),
)


def load_json(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def blind_hit(kana, locus):
    """ok が無い、または ok の部分を除いた答えに bad がある。"""
    ok = locus["ok"]
    if not any(word in kana for word in ok):
        return True
    remainder = kana
    for word in sorted(ok, key=len, reverse=True):
        remainder = remainder.replace(word, "\0")
    return any(word in remainder for word in locus["bad"])


def scripted_hit(answer, locus):
    """報告した語か聞こえた音を、正解の印の箇所と照らす。"""
    if not answer["misread"]:
        return False
    where, heard = answer["where"], answer["heard"]
    ok, bad = locus["ok"], locus["bad"]
    if any(word in field for word in ok + bad for field in (where, heard)):
        return True
    if not where or not any(where in word for word in ok):
        return False
    if len(where) >= 2:
        return True
    return bool(heard) and any(heard in word for word in bad)


def score_round(condition, run, positives, negatives, all_ids):
    filename = f"out_{condition}{run}.json"
    rows = load_json(filename)
    answers = {row["id"]: row for row in rows}
    if len(answers) != len(rows) or answers.keys() != all_ids:
        raise ValueError(f"{filename}: 行 ID に重複、欠落、または余分な ID があります")

    def detected(anon, loci):
        answer = answers[anon]
        if condition == "B":
            return any(blind_hit(answer["kana"], locus) for locus in loci)
        return any(scripted_hit(answer, locus) for locus in loci)

    # 台本ありで正しい取りに出た指摘は、場所を問わず空振りにする。
    caught = sum(detected(anon, loci) for anon, loci in positives.items())
    false_alarms = sum(
        detected(anon, loci) if condition == "B" else answers[anon]["misread"]
        for anon, loci in negatives.items()
    )
    return caught, false_alarms


def main():
    items = {item["id"]: item for item in load_json("items.json")["items"]}
    mapping = {row["anon"]: items[row["id"]] for row in load_json("mapping.json")}
    positives = {anon: item["loci"] for anon, item in mapping.items() if item["group"] == "P"}
    negatives = {
        anon: item["loci"] for anon, item in mapping.items() if item["group"] in {"NB", "NC"}
    }
    print("| 条件 | 1回目 | 2回目 | 3回目 | 4回目 | 5回目 | 6回目 | 捕まえた数 | 空振り |")
    print("| --- | --- | --- | --- | --- | --- | --- | --- | --- |")
    for condition, label, runs in CONDITIONS:
        scores = [
            score_round(condition, run, positives, negatives, mapping.keys())
            for run in range(1, runs + 1)
        ]
        caught, false_alarms = zip(*scores)
        per_run = [str(count) for count in caught] + ["—"] * (6 - runs)
        row = [
            label, *per_run,
            f"{sum(caught)}/{len(positives) * runs}",
            f"{sum(false_alarms)}/{len(negatives) * runs}",
        ]
        print("| " + " | ".join(row) + " |")


if __name__ == "__main__":
    main()
