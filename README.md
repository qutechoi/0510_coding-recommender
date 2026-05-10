# Today's Coding Recommendation Bot 🧑‍💻

오늘 무엇을 코딩할지 골라주는 작은 CLI 입니다.
A tiny CLI that picks **one** coding project for you to work on today.

- 30+ curated projects across **automation, web, ai, data, games, tooling**
- Difficulty filtering: `easy`, `medium`, `hard`
- Deterministic **daily** pick (same date → same recommendation), or a random one
- Pure standard library — no install dependencies

---

## Quick start / 빠른 시작

```bash
# clone & enter
git clone https://github.com/qutechoi/0510_coding-recommender.git
cd 0510_coding-recommender

# run directly with stdlib only (no install needed)
python3 -m coding_recommender today

# or install in editable mode for the `coding-recommender` command
pip install -e .
coding-recommender today
```

> Requires Python 3.8+.

---

## Commands / 명령어

```bash
# Today's pick (deterministic for the date)
python3 -m coding_recommender today

# Pick for a specific date
python3 -m coding_recommender today --date 2026-05-10

# Filter by category and/or difficulty
python3 -m coding_recommender today --category ai --difficulty medium

# Random pick (non-deterministic). Add --seed for reproducibility
python3 -m coding_recommender random
python3 -m coding_recommender random --seed 42

# Browse the catalog
python3 -m coding_recommender list
python3 -m coding_recommender list --category games

# Helpers
python3 -m coding_recommender categories
python3 -m coding_recommender difficulties
python3 -m coding_recommender count
```

### Example output / 예시 출력

```
$ python3 -m coding_recommender today --date 2026-05-10
Today's coding recommendation (2026-05-10):

Personal Finance Dashboard
  category   : data
  difficulty : medium
  est. hours : 10
  about      : Parse bank exports, categorize transactions, and chart monthly spend.
  [pandas, plotly, categorization]
```

---

## How the daily pick works / 매일 같은 추천이 나오는 이유

`today` derives the random seed from the date (`date.toordinal()`), so on any
given day the recommendation is **stable across machines** — you can only "skip"
today's pick by using `random` or filtering differently. Filters narrow the pool
*before* the deterministic choice, so changing filters produces a new pick.

`today`는 날짜에서 시드를 계산하므로, 같은 날 여러 번 실행해도 결과가 동일합니다.
필터(카테고리/난이도)를 바꾸면 새로운 추천이 나옵니다.

---

## Categories / 카테고리

| Category     | Examples                                                              |
| ------------ | --------------------------------------------------------------------- |
| `automation` | File organizer, GitHub issue triager, self-hosted cron dashboard      |
| `web`        | Portfolio site, URL shortener, real-time chat, Kanban                 |
| `ai`         | RAG over notes, voice→todos, MLP from scratch                         |
| `data`       | CSV cleanup, finance dashboard, streaming ETL                         |
| `games`      | Terminal Snake, Wordle clone, Pygame platformer, roguelike            |
| `tooling`    | Git hook linter, dotfiles bootstrap, password manager, language server |

---

## Development / 개발

```bash
# install dev extras
pip install -e '.[dev]'

# run tests
pytest -q
```

Project layout:

```
coding_recommender/
  __init__.py
  __main__.py     # python -m coding_recommender
  cli.py          # argparse interface
  recommender.py  # core picking + filtering logic
  data.py         # the curated catalog
tests/
  test_recommender.py
  test_cli.py
```

---

## License

MIT
