# 판단 기록

테스트(TC)를 통과하지 못한 것에 대한 의견과 결정을 까닭과 함께 적는다. 형식: `날짜 · 테스트 · 결정 — 까닭` 한 줄 아래에 자세한 내용을 붙인다.

- 2026-12-10 · `test_k6_search` · `bread` 검색 결과에서 Bagel이 빠진 차이를 받아들이고 기대값을 고친다 — Wagtail 버전 업데이트(2.16.3 → 8.1)로 동작이 달라졌다. 우리 앱 코드 때문이 아니다.
  - **무엇이 달랐나**: 새 판(`.venv312`: Wagtail 8.1.1 · Django 6.0.11 · Python 3.12)에서 9개 중 8개가 통과하고 이 테스트만 실패했다. 검색어 `bread`의 결과가 원본은 6개(Bagel · Black bread · Bread and Circuses · The Great Icelandic Baking Show · The Joy of (Baking) Soda · The Greatest Thing Since Sliced Bread), 새 판은 Bagel만 빠진 5개다. 순서와 나머지 글자는 같다. 같은 검색어의 2쪽 요청(`bread (2쪽)`)도 같은 차이다. `circus` · `circuses` · `Anadama` · `Reykjavik` · 결과 없음 · 빈 검색어는 같다.
  - **까닭**: Bagel에는 `bread`라는 말이 없다. 제목은 `Bagel`, 본문은 비어 있고(`[]`), 소개와 검색 설명에도 없다(`base/fixtures/bakerydemo.json` 페이지 39). 그런데 원본의 검색 색인에는 이미지 39번(`Rye Bread`, content_type 2)이 있고 Bagel의 페이지 번호도 39번이다. 2.16.3은 걸린 항목의 번호만 모아 페이지를 골라(`sqlite.py:471`, `:476`) 이미지 39번이 Bagel을 끌어왔다. 8.1은 종류를 먼저 거른다(`modelsearch … sqlite.py:526`, `:533-541`). 즉 원본이 번호를 잘못 연결해 나온 결과였고, 새 판은 그 오류가 없다.
  - **확인한 것**: 원본 출력에서 뽑은 기대값은 원본(`legacy-start` + `.venv`)에서 9개 모두 통과했다. 새 판의 출력에서 Bagel 줄만 뺀 기대값 제안본이 새 판의 출력과 정확히 같다(다른 차이가 없다). 앱 코드에서 검색 로직은 바꾸지 않았다(`search/views.py`는 `Query` · `Page`의 가져오기 위치만 바꿈).
  - **받아들이지 않은 선택**: 앱 코드로 Bagel을 다시 끼워 넣는 것(검색을 일부러 틀리게 만드는 코드이고, 테스트를 속이는 코드다). 실패한 채로 두는 것(이 차이는 설명되는 차이라서 의미가 없다).
  - **기대값에서 바꿀 곳**: `tests/expected/k6_search.json`의 `bread`와 `bread (2쪽)` 두 항목. `results`에서 `Bread Bagel` 줄, `page_text`에서 `Bread Bagel` 글자를 뺀다. 그리고 `upgrade_changes`에 이 까닭을 한 줄 적는다.
  - **제안본을 수정하기로 한 결정**: 사용자가 기대값을 제안본(`k6_search.proposed.json`: Bagel 줄 제거 + `upgrade_changes` 한 줄)대로 수정하라고 지시했다(2026-12-10). 수정 전 기대값은 `k6_search.original.json`으로 백업해 되돌릴 수 있게 한다. 수정한 사실은 `tests/expected/_source.md`에도 한 줄 남긴다.
  - **상태**: 사용자가 직접 수정했다(2026-12-10). 제안본(`k6_search.proposed.json`)대로 `k6_search.json`을 고쳤고, 새 판에서 `manage.py test`가 9개 모두 통과한다(`Ran 9 tests … OK`). 수정 전 기대값은 임시 폴더의 `k6_search.original.json`에 백업했다.
  - **확인하지 못한 것**: Wagtail이 이 줄을 일부러 오류를 고치려고 넣은 것인지(변경 기록은 찾지 못했다), 어느 판에서 들어갔는지. 코드 차이를 읽어서 안 것이다.
