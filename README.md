# gwaoe (과외): ai-engineering-from-scratch 과외 모드 클론

> **AI가 만든 저장소입니다.** 코드(`gwaoe.py`), 튜터 스킬(`SKILL.md`), 이 문서는 AI 코딩 에이전트 Codex(Claude Opus 모델)가 [@jehyeonan](https://github.com/jehyeonan)의 요청으로 작성했습니다. 사람이 한 줄씩 검수한 코드가 아니니, 쓰다가 이상한 점은 이슈로 알려 주세요.

[rohitg00/ai-engineering-from-scratch](https://github.com/rohitg00/ai-engineering-from-scratch)(MIT)의 과외 모드를 옮긴 것이다. 원본은 `start-learning`·`find-your-level`·`learn` 스킬로 이루어져 있다. 결정은 CLI `gwaoe.py`(표준 라이브러리만 사용)가 하고, 설명은 한국어 튜터 스킬 `SKILL.md`가 맡는다. 강의 본문은 원본 레포를 그대로 읽는다.

## 사용

    git clone --depth 1 https://github.com/rohitg00/ai-engineering-from-scratch.git
    export GWAOE_REPO=$PWD/ai-engineering-from-scratch
    mkdir ~/my-ai-study && cd ~/my-ai-study
    python3 gwaoe.py placement            # 다섯 번: placement → placement-answer X Y
    python3 gwaoe.py init --mission "왜 배우는지" --goal "만들 것" --pace 5
    python3 gwaoe.py next                 # 다음 강 본문·코드 경로
    python3 gwaoe.py warmup / quiz / answer X / note "..." / status
    python3 gwaoe.py catalog [--phase 14]

## AI 에이전트 스킬로 설치

Codex나 Claude Code에서는 이 저장소를 스킬 폴더에 받으면 "과외 시작", "다음 강"으로 부를 수 있다. `GWAOE_REPO`는 위처럼 원본 레포 경로로 지정해 둔다.

    git clone https://github.com/jehyeonan/gwaoe.git ~/.codex/skills/gwaoe-tutor     # Codex
    git clone https://github.com/jehyeonan/gwaoe.git ~/.claude/skills/gwaoe-tutor    # Claude Code

필요한 것: Python 3.9 이상(표준 라이브러리만 사용), 원본 레포 클론.

## 원본과 다른 점

| 항목 | 원본 | gwaoe |
| --- | --- | --- |
| 진도·점수·기록 | 모델이 SKILL.md 지시대로 LEARNING.md를 직접 고침 | CLI가 계산하고 `.gwaoe.json`에 저장, `학습계획.md`는 거기서 다시 그림 |
| 정답 가리기 | 모델이 quiz.json(정답 포함)을 읽고 "먼저 말하지 말라"는 지시를 지킴 | CLI가 문제와 보기만 출력하고 채점 때만 정답을 읽음. 상태 파일에 정답 없음 |
| 배치고사 | 정답 파일을 라운드마다 읽으라는 지시 | 정답은 코드 안에만 있고, 라운드 점수만 공개하고 해설은 끝에 |
| quiz.json 형식 5가지 | 모델이 알아서 읽음 | 객체·배열 모두 처리 |
| 퀴즈 없는 150강 | 모든 문항으로 대체하라는 지시(파일이 없으면 해당 없음) | 튜터 질문 3개 + `record --score` |
| 시간 합계 | ROADMAP 합계(캡스톤 620시간 포함) | 같은 합계와 캡스톤 제외 합계를 함께 표시 |
| 언어 | 영어 본문을 모델이 번역 | 배치고사·계획·안내는 한국어, 본문은 튜터가 한국어로 풀이 |
| 빠진 것 | - | 경로 전용 튜터(learn-mcp 등), lesson-screen 브라우저 화면, 자격증·면접 모드 |

## 확인한 것

- `catalog`: 542강, 퀴즈 392개, ROADMAP 1,170시간(캡스톤 제외 550시간). README의 306시간은 Phase 0~12 합계와 같다.
- 끝까지 해 본 흐름(임시 폴더): 배치 9/10 → Phase 11 시작, 고전 ML 1/2 → Phase 2 Review(원본 규칙과 같음) → next → quiz 3문항 → 1/3 기록·복습 목록 등록 → note → warmup 2문항.
- 퀴즈를 푸는 동안 `.gwaoe.json`에서 `correct`를 검색하면 0건이다.
- 392개 quiz.json 모두 보기 4개, `correct`는 범위 안의 정수다.
- 실제 모델이 SKILL.md로 한 강을 가르치는 대화는 아직 시험하지 않았다.

## 라이선스

MIT. 원본 [rohitg00/ai-engineering-from-scratch](https://github.com/rohitg00/ai-engineering-from-scratch)(MIT, Copyright (c) 2026 Rohit Ghumare)의 과외 모드 흐름과 배치고사 10문항(한국어 번역)을 바탕으로 했다. 강의 본문과 퀴즈는 이 저장소에 들어 있지 않고 원본 레포에서 읽는다.

