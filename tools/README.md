# 자동 작업 도구

- `post.sh <대상일> <종목> <장수> <저장소 경로>`: `대상일/종목/` 폴더의 이미지와 `caption_threads.txt`, `caption_instagram.txt`로 스레드 → 인스타 순서로 여러 장 게시물을 올린다. 토큰은 쓰지 않는다. 클라우드 환경의 네트워크 비밀 정보에 저장된 토큰을 프록시가 요청 헤더에 넣는다. 게시 전 중복 확인은 이 스크립트 밖에서 한다.
- `make_cards_example_2026-11-09.py <출력 폴더>`: 11월 9일 여자농구(우리은행 57-51 KB스타즈) 카드 4장을 RULES.md 3장 규칙대로 그린 예시. 매일 문구와 팀, 엠블럼만 바꿔서 쓴다. 스킬 파일은 클라우드 세션의 계정 스킬 폴더에서 읽는다.
- `make_day_cards.py <출력 폴더> <설정 json>`: 한 경기 결과 카드 4장(표지·결과·경기 흐름·마무리)을 설정 json으로 그린다. 예시 스크립트의 틀을 그대로 쓴 판이다. 설정 형식은 파일 맨 위 설명에 있다.
- `make_standings_card.py <설정 json> <출력 png>`: 라운드가 끝난 날 결과 세트에 넣는 순위표 카드 1장을 그린다(RULES.md 3-10). 설정 json 형식은 파일 맨 위 설명에 있다.
- `make_award_card.py <설정 json> <출력 png>`: 라운드 MVP(농구는 MVP·MIP) 카드 1장을 그린다(RULES.md 3-12). 결과 세트 마지막 페이지에 넣는다. 설정 json 형식은 파일 맨 위 설명에 있다.
- `naver_quarters.sh <YYYY-MM-DD>`: 네이버 스포츠 경기 기록에서 여자농구 쿼터 점수를 읽는다. `.claude/settings.json` 허용 규칙이 있어야 실행된다. 읽은 값은 기사와 맞춰 본 뒤에만 쓴다(시험 중).

- `sk.py`: 스킬 자산(폰트·엠블럼·캐릭터·배경) 위치를 찾는다. 스킬 폴더가 `/root/.claude/plugins/synced/...` 로 옮겨져도 `~/.cache/cardnews-sk`에 링크를 만들어 `f"{SK}/<스킬>/assets/..."` 형식을 그대로 쓸 수 있게 한다. 그리기 도구들이 `from sk import SK`로 쓴다.
- `make_feature_cards.py <출력 폴더> <설정 json>`: 경기 결과가 아닌 특집 카드(올스타 등)를 그린다. 표지 + 본문 여러 장 + 마무리. 설정 예는 `features/2026-12-22_allstar.json`.
