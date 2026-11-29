#!/usr/bin/env bash
# 네이버 스포츠 경기 기록에서 여자농구(WKBL) 경기별 쿼터 점수를 읽는다.
# usage: bash tools/naver_quarters.sh <YYYY-MM-DD>
# 네이버 스포츠 웹 화면이 쓰는 일정 API(api-gw.sports.naver.com)를 부른다.
# 이 스크립트만 .claude/settings.json 허용 규칙으로 실행된다(사용자가 직접 넣음).
# 결과는 기사 한 곳 이상과 맞춰 본 뒤에만 카드에 쓴다.
set -euo pipefail
D="${1:?날짜(YYYY-MM-DD)를 넣어 줘}"
API="https://api-gw.sports.naver.com"
curl -s -m 30 \
  -H "Referer: https://m.sports.naver.com/" \
  -H "Origin: https://m.sports.naver.com" \
  "$API/schedule/games?fields=basic,score&upperCategoryId=basketball&categoryId=wkbl&fromDate=$D&toDate=$D&size=20" \
| python3 -c '
import json, sys
raw = sys.stdin.read()
if not raw.strip():
    print("응답 없음(연결이 끊겼거나 막힘)"); sys.exit(1)
d = json.loads(raw)
games = (d.get("result") or {}).get("games") or []
if not games:
    print("경기 없음 또는 형식 다름:", raw[:400]); sys.exit(1)
for g in games:
    pick = {k: v for k, v in g.items()
            if any(s in k.lower() for s in ("team", "score", "quarter", "period", "status", "gameid", "stadium"))}
    print(json.dumps(pick, ensure_ascii=False))
'
