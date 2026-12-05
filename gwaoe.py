#!/usr/bin/env python3
"""gwaoe(과외): ai-engineering-from-scratch(rohitg00, MIT)의 과외 모드(start-learning·find-your-level·learn)를
결정적 CLI로 옮긴 것. 튜터 에이전트(Codex·Claude Code)는 이 CLI로 진도·퀴즈·기록을 다루고, 설명만 한국어로 한다.

원본과 다른 점: 원본은 모델이 quiz.json(정답 포함)을 읽고 "정답을 먼저 말하지 말라"는 지시를 지킨다.
여기서는 CLI가 문제와 보기만 보여 주고, 채점할 때만 정답을 읽는다. 상태 파일에도 정답을 남기지 않는다.

  gwaoe.py catalog [--phase N]                    교과 과정 요약(강 수, 퀴즈 수, 시간)
  gwaoe.py placement                              배치고사 다음 라운드 보기
  gwaoe.py placement-answer A D                   이번 라운드 답 제출(영역 점수만 공개)
  gwaoe.py init --mission .. --goal .. --pace 5 [--entry N]   학습 계획 만들기
  gwaoe.py next                                   다음 강(파일 경로, 예상 시간, 퀴즈 유무)
  gwaoe.py warmup                                 지난 강 퀴즈에서 2문제 복습(점수 없음)
  gwaoe.py quiz [강 경로]                          이번 강 퀴즈 시작(첫 문제 표시)
  gwaoe.py answer B                               지금 문제 채점, 해설, 다음 문제. 끝나면 기록
  gwaoe.py note "한 줄"                           마지막 기록에 메모
  gwaoe.py status                                 계획 다시 그리기
환경 변수 GWAOE_REPO=원본 레포 경로(기본: 현재 폴더 위로 phases/ 를 찾음), 상태는 현재 폴더의 .gwaoe.json 과 학습계획.md.
"""
from __future__ import annotations
import argparse, datetime as dt, json, os, random, re, sys
from pathlib import Path

STATE, PLAN = Path(".gwaoe.json"), Path("학습계획.md")
LET = "ABCD"
PHASE_KO = ["개발 환경", "기초 수학", "머신러닝 기초", "딥러닝 핵심", "컴퓨터 비전", "자연어 처리", "음성·오디오", "트랜스포머 심화",
            "생성형 AI", "강화학습", "LLM 직접 만들기", "LLM 엔지니어링", "멀티모달 AI", "도구·프로토콜(MCP)", "에이전트 엔지니어링",
            "자율 시스템", "멀티 에이전트", "인프라·운영", "윤리·안전·정렬", "캡스톤 프로젝트"]

# 원본 find-your-level 의 10문항(한국어 번역). 정답은 아래 KEY 에만 있고 출력하지 않는다.
ROUNDS = [
 ("수학·통계", [("두 벡터 a=[1,2,3], b=[4,5,6]의 내적은?", ["32", "21", "15", "27"]),
              ("동전을 3번 던져 앞면이 정확히 2번 나올 확률은?", ["1/4", "1/2", "1/8", "3/8"])]),
 ("고전 머신러닝", [("음성 90%, 양성 10%인 분류 문제에서 모두 음성으로 예측하는 모델의 정확도는?", ["50%", "90%", "10%", "0%"]),
                ("랜덤 포레스트의 하이퍼파라미터는?", ["학습된 분할 임계값", "리프 노드 예측값", "트리 개수", "각 노드의 지니 불순도"])]),
 ("딥러닝", [("역전파에서 연쇄 법칙이 계산하는 것은?", ["학습 가능한 각 가중치에 대한 손실의 기울기", "현재 옵티마이저의 최적 학습률",
                                        "네트워크에 필요한 정확한 층 수", "학습 단계마다 쓰는 배치 크기"]),
           ("ResNet의 잔차 연결이 주로 해결하는 문제는?", ["작은 데이터셋에서의 낮은 일반화", "저장소에서 배치를 느리게 읽는 문제",
                                             "추론 때 큰 활성값 메모리", "아주 깊은 네트워크에서 약한 기울기 흐름"])]),
 ("자연어 처리·트랜스포머", [("트랜스포머의 어텐션은 무엇 사이를 계산하나?", ["픽셀과 레이블", "인코더와 디코더만", "쿼리, 키, 값", "임베딩과 위치만"]),
                    ("LLM 미세조정에서 LoRA의 주된 이점은?", ["모든 기본 파라미터를 새로 초기화해 다시 학습", "기본 가중치는 고정하고 저랭크 어댑터만 학습",
                                                "레이블 데이터가 필요 없어짐", "층을 복제해 적응 용량을 늘림"])]),
 ("응용 AI", [("RAG 시스템에서 LLM이 답을 만들기 전에 일어나는 일은?", ["관련 문서를 검색해 프롬프트에 넣는다", "질문마다 모델 전체를 다시 학습한다",
                                                  "사용자가 매번 문맥을 직접 고른다", "모델이 사전학습 파라미터만 검색한다"]),
            ("멀티 에이전트 시스템에서 조정자(오케스트레이터) 에이전트의 주된 목적은?", ["모든 전문 에이전트를 범용 모델 하나로 대체",
                                         "작업 배정, 메시지 전달, 다른 에이전트 조정", "모든 상호작용에서 토큰 사용량 최대화", "장애 대비 동일한 예비 모델 유지"])]),
]
KEY = ["A", "D", "B", "C", "A", "D", "C", "B", "A", "B"]
REVIEW_OF_AREA = {0: [1], 1: [2], 2: [3], 3: [5, 7], 4: [14]}


