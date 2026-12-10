# 기대값의 출처

- 이 폴더의 JSON은 **원본이 실제로 낸 출력**이다: legacy-start(64a1021, 2022-04-11) + .venv — Python 3.10.22, Wagtail 2.16.3, Django 4.0.10
- 앱 코드는 태그 `legacy-start`와 같다(`git diff legacy-start -- bakerydemo`가 비어 있음).
- 예제 데이터는 `load_initial_data`(원본 서버와 같은 명령)로 넣었고, 매장의 「지금」은 2022-04-11 월요일 10:00으로 고정했다(`tests/support.py`).
- 같은 추출 함수(`tests/support.py`의 `Collector`)를 원본에 한 번 돌려 만들었다. 그 뒤로 고치지 않는다(CLAUDE.md 「폴더」).
- 각 파일의 `bugs`는 원본의 버그로 보이는 동작이다. 버그도 그대로 지킨다. `notes`는 알아 둘 점이다.
- 새 판에서 이 값과 달라지면 테스트가 실패한다. 기대값을 고치지 말고 앱 코드를 본다.

## 바뀐 기대값

- `k6_search.json`은 2026-12-10에 사용자 결정으로 고쳤다. Wagtail 버전 업데이트(2.16.3 → 8.1)로 `bread` 검색에서 Bagel이 빠지는 차이를 받아들였다. 까닭과 근거는 `notes/decisions.md`. 수정 전 파일은 별도로 백업했다.
