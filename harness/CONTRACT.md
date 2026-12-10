# 검증 기준 — bakerydemo를 Wagtail 8.1 · Django 6 · Python 3.12로 올린다

- 검증 기준 = 올리기 전에 정해 두는 것: 무엇을 지키고, 언제 「됐다」고 보고, 어디까지 고치는가.
- 요청: `notes/request.md` · 지킬 기능: `notes/keep.md` · 문제와 완료 상태: `notes/problems.md` · 차이 분석: `notes/gap.md`
- 테스트가 「맞다」고 볼 값은 **2022년 원본이 실제로 낸 출력**(`tests/expected/`)이다. 업무 규칙으로 계산한 값이 아니다. 원본 코드를 고치기 전에 뽑은 출력만 기대값이고, 고친 코드의 출력으로 만들거나 바꾸지 않는다.

| 이 문서의 절 | 채우는 때 | 채우는 사람 |
|---|---|---|
| 목표 · 유지할 기능 · 완료 기준 · 변경 범위 | 올리기 전 | 이 문서(사람이 읽고 확인) |
| 변경 범위의 「확정한 바꿀 파일」 | 원인 분석 뒤 | `analyze-cause` 스킬 → `notes/analysis.md` |

## 목표

| 항목 | 지금(원본) | 목표 |
|---|---|---|
| Wagtail | 2.16.3 | 8.1 |
| Django | 4.0.10 | 6.0.x |
| Python | 3.10 | 3.12 |

- 목표 판으로 한 번에 올린다(중간 판을 거치지 않는다 — CLAUDE.md 「공통 규칙」).
- 근거: 설치된 `.venv`의 `Django-4.0.10.dist-info` · `wagtail-2.16.3.dist-info`, `.venv/.lab-complete`의 「Python 3.10.22」, 목표는 `notes/request.md`.

## 유지할 기능

올린 뒤에도 그대로여야 한다. 기능의 말과 확인 화면은 `notes/keep.md`가 정한다(여기에 다시 적지 않는다). 기대값 파일은 아직 없다.

| 번호 | 기능 | 기대값(원본 출력) | 상태 |
|---|---|---|---|
| K1 | 메뉴: 홈과 위 메뉴, 좁은 화면의 ☰ | `tests/expected/` | 아직 뽑지 않음 |
| K2 | 블로그 글 목록의 순서 | `tests/expected/` | 아직 뽑지 않음 |
| K3 | 블로그 태그를 누르면 그 태그의 글만 남는다 | `tests/expected/` | 아직 뽑지 않음 |
| K4 | 빵의 원산지와 종류 | `tests/expected/` | 아직 뽑지 않음 |
| K5 | 매장의 영업시간과 영업 상태 문구 | `tests/expected/` | 아직 뽑지 않음 |
| K6 | 검색 결과(글 · 빵 · 매장) | `tests/expected/` | 아직 뽑지 않음 |
| K7 | 문의를 보내면 감사 화면 | `tests/expected/` | 아직 뽑지 않음 |
| K8 | 외부 연동 API `/api/v2/pages/` 응답의 항목 이름과 값 | `tests/expected/` | 아직 뽑지 않음 |
| K9 | 데이터: DB의 페이지와 이미지 | `tests/expected/` | 아직 뽑지 않음 |

- 시각 · 토큰처럼 매번 달라지는 값(K5 영업 상태, K7 폼 토큰, K8 주소의 호스트)을 기대값에서 어떻게 다룰지는 사람이 정한다.

## 완료 기준

아래 **전부**를 채워야 「됐다」다. 하나라도 비면 끝이 아니다.

| # | 완료 조건 | 확인 방법 | 근거(원본에서 실제로 낸 출력) |
|---|---|---|---|
| 1 | 판 번호가 목표와 같다: Wagtail 8.1 · Django 6.0.x · Python 3.12.x | `pip list`에서 `wagtail` · `Django`, `python --version` | 원본은 2.16.3 · 4.0.10 · 3.10 |
| 2 | `manage.py check`가 오류 없이 끝난다 | `.\.venv\Scripts\python.exe manage.py check` → `System check identified no issues` | 원본 출력: `System check identified no issues (0 silenced).` |
| 3 | 새로 생기는 migration이 없다. 단 원본에도 있던 한 건(`blog 0004_alter_blogpagetag_tag`)은 예외다 | `.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run` | 원본도 종료 코드 1로 `Migrations for 'blog': bakerydemo\blog\migrations\0004_alter_blogpagetag_tag.py - Alter field tag on blogpagetag`를 낸다. 「No changes」는 원본에서도 나오지 않는다 |
| 4 | `manage.py test`가 **N ≥ 1개**를 돌리고 전부 통과한다. N은 K1~K9마다 1개 이상이다. **`Ran 0 tests … OK`는 됐다가 아니다** | `.\.venv\Scripts\python.exe manage.py test` → `Ran N tests … OK` | 원본 출력: `Ran 0 tests in 0.000s` · `OK` · `Found 0 test(s).` (지금 테스트가 없는데도 OK) |
| 5 | K1~K9의 출력이 기대값(원본 출력)과 같다 | 4의 테스트가 `tests/expected/`와 견준다 | 기대값 파일이 아직 없다 |
| 6 | 기대값과 테스트가 그대로다 | 베이스라인부터의 `git diff -- tests/expected`가 비어 있다(테스트는 베이스라인 뒤 사람이 확인한 변경만) | 베이스라인은 사용자가 커밋이나 태그로 정한다 |
| 7 | `notes/problems.md`의 P1~P9 「완료 상태」를 하나씩 채운다 | 각 문제의 「확인 방법」 | P5 · P9의 「makemigrations가 No changes」는 위 3 때문에 원본 기준으로 고쳐야 한다 |
| 8 | 실제 DB의 페이지 · 이미지 개수가 올리기 전과 같다 | 올리기 전에 기록한 개수와 올린 뒤 개수(복사본 DB에서 확인) | fixture 기준 31 · 37. 실제 DB는 아직 세지 않았다 |
| 9 | 원본 가상환경과 실제 DB가 바뀌지 않았다 | `.venv`와 `bakerydemodb`의 수정 시각 · 개수 | `bakerydemodb`의 수정 시각 Dec 10 10:19(`manage.py test` · `check` · `makemigrations --dry-run`을 돌린 뒤에도 같음) |