def die(msg, code=1):
    print(msg, file=sys.stderr); sys.exit(code)


def repo() -> Path:
    env = os.environ.get("GWAOE_REPO")
    if env:
        return Path(env).resolve()
    for d in [Path.cwd(), *Path.cwd().parents]:
        if (d / "phases").is_dir() and (d / "ROADMAP.md").is_file():
            return d
    die("원본 레포를 찾지 못했습니다. GWAOE_REPO=<ai-engineering-from-scratch 경로> 로 지정하세요.")


def catalog(r: Path):
    """강 목록은 phases/ 아래 docs/en.md 를 가진 폴더(원본 기준 542개). 제목은 README 표, 시간은 ROADMAP 에서."""
    readme, roadmap = (r / "README.md").read_text(encoding="utf-8"), (r / "ROADMAP.md").read_text(encoding="utf-8")
    titles = {m.group(2).strip("/"): m.group(1) for m in re.finditer(r"\[([^\]]+)\]\((phases/[^)]+?)/?\)", readme)}
    hours, minutes, cur = {}, {}, None
    for line in roadmap.splitlines():
        h = re.match(r"## Phase (\d+):.*\(~([\d,]+) hours\)", line)
        if h:
            cur = int(h.group(1)); hours[cur] = int(h.group(2).replace(",", "")); continue
        m = re.match(r"\|\s*(\d+)\s*\|.*\|\s*~(\d+)\s*min\s*\|", line)
        if m and cur is not None:
            minutes[(cur, int(m.group(1)))] = int(m.group(2))
    phases = []
    for pd in sorted(p for p in (r / "phases").iterdir() if p.is_dir() and re.match(r"\d\d-", p.name)):
        n = int(pd.name[:2]); lessons = []
        for en in sorted(pd.rglob("docs/en.md")):
            ld = en.parent.parent; rel = str(ld.relative_to(r))
            num = re.match(r"(\d+)", ld.name)
            lessons.append({"path": rel, "title": titles.get(rel, ld.name), "quiz": (ld / "quiz.json").is_file(),
                            "min": minutes.get((n, int(num.group(1)))) if num and ld.parent == pd else None})
        phases.append({"n": n, "dir": pd.name, "ko": PHASE_KO[n] if n < len(PHASE_KO) else pd.name, "hours": hours.get(n), "lessons": lessons})
    return phases


def load():
    return json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {}


def save(s):
    tmp = STATE.with_suffix(".tmp"); tmp.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8"); os.replace(tmp, STATE)
    if s.get("plan"):
        render(s)


def render(s):
    p, cat = s["plan"], {ph["n"]: ph for ph in catalog(repo())}
    rows = "\n".join(f"| {n} | {cat[n]['ko']} | {st} | {cat[n]['hours'] if st != 'Skip' else '--'} |" for n, st in sorted((int(k), v) for k, v in p["path"].items()))
    log = "\n".join(f"| {x['date']} | {x['lesson']} | {x['quiz']} | {x.get('note', '')} |" for x in s.get("log", []))
    rq = "\n".join(f"- {x['lesson']}: {x['why']}" for x in s.get("review", [])) or "(비어 있음)"
    PLAN.write_text(f"""# 나의 AI 엔지니어링 학습 계획
<!-- gwaoe 가 관리합니다. 직접 고치지 말고 gwaoe.py 를 쓰세요. 원본: https://github.com/rohitg00/ai-engineering-from-scratch -->

## 목표
{p['mission']}
만들고 싶은 것: {p['goal']}

## 배치
- 날짜: {p['date']}
- 점수: {p['score']}
- 시작 지점: Phase {p['entry']} {cat[p['entry']]['ko']}
- 속도: 주 {p['pace']}시간 → 약 {round(p['total_hours'] / max(p['pace'], 1))}주

## 경로 (Review·Do 합계 약 {p['total_hours']}시간, 그중 캡스톤 제외 약 {p['total_hours'] - (cat[19]['hours'] or 0 if p['path'].get('19') in ('Do', 'Review') else 0)}시간, ROADMAP 기준)
| Phase | 이름 | 상태 | 예상 시간 |
|---|---|---|---|
{rows}

## 진도 기록
| 날짜 | 강 | 퀴즈 | 메모 |
|---|---|---|---|
{log}

## 복습 목록
{rq}
""", encoding="utf-8")


