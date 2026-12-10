# 유지할 기능

올린 뒤에도 그대로여야 한다. 예시는 `base/fixtures/bakerydemo.json`의 실제 데이터다.

| 기능 | 이렇게 확인한다 |
|---|---|
| 메뉴 | 홈에서 Breads · Blog · Locations · Contact Us · Gallery · About으로 간다. 좁은 화면에서 ☰를 누르면 메뉴가 열린다 |
| 블로그 순서 | 목록이 날짜 내림차순이다: The Great Icelandic Baking Show(3/21) → Desserts with Benefits(2/24) → Bread and Circuses(2/14) → The Joy of (Baking) Soda(2/8) → The Greatest Thing Since Sliced Bread(2/2) → Tracking Wild Yeast(1/12) |
| 블로그 태그 | `yeast`를 누르면 Tracking Wild Yeast · Bread and Circuses · The Joy of (Baking) Soda 3편만 남는다 |
| 빵 | Anadama는 원산지 United States (New England), 종류 Yeast bread. Anpan은 Japan, Sweet bun. 목록과 상세 둘 다 보인다 |
| 매장 | 상세에 영업시간 표(예: 월 08:00-18:00)가 나오고 "currently open" 또는 "currently closed" 문구가 맞게 뜬다 |
| 검색 | `circus`를 검색하면 Bread and Circuses가 나온다. 빵 · 매장도 검색된다 |
| 문의 | Contact Us에서 이름 · 이메일 · 목적 · 내용을 채워 보내면 감사 화면이 뜬다 |
| 외부 API | `/api/v2/pages/` 응답의 항목 이름과 값이 올리기 전과 같다 |
| 데이터 | 페이지(31개) · 이미지(37개)가 그대로다. 주소(`/home/breads/anpan/` 등)도 그대로다 |
