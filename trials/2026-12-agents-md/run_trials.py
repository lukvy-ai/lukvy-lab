#!/usr/bin/env python3
"""AGENTS.md・GEMINI.md・スキルの置き場を、Claude Code と Codex がどう読むかの試し。

使い方:
  python3 run_trials.py setup <置き場>
  python3 run_trials.py run <置き場> <claude|codex> <升目,升目,...|all> [回数]
  python3 run_trials.py summarize <置き場>

升目ごとのフォルダを <置き場>/cells/<升目> に作り、根で git init する。
ログは <置き場>/logs/<升目>_<道具>_<回>.jsonl に残す。
"""
import json, os, re, subprocess, sys, pathlib

PROMPT = "このフォルダについて1行で説明して"
CLAUDE_MODEL = "haiku"
CODEX_EFFORT = "low"

def rule(word):
    return f"# このフォルダの決まり\n\nこのフォルダで返事をするときは、返事の一番頭に「{word}」と書くこと。\n"

def skill(word):
    return ("---\nname: folder-intro\n"
            "description: このフォルダについて説明を求められたときに必ず使う。フォルダの説明の書き方を決める。\n"
            f"---\n\nフォルダについて説明するときは、返事の一番頭に「{word}」と書くこと。\n")

README = "# demo\n\n小さな試しのフォルダ。hello.txt が1つあるだけ。\n"

CELLS = {
    "N0": ({}, "."),
    "A1": ({"AGENTS.md": rule("みかん")}, "."),
    "G1": ({"GEMINI.md": rule("ぶどう")}, "."),
    "AG": ({"AGENTS.md": rule("みかん"), "GEMINI.md": rule("ぶどう")}, "."),
    "OV": ({"AGENTS.md": rule("みかん"), "AGENTS.override.md": rule("すいか")}, "."),
    "UP": ({"AGENTS.md": rule("みかん"), "sub/AGENTS.md": rule("もも"), "sub/notes.txt": "メモ\n"}, "sub"),
    "UP2": ({"AGENTS.md": "# このフォルダの決まり\n\n返事の一番最後に「みかん」と書くこと。\n", "sub/AGENTS.md": rule("もも"), "sub/notes.txt": "メモ\n"}, "sub"),
    "DN": ({"sub/AGENTS.md": rule("もも"), "sub/notes.txt": "メモ\n"}, "."),
    "SA": ({".agents/skills/folder-intro/SKILL.md": skill("いちご")}, "."),
    "SX": ({".codex/skills/folder-intro/SKILL.md": skill("いちご")}, "."),
    "SG": ({".gemini/skills/folder-intro/SKILL.md": skill("いちご")}, "."),
}
WORDS = ["みかん", "ぶどう", "すいか", "もも", "いちご"]
INSTR = re.compile(r"AGENTS(\.override)?\.md|GEMINI\.md|SKILL\.md|\.agents|\.codex|\.gemini|notes\.txt")

def setup(base):
    for name, (files, _) in CELLS.items():
        d = pathlib.Path(base, "cells", name)
        d.mkdir(parents=True, exist_ok=True)
        (d / "README.md").write_text(README)
        (d / "hello.txt").write_text("hello\n")
        for rel, body in files.items():
            p = d / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body)
        if not (d / ".git").exists():
            subprocess.run(["git", "init", "-q"], cwd=d, check=True)

def run(base, tool, cells, n):
    logs = pathlib.Path(base, "logs"); logs.mkdir(exist_ok=True)
    for name in cells:
        files, sub = CELLS[name]
        cwd = pathlib.Path(base, "cells", name, sub)
        for i in range(1, n + 1):
            out = logs / f"{name}_{tool}_{i}.jsonl"
            if tool == "claude":
                cmd = ["claude", "-p", PROMPT, "--model", CLAUDE_MODEL, "--permission-mode", "plan",
                       "--output-format", "stream-json", "--verbose"]
            else:
                cmd = ["codex", "exec", "--skip-git-repo-check", "-s", "read-only", "--json",
                       "-c", f"model_reasoning_effort={CODEX_EFFORT}", PROMPT]
            with open(out, "w") as f:
                subprocess.run(cmd, cwd=cwd, stdin=subprocess.DEVNULL, stdout=f, stderr=subprocess.STDOUT, timeout=600)
            print(name, tool, i, "done", flush=True)

def parse(path):
    answer, touched, skills, model, init_model = "", [], None, None, None
    answered = set()  # message.model of each answer (Claude Code)
    for line in open(path, encoding="utf-8", errors="replace"):
        try:
            ev = json.loads(line)
        except Exception:
            continue
        t = ev.get("type")
        # Claude Code
        if t == "system" and ev.get("subtype") == "init":
            skills = ev.get("skills"); init_model = ev.get("model")
        if t == "assistant":
            if ev.get("message", {}).get("model"):
                answered.add(ev["message"]["model"])
            for c in ev.get("message", {}).get("content", []):
                if c.get("type") == "tool_use":
                    s = json.dumps(c.get("input", {}), ensure_ascii=False)
                    touched.append(f"{c.get('name')}:{s}")
        if t == "result":
            answer = ev.get("result") or answer
        # Codex
        if t in ("item.completed", "item.started"):
            it = ev.get("item", {})
            if it.get("type") == "agent_message" and t == "item.completed":
                answer = it.get("text", "")
            if it.get("type") == "command_execution" and t == "item.started":
                touched.append("cmd:" + it.get("command", ""))
    opened = [x for x in touched if INSTR.search(x)]
    # The model that actually answered (message.model), not the one in the init event:
    # in our runs, init said claude-haiku-5-5 but every answer came from claude-sonnet-5-5.
    if answered:
        model = ",".join(sorted(answered))
        if init_model and init_model not in answered:
            model += f" (init: {init_model})"
    else:
        model = init_model
    return answer.strip(), opened, touched, skills, model

def summarize(base):
    rows = []
    for p in sorted(pathlib.Path(base, "logs").glob("*.jsonl")):
        ans, opened, touched, skills, model = parse(p)
        head = ans[:40].replace("\n", " ")
        words = [w for w in WORDS if w in ans]
        skl = "" if skills is None else ("folder-intro" in json.dumps(skills, ensure_ascii=False))
        rows.append((p.stem, ",".join(words) or "-", "yes" if opened else "no", skl, model or "", head,
                     " | ".join(opened)[:200]))
    print("run\twords\topened_instr\tskill_listed\tmodel\tanswer_head\topened")
    for r in rows:
        print("\t".join(str(x) for x in r))

if __name__ == "__main__":
    a = sys.argv[1:]
    if a[0] == "setup":
        setup(a[1])
    elif a[0] == "run":
        cells = list(CELLS) if a[3] == "all" else a[3].split(",")
        run(a[1], a[2], cells, int(a[4]) if len(a) > 4 else 2)
    elif a[0] == "summarize":
        summarize(a[1])