def show_q(i, total, q, opts):
    print(f"[{i}/{total}] {q}")
    for k, o in enumerate(opts):
        print(f"  {LET[k]}) {o}")
    print("답은 글자 하나로: <A|B|C|D>")


# ---------- 명령 ----------
def cmd_catalog(a):
    cat = catalog(repo()); tot_l = tot_q = 0
    print("| Phase | 이름 | 강 | 퀴즈 | ROADMAP 시간 | 강별 분 합계 |\n|---|---|---|---|---|---|")
    for ph in cat:
        if a.phase is not None and ph["n"] != a.phase:
            continue
        ls = ph["lessons"]; q = sum(x["quiz"] for x in ls); mins = sum(x["min"] or 0 for x in ls)
        tot_l += len(ls); tot_q += q
        print(f"| {ph['n']} | {ph['ko']} | {len(ls)} | {q} | {ph['hours']} | {round(mins / 60, 1)}h |")
        if a.phase is not None:
            for x in ls:
                print(f"  - {x['path']}  {x['title']}  {('~' + str(x['min']) + '분') if x['min'] else ''}{'' if x['quiz'] else '  (퀴즈 없음)'}")
    if a.phase is None:
        hs = {ph["n"]: ph["hours"] or 0 for ph in cat}
        print(f"\n합계: {tot_l}강, 퀴즈 {tot_q}개, ROADMAP 시간 {sum(hs.values())}h (캡스톤 제외 {sum(v for k, v in hs.items() if k != 19)}h)")


def cmd_placement(a):
    s = load(); pl = s.setdefault("placement", {"answers": []}); r = len(pl["answers"])
    if r >= 5:
        return placement_result(s)
    area, qs = ROUNDS[r]
    print(f"배치고사 {r + 1}/5 라운드 - {area}")
    for j, (q, o) in enumerate(qs):
        print(); show_q(2 * r + j + 1, 10, q, o)
    print(f"\n두 답을 함께: gwaoe.py placement-answer <letter> <letter>")
    save(s)


def cmd_placement_answer(a):
    s = load(); pl = s.setdefault("placement", {"answers": []}); r = len(pl["answers"])
    if r >= 5:
        die("배치고사가 이미 끝났습니다. 다시 하려면 .gwaoe.json 의 placement 를 지우세요.")
    ans = [x.strip().upper()[:1] for x in a.letters]
    if len(ans) != 2 or any(x not in LET for x in ans):
        die("답은 A~D 두 개입니다.")
    pts = sum(ans[j] == KEY[2 * r + j] for j in range(2))
    pl["answers"].append({"area": ROUNDS[r][0], "given": ans, "points": pts})
    save(s)
    print(f"{ROUNDS[r][0]}: {pts}/2")  # 원본처럼 해설은 다섯 라운드가 끝난 뒤에만
    if r + 1 == 5:
        placement_result(s)
    else:
        print("다음 라운드: gwaoe.py placement")


def path_for(entry, area_pts=None):
    path = {}
    for n in range(20):
        path[str(n)] = "Skip" if n < entry or n == 0 else "Do"
    for i, pts in enumerate(area_pts or []):
        if pts == 1:
            for n in REVIEW_OF_AREA[i]:
                if path[str(n)] == "Skip" and n != 0:
                    path[str(n)] = "Review"
    return path


def placement_result(s):
    pl = s["placement"]; pts = [x["points"] for x in pl["answers"]]; total = sum(pts)
    entry = 1 if total <= 3 else 3 if total <= 5 else 7 if total <= 7 else 11 if total <= 9 else 14
    pl |= {"total": total, "entry": entry}
    save(s)
    print("\n".join(f"{x['area']}: {x['points']}/2" for x in pl["answers"]) + f"\n합계: {total}/10 → 시작 Phase {entry} {PHASE_KO[entry]}")
    print("\n해설:")
    k = 0
    for area, qs in ROUNDS:
        for q, o in qs:
            print(f"- Q{k + 1} 정답 {KEY[k]}) {o[LET.index(KEY[k])]}"); k += 1
    cat = {ph["n"]: ph for ph in catalog(repo())}
    path = path_for(entry, pts)
    print(f"\n경로 합계 약 {sum(cat[int(n)]['hours'] or 0 for n, st in path.items() if st != 'Skip')}시간. 계획 저장: gwaoe.py init --mission .. --goal .. --pace N")