## 변경 범위

「바꿀 파일」은 이번 점검에서 gap.md와 problems.md가 가리킨 **후보**다. 최종 확정은 원인 분석(`notes/analysis.md`)이 한다. 확정 전에는 고치지 않는다.

### 고칠 파일 (후보)

| 문제 | 파일 | 근거 |
|---|---|---|
| P1 | `runtime.txt` · `Dockerfile` | `runtime.txt:1` · `Dockerfile:1,33` |
| P2 · P3 | `requirements/base.txt` | `base.txt:1,3,4,5` (`requirements/`는 묻고 고친다) |
| P3 | `bakerydemo/settings/base.py` · `bakerydemo/templates/includes/head.html` | `settings/base.py:65` · `head.html:30-31` |
| P4 | `bakerydemo/base/models.py` · `base/blocks.py` · `base/templatetags/navigation_tags.py` · `base/management/commands/load_initial_data.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `search/views.py` · `settings/base.py`(앱 이름) · `urls.py` | `git grep`로 옛 가져오기가 남은 파일 10개 |
| P5 | `bakerydemo/{base,blog,breads,locations}/migrations/` 중 `wagtail.core`를 가져오는 8개 — `base/0001` · `base/0002` · `blog/0001` · `blog/0003` · `breads/0001` · `breads/0003` · `locations/0001` · `locations/0003` | `git grep -l "wagtail\.core"` |
| P6 | `bakerydemo/settings/base.py` · `bakerydemo/base/wagtail_hooks.py` | `settings/base.py:57` · `wagtail_hooks.py:1-5` |
| P7 | `bakerydemo/search/views.py` | `views.py:6,38,42` |
| P8 | `bakerydemo/base/management/commands/load_initial_data.py` | `load_initial_data.py:41` |
| P9 | `StreamField`을 쓰는 모델 파일과 새 migration | `base/models.py:124,174,306,350` · `blog/models.py:70` · `breads/models.py:101` · `locations/models.py:142` |

### 고치지 않을 파일

| 파일 | 이유 |
|---|---|
| `tests/expected/**` | 기대값(원본 출력). CLAUDE.md 「폴더」 — 고치지 않는다 |
| `bakerydemo/base/fixtures/**` | 원본 데이터. P8이 이 파일 수정을 요구하면 **고치기 전에 사람에게 묻는다** |
| `bakerydemodb` · `bakerydemo/media/**` | 실제 DB와 이미지. git이 무시하므로 git으로 되돌릴 수 없다 |
| `.venv/**` | 원본 가상환경. 기대값을 다시 뽑을 수 있는 유일한 환경이다 |
| `bakerydemo/templates/**`(`head.html` 제외) · `bakerydemo/static/**` | 화면이 그대로여야 한다 |
| `bakerydemo/api.py` | 쓰는 `wagtail.api.v2` · `wagtail.images.api.v2.views` · `wagtail.documents.api.v2.views`가 8.1에도 있다 |
| `bakerydemo/settings/dev.py` · `settings/production.py` | 이번 범위 밖(P10 제외: `USE_L10N` · `STATICFILES_STORAGE` · Elasticsearch 5) |
| `.claude/` · `CLAUDE.md` · `.gitignore` · `.gitattributes` | 권한과 규칙. 바꾸면 사람이 한다 |

### 확정한 바꿀 파일
원인 분석이 끝나면 `notes/analysis.md`의 문제별 절에 경로만 적는다. 이 절은 그때까지 비어 있다.

## 하지 말 것

- 베이스라인 커밋 뒤 테스트 · `tests/expected/` · 이 문서(「확정한 바꿀 파일」 절은 빼고) 수정
- 커밋 · 태그 · 푸시(CLAUDE.md 「공통 규칙」, 사용자가 한다)
- 중간 판을 거치는 방법