def cmd_init(a):
    s = load()
    if s.get("plan") and not a.force:
        die(f"계획이 이미 있습니다({PLAN}). 이어서 하려면 next, 새로 하려면 --force(기존 기록은 .gwaoe-<날짜>.json 으로 보관).")
    if s.get("plan"):
        Path(f".gwaoe-{dt.date.today()}.json").write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
        s = {"placement": s.get("placement")} if a.entry is None else {}
    pl = s.get("placement") or {}
    if a.entry is not None:
        if not 0 <= a.entry <= 19:
            die("Phase 는 0~19 입니다.")
        entry, score, pts = a.entry, "self-selected", None
    elif "entry" in pl:
        entry, score, pts = pl["entry"], f"{pl['total']}/10 (" + ", ".join(f"{x['area']} {x['points']}" for x in pl["answers"]) + ")", [x["points"] for x in pl["answers"]]
    else:
        die("배치고사를 끝내거나(--placement) --entry N 으로 시작 지점을 고르세요.")
    path = path_for(entry, pts)
    cat = {ph["n"]: ph for ph in catalog(repo())}
    s["plan"] = {"mission": a.mission, "goal": a.goal, "pace": a.pace, "date": str(dt.date.today()), "score": score, "entry": entry, "path": path,
                 "total_hours": sum(cat[int(n)]["hours"] or 0 for n, st in path.items() if st != "Skip")}
    s.setdefault("log", []); s.setdefault("review", [])
    save(s)
    print(f"계획을 {PLAN} 에 썼습니다. 시작 Phase {entry} {PHASE_KO[entry]}, Review·Do 합계 약 {s['plan']['total_hours']}시간. 다음: gwaoe.py next")


def next_lesson(s):
    cat = catalog(repo()); done = {x["lesson"] for x in s.get("log", [])}
    if not s.get("plan"):
        return cat[1]["lessons"][0], cat[1]
    for ph in cat:
        if s["plan"]["path"].get(str(ph["n"])) in ("Do", "Review"):
            for x in ph["lessons"]:
                if x["path"] not in done:
                    return x, ph
    return None, None


def cmd_next(a):
    s = load(); x, ph = next_lesson(s)
    if not x:
        print("계획한 경로를 모두 마쳤습니다. 복습 목록을 하거나 init --force 로 경로를 넓히세요."); return
    r = repo()
    if not s.get("plan"):
        print("(계획 없이 Phase 1 첫 강으로 시작합니다. 계획은 placement → init)")
    print(json.dumps({"phase": f"{ph['n']} {ph['ko']}", "lesson": x["path"], "title": x["title"], "minutes": x["min"],
                      "text": str(r / x["path"] / "docs/en.md"), "code": [str(p) for p in sorted((r / x["path"] / "code").glob("*"))] if (r / x["path"] / "code").is_dir() else [],
                      "quiz": x["quiz"], "page": f"https://aiengineeringfromscratch.com/lesson?path={x['path'].removeprefix('phases/')}"}, ensure_ascii=False, indent=1))


def quiz_questions(lesson, stage):
    f = repo() / lesson / "quiz.json"
    if not f.is_file():
        return None
    d = json.loads(f.read_text(encoding="utf-8"))
    qs = d if isinstance(d, list) else d["questions"]  # 원본 392개 중 55개는 질문 배열만 있는 형식
    idx = [i for i, q in enumerate(qs) if q.get("stage") == stage] if stage else []
    return qs, idx or list(range(len(qs)))


def start_session(s, kind, lesson, idx):
    s["session"] = {"kind": kind, "lesson": lesson, "idx": idx, "pos": 0, "right": 0}  # 정답은 저장하지 않는다
    save(s); ask_current(s)


def ask_current(s):
    se = s["session"]; qs, _ = quiz_questions(se["lesson"], None)
    q = qs[se["idx"][se["pos"]]]
    show_q(se["pos"] + 1, len(se["idx"]), q["question"], q["options"])


def cmd_warmup(a):
    s = load(); prev = next((x["lesson"] for x in reversed(s.get("log", [])) if (repo() / x["lesson"] / "quiz.json").is_file()), None)
    if not prev:
        print("복습할 지난 강(퀴즈 있는 강)이 없습니다. 바로 수업으로."); return
    qs, idx = quiz_questions(prev, None)
    print(f"복습: {prev} (점수 없음)")
    start_session(s, "warmup", prev, random.sample(idx, min(2, len(idx))))


def cmd_quiz(a):
    s = load(); lesson = a.lesson or (next_lesson(s)[0] or {}).get("path")
    if not lesson:
        die("퀴즈를 낼 강이 없습니다.")
    got = quiz_questions(lesson.rstrip("/"), "post")
    if not got:
        print(f"{lesson} 에는 quiz.json 이 없습니다. 튜터가 이해 확인 질문 3개를 내고, 기록은: gwaoe.py record {lesson} --score 'n/3 (튜터 질문)'"); return
    start_session(s, "quiz", lesson.rstrip("/"), got[1])


def cmd_answer(a):
    s = load(); se = s.get("session")
    if not se:
        die("진행 중인 퀴즈가 없습니다(warmup 또는 quiz 로 시작).")
    g = a.letter.strip().upper()[:1]
    if g not in LET:
        die("답은 A~D 중 하나입니다.")
    qs, _ = quiz_questions(se["lesson"], None); q = qs[se["idx"][se["pos"]]]
    ok = LET.index(g) == q["correct"]; se["right"] += ok
    print(("정답" if ok else f"오답. 정답은 {LET[q['correct']]}) {q['options'][q['correct']]}") + f"\n해설: {q.get('explanation', '')}")
    se["pos"] += 1
    if se["pos"] < len(se["idx"]):
        save(s); print(); ask_current(s); return
    n, m = se["right"], len(se["idx"]); s.pop("session")
    if se["kind"] == "warmup":
        save(s); print(f"\n복습 끝: {n}/{m}" + ("  두 문제 모두 틀렸습니다. 지난 강을 다시 할지 학습자에게 물어보세요." if n == 0 else "")); return
    record(s, se["lesson"], f"{n}/{m}", n / m < 0.7)
    print(f"\n점수 {n}/{m} 를 기록했습니다." + (" 70% 미만이라 복습 목록에 넣었습니다." if n / m < 0.7 else ""))


def record(s, lesson, score, weak, why="퀴즈 70% 미만"):
    s.setdefault("log", []).append({"date": str(dt.date.today()), "lesson": lesson, "quiz": score})
    if weak:
        s.setdefault("review", []).append({"lesson": lesson, "why": why})
    if s.get("plan"):  # 그 Phase 의 마지막 강까지 끝났으면 Done
        done = {x["lesson"] for x in s["log"]}
        for ph in catalog(repo()):
            if lesson.startswith(f"phases/{ph['dir']}/") and all(x["path"] in done for x in ph["lessons"]):
                s["plan"]["path"][str(ph["n"])] = "Done"; print(f"Phase {ph['n']} 를 마쳤습니다. Phase 전체 점검을 권하세요.")
    save(s)


def cmd_record(a):
    s = load(); m = re.match(r"(\d+)\s*/\s*(\d+)", a.score)
    record(s, a.lesson.rstrip("/"), a.score, bool(m) and int(m.group(1)) / max(int(m.group(2)), 1) < 0.7)
    print("기록했습니다.")


def cmd_note(a):
    s = load()
    if not s.get("log"):
        die("기록이 없습니다.")
    s["log"][-1]["note"] = a.text; save(s); print("메모를 붙였습니다.")


def cmd_status(a):
    s = load()
    if not s.get("plan"):
        die("계획이 없습니다. placement → init")
    render(s); print(PLAN.read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("catalog"); c.add_argument("--phase", type=int)
    sp.add_parser("placement")
    pa = sp.add_parser("placement-answer"); pa.add_argument("letters", nargs="+")
    i = sp.add_parser("init"); i.add_argument("--mission", required=True); i.add_argument("--goal", default="아직 모름")
    i.add_argument("--pace", type=int, default=5); i.add_argument("--entry", type=int); i.add_argument("--force", action="store_true")
    sp.add_parser("next"); sp.add_parser("warmup"); sp.add_parser("status")
    q = sp.add_parser("quiz"); q.add_argument("lesson", nargs="?")
    an = sp.add_parser("answer"); an.add_argument("letter")
    r = sp.add_parser("record"); r.add_argument("lesson"); r.add_argument("--score", required=True)
    n = sp.add_parser("note"); n.add_argument("text")
    a = ap.parse_args()
    globals()["cmd_" + a.cmd.replace("-", "_")](a)


if __name__ == "__main__":
    main()

