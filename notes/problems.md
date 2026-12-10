# 문제 기록 (확정)

목표: Wagtail 8.1 · Django 6 · Python 3.12 (`request.md`). 지킬 기능은 `keep.md`, 차이 분석은 `gap.md`.
여기에는 **올리기를 막는 줄**과 **keep.md의 기능을 깨뜨릴 수 있는 줄** 중 추천한 것만 확정해 올렸다(P1~P10). 나머지는 맨 아래 「올리지 않은 줄」에 이유와 함께 모았다.

- `W81` = Wagtail 8.1 배포본을 열어 본 폴더. 위치는 `gap.md` 맨 위에 있다.
- 확인 방법 옆의 **✔**는 이번에 실제로 돌려 본 명령이다. 표시가 없는 명령은 아직 돌려 보지 않은 절차다.
- 명령은 프로젝트 루트에서 PowerShell로 실행한다고 가정한다.

## 한눈에

| # | 문제 | 막나 / 깨나 | 함께 풀 문제 |
|---|---|---|---|
| P1 | Python이 3.10 / 3.9 | 막음 | P2 |
| P2 | 패키지 범위가 옛 판에 묶임 | 막음 | P1 · P3 |
| P3 | wagtailfontawesome이 시작 때 죽음 | 막음 · 메뉴 | P2 · P4 |
| P4 | 옛 가져오기 · 옛 앱 이름 | 막음 · 모든 기능 | P5 · P6 · P7 |
| P5 | 옛 마이그레이션 8개 | 막음 · 데이터 | P4 · P9 |
| P6 | modeladmin이 8.1에 없음 | 막음 | P4 |
| P7 | `Query` 위치 이동 | 막음 · 검색 | P4 · P8 |
| P8 | fixture의 검색 기록이 적재 안 됨 | 깨짐 · 검색 · 데이터 | P7 · P9 |
| P9 | 본문(StreamField) 열 형식 변환 | 깨짐 · 데이터 | P4 · P5 · P8 |
| P10 | 올리기 전 기준 기록과 올린 뒤 비교 | 깨짐 · keep.md 전부 | P1~P9 전부 끝난 뒤 |

---

## P1. Python이 3.10 / 3.9다
- **얽힘**: Django 6.0이 Python 3.12 이상을 요구하므로 P2와 같이 푼다. 이 PC에는 3.12가 이미 있다.
- **문제**
  - 막는 것: Wagtail 8.1은 Python 3.11 이상이라 3.10 환경에는 설치되지 않는다.
  - 깨질 수 있는 것: 없음(환경 문제).
- **근거**
  - [runtime.txt:1](../runtime.txt#L1) `python-3.10.2`, [Dockerfile:1](../Dockerfile#L1) `FROM python:3.9-slim`, [Dockerfile:33](../Dockerfile#L33) `python3.9 -m venv`, 지금 `.venv`는 3.10.
  - 8.1 `METADATA` `Requires-Python: >=3.11`. Django 6.0 PyPI `requires_python >=3.12`.
  - `py -0p` → `C:\Users\ki_hw\AppData\Local\Programs\Python\Python312\python.exe` (gap.md 1-1)
- **완료 상태**: 새 `.venv`가 **Python 3.12.x**이고, `runtime.txt`와 Dockerfile도 3.12를 가리킨다.
- **확인 방법**
  - `.venv\Scripts\python.exe --version` → `Python 3.12.x`
  - `Select-String -Path runtime.txt,Dockerfile -Pattern "3\.(9|10)"` → 결과 없음

## P2. 패키지 범위가 옛 판에 묶여 있다
- **얽힘**: P1(Python 3.12가 있어야 Django 6.0 설치), P3(같은 `requirements`에서 풀 것).
- **문제**
  - 막는 것: `Django<4.1`과 `wagtail<2.17` 고정 때문에 새 판이 설치되지 않는다. 함께 올라야 하는 패키지도 범위 밖이다.
  - 깨질 수 있는 것: 설치가 안 되면 모든 기능을 확인할 수 없다.
- **근거**
  - [requirements/base.txt:1,3,5](../requirements/base.txt#L1) `Django>=4.0,<4.1` · `wagtail>=2.16,<2.17` · `django-debug-toolbar>=3.2,<4`
  - dry-run 출력: `The user requested Django<4.1 and >=4.0` / `wagtail 8.1 depends on Django>=5.2` / `ResolutionImpossible`
  - 8.1 `METADATA`가 요구하는 범위와 현재 설치 버전:

    | 패키지 | 지금 | 8.1이 요구 |
    |---|---|---|
    | Django | 4.0.10 | `>=5.2` |
    | django-taggit | 2.1.0 | `>=5.0,<7` |
    | django-modelcluster | 5.3 | `>=6.5,<7.0` |
    | django-treebeard | 4.7.1 | `>=4.8,<6.0` |
    | djangorestframework | 3.15.1 | `>=3.18.0,<4.0` |
    | django-filter | 21.1 | `>=23.3` |
    | django-debug-toolbar | 3.8.1 | 9.0.0이 `django>=5.2` |
- **완료 상태**: 새 `.venv`에 **Wagtail 8.1 · Django 6.0.x**가 설치되고 위 표의 범위를 모두 만족한다. `pip check`가 "No broken requirements found"다.
- **확인 방법**
  - `.venv\Scripts\python.exe -m pip list` → `wagtail 8.1`, `Django 6.0.x`, `django-taggit` 6.x, `django-treebeard` 5.x
  - `.venv\Scripts\python.exe -m pip check`
  - (`pip install --dry-run`은 이미 한 번 돌렸고 `Would install Django-6.0.11 … django-taggit-6.1.0 … django-treebeard-5.3.1 …`로 해결됐다. 이 요구 목록 자체는 풀릴 수 있다는 근거다.)

## P3. wagtailfontawesome이 시작 때 죽는다
- **얽힘**: P2(패키지 범위), P4(`wagtail.core`를 같이 안 쓰게 되는 문제).
- **문제**
  - 막는 것: 앱이 시작되지 않는다. 최신 1.2.1도 마찬가지다.
  - 깨질 수 있는 것: 메뉴(keep.md) — 모든 화면의 아이콘.
- **근거**
  - [settings/base.py:65](../bakerydemo/settings/base.py#L65) 앱 등록, [head.html:30-31](../bakerydemo/templates/includes/head.html#L30-L31) `{% load wagtailfontawesome %}` · `{% fontawesome_css %}`, [requirements/base.txt:4](../requirements/base.txt#L4) `<1.2`
  - 1.2.1 `wagtail_hooks.py:2` `from pkg_resources import parse_version`, `:11` `from wagtail.core import hooks`(실패 시 `:13` `wagtail.wagtailcore`). Python 3.12에서 `import pkg_resources` → `ModuleNotFoundError: No module named 'pkg_resources'`, 8.1에는 `wagtail.core`가 없다. `blocks.py:1`도 `wagtail.core.blocks`.
- **완료 상태**: 이 패키지 때문에 `manage.py check`가 실패하지 않고, 홈 화면의 아이콘(푸터 · 브레드크럼의 홈)이 이전처럼 보인다.
- **확인 방법**
  - `.venv\Scripts\python.exe manage.py check` → `System check identified no issues`
  - `runserver` 후 홈 `/`을 열어 푸터의 아이콘 3개와 하위 페이지의 홈 아이콘이 보이는지 눈으로 확인

## P4. 옛 가져오기와 옛 앱 이름이 8.1에 없다
- **얽힘**: P5(같은 이유의 마이그레이션), P6 · P7(같은 파일에서 같이 고친다). 이게 안 풀리면 다른 모든 기능을 확인할 수 없다.
- **문제**
  - 막는 것: 시작할 때 `ImportError` · `ModuleNotFoundError`가 난다.
  - 깨질 수 있는 것: 앱 코드 전체(블로그 · 빵 · 매장 · 검색 · 문의 · API · 메뉴).
- **근거**
  - `wagtail.core.*` 가져오기: [base/models.py:16-17](../bakerydemo/base/models.py#L16-L17), [blog/models.py:14-15](../bakerydemo/blog/models.py#L14-L15), [breads/models.py:10-11](../bakerydemo/breads/models.py#L10-L11), [locations/models.py:9,11](../bakerydemo/locations/models.py#L9), [blocks.py:3](../bakerydemo/base/blocks.py#L3), [navigation_tags.py:3](../bakerydemo/base/templatetags/navigation_tags.py#L3), [search/views.py:5](../bakerydemo/search/views.py#L5), [load_initial_data.py:8](../bakerydemo/base/management/commands/load_initial_data.py#L8), [urls.py:9](../bakerydemo/urls.py#L9)
  - 앱 이름: [settings/base.py:60](../bakerydemo/settings/base.py#L60) `'wagtail.core'`. **gap.md에 없던 줄**이다. 8.1 프로젝트 템플릿은 `"wagtail"`을 쓰고, `W81/apps.py:8-9`가 `name = "wagtail"`, `label = "wagtailcore"`다.
  - `edit_handlers`: [base/models.py:8-15](../bakerydemo/base/models.py#L8-L15), [blog/models.py:13](../bakerydemo/blog/models.py#L13), [breads/models.py:7-9](../bakerydemo/breads/models.py#L7-L9), [locations/models.py:10](../bakerydemo/locations/models.py#L10). `W81/admin`에 `edit_handlers.py`가 없다.
  - `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel`: [blog/models.py:16,18,38](../bakerydemo/blog/models.py#L16) 등. `W81` 어느 `.py`에도 없다(`images/edit_handlers.py`에는 `ImageFieldComparison`뿐, `snippets/`에는 `edit_handlers.py` 자체가 없다). 대체 위치는 `wagtail.admin.panels`(`FieldPanel` `field_panel.py:18` 등).
  - 이번 실행 결과 ✔: 코드(마이그레이션 제외)에서 옛 가져오기가 남은 파일 **10개** — `base/blocks.py` · `load_initial_data.py` · `base/models.py` · `navigation_tags.py` · `blog/models.py` · `breads/models.py` · `locations/models.py` · `search/views.py` · `settings/base.py` · `urls.py`
- **완료 상태**: 마이그레이션을 뺀 코드에서 옛 이름이 **0개**이고, `INSTALLED_APPS`가 `'wagtail'`을 쓰며, `manage.py check`가 가져오기 오류 없이 돈다.
- **확인 방법**
  - ✔ `git grep -lE "wagtail\.core\b|edit_handlers|StreamFieldPanel|ImageChooserPanel|SnippetChooserPanel" -- "bakerydemo/*.py" ":(exclude)bakerydemo/*/migrations/*"` → 지금은 위 10개, 끝나면 **출력 없음**
  - `.venv\Scripts\python.exe manage.py check`

## P5. 옛 마이그레이션 8개가 `wagtail.core`를 가져온다
- **얽힘**: P4(같은 이유), P9(마이그레이션을 고치면서 열 변환까지 다룬다).
- **문제**
  - 막는 것: `migrate`가 이 파일을 읽다가 `ModuleNotFoundError`로 멈춘다.
  - 깨질 수 있는 것: 데이터(keep.md) — DB를 새 판 구조로 옮길 수 없다.
- **근거**
  - ✔ `git grep -l "wagtail\.core" -- "bakerydemo/*/migrations/*.py" | wc -l` → **8**
  - 예: [base/0001_initial.py:8-9](../bakerydemo/base/migrations/0001_initial.py#L8-L9), [blog/0001_initial.py:10-11](../bakerydemo/blog/migrations/0001_initial.py#L10-L11)
  - wagtail 자체 마이그레이션은 이어진다: 2.16.3의 마지막 `0066_collection_management_permissions`, 8.1에도 `0064`~`0067`이 있다(`ls W81/wagtail/migrations`).
- **완료 상태**: 8개 파일이 새 판에서 읽히고, 복사본 DB에 `migrate`가 **오류 없이 끝나며**, `makemigrations --check --dry-run`이 "No changes detected"다.
- **확인 방법** (복사본 DB에서만 — `Copy-Item bakerydemodb bakerydemodb.try`)
  - ✔ `git grep -l "wagtail\.core" -- "bakerydemo/*/migrations/*.py" | wc -l` → 끝나면 `0`
  - `.venv\Scripts\python.exe manage.py migrate --plan`
  - `.venv\Scripts\python.exe manage.py makemigrations --check --dry-run`

## P6. `wagtail.contrib.modeladmin`이 8.1에 없다
- **얽힘**: P4(같은 시작 단계에서 걸린다).
- **문제**
  - 막는 것: `INSTALLED_APPS`의 앱을 찾지 못해 시작되지 않는다.
  - 깨질 수 있는 것: 어드민의 "Bread Categories"(재료 · 종류 · 원산지) 메뉴와 "People" 메뉴. 빵의 원산지 · 종류 데이터를 입력하는 화면이다(keep.md 「빵」의 입력 쪽).
- **근거**
  - [settings/base.py:57](../bakerydemo/settings/base.py#L57), [wagtail_hooks.py:1-5](../bakerydemo/base/wagtail_hooks.py#L1-L5) (`ModelAdmin` · `ModelAdminGroup` · `modeladmin_register`)
  - ✔(앞 단계) `ls W81/wagtail/contrib` → `forms frontend_cache legacy redirects routable_page search_promotions settings simple_translation sitemaps styleguide table_block typed_table_block` — `modeladmin` 없음
- **완료 상태**: `manage.py check`가 이 앱 때문에 실패하지 않고, 어드민에서 빵 분류와 People을 보고 고칠 수 있다.
- **확인 방법**
  - `.venv\Scripts\python.exe manage.py check`
  - `/admin/` 로그인 → 사이드 메뉴의 "Bread Categories"와 "People"이 열린다

## P7. `Query`가 다른 앱으로 옮겨졌다
- **얽힘**: P4(가져오기 고치기), P8(같은 모델의 fixture).
- **문제**
  - 막는 것: 검색 화면 모듈이 불러지지 않아 `urls.py`부터 `ImportError`가 난다.
  - 깨질 수 있는 것: 검색(keep.md) — `/search/?q=…`와 검색 기록 쌓기.
- **근거**
  - [search/views.py:6](../bakerydemo/search/views.py#L6) `from wagtail.search.models import Query`, 사용 [views.py:38,42](../bakerydemo/search/views.py#L38)
  - `W81/search/models.py`의 클래스는 `IndexEntry` 하나뿐. `Query`는 `W81/contrib/search_promotions/models.py:12`, `add_hit` `:21`, `get` `:53`. 앱은 이미 등록됨: [settings/base.py:44](../bakerydemo/settings/base.py#L44)
  - 검색 엔진도 `modelsearch`로 바뀌었다(`W81/search/index.py:1`, `W81/search/backends/__init__.py:1`). 우리 설정 `wagtail.search.backends.database`([base.py:179-184](../bakerydemo/settings/base.py#L179-L184))는 `W81/search/backends/database`로 남아 있다.
- **완료 상태**: `Query`를 새 위치에서 가져오고, `circus` 검색에서 **Bread and Circuses**가 나오며, 검색 기록이 쌓인다.
- **확인 방법**
  - `.venv\Scripts\python.exe manage.py shell -c "from wagtail.contrib.search_promotions.models import Query; print(Query.objects.count())"` → 오류 없이 숫자
  - 브라우저 `http://localhost:8000/search/?q=circus` → Bread and Circuses 표시. 같은 검색어를 두세 번 보낸 뒤 위 `Query` 개수나 hit가 늘어난다.

## P8. fixture의 검색 기록이 8.1에서 적재되지 않는다 (새로 찾은 것)
- **얽힘**: P7(같은 `Query` 이동), P9(같은 fixture에 StreamField 본문이 들어 있다).
- **문제**
  - 막는 것: `load_initial_data`가 `loaddata`에서 실패할 수 있다. 빈 DB를 처음 채우는 길이 막힌다.
  - 깨질 수 있는 것: 데이터(keep.md) — 페이지 31 · 이미지 37과 검색 기록 3건.
- **근거**
  - [load_initial_data.py:41](../bakerydemo/base/management/commands/load_initial_data.py#L41) `call_command('loaddata', fixture_file, …)`
  - `bakerydemo.json`에 `wagtailsearch.query` 3건 · `wagtailsearch.querydailyhits` 3건(fixture 모델 개수 집계)
  - 8.1에서 이 모델의 앱 라벨은 `wagtailsearchpromotions`(`W81/contrib/search_promotions/apps.py:7`)다. 옛 라벨 `wagtailsearch.query`가 그대로 읽히는지는 **실행해 보지 않았다**.
- **완료 상태**: 빈 DB에서 `load_initial_data`가 끝까지 돌고 `Awesome. Your data is loaded!`가 나오며, Query 3건이 생긴다.
- **확인 방법** (빈 DB를 새로 만들어서)
  - `.venv\Scripts\python.exe manage.py migrate` → `manage.py load_initial_data`
  - 마지막 메시지 `Awesome. Your data is loaded!`, 오류 없음
  - `manage.py shell -c "from django.apps import apps; print(apps.get_model('wagtailcore','Page').objects.count(), apps.get_model('wagtailimages','Image').objects.count())"` → fixture 기준 `31 37`

## P9. 본문(StreamField) 열 형식이 바뀐다
- **얽힘**: P4 · P5(모델 · 마이그레이션을 고치는 자리에서 같이 다룬다), P8(fixture에도 본문이 들어 있다). 이 묶음에서 **데이터 손실 위험이 가장 크다**.
- **문제**
  - 막는 것: 새 판 모델이 JSON 열을 기대해 기존 텍스트 열과 맞지 않는다.
  - 깨질 수 있는 것: 데이터(keep.md) — 블로그 · 빵 · 매장 · 홈 · 일반 · 갤러리 · 문의 페이지의 본문이 비거나 깨질 수 있다.
- **근거**
  - `StreamField` 사용: [base/models.py:124,174,306,350](../bakerydemo/base/models.py#L124), [blog/models.py:70](../bakerydemo/blog/models.py#L70), [breads/models.py:101](../bakerydemo/breads/models.py#L101), [locations/models.py:142](../bakerydemo/locations/models.py#L142)
  - 2.16.3 `core/fields.py:89-90` `get_internal_type` → `'TextField'`, 8.1 `fields.py:185-186` → `"JSONField"`. 8.1의 `use_json_field` 인수는 무시된다(`fields.py:111`).
  - fixture의 본문 27건이 `"body": "[` 문자열 형식(`bakerydemo.json` 집계). 이 문자열이 새 판에서 그대로 읽히는지는 실행해 보지 않았다.
- **완료 상태**: 복사본 DB로 `migrate`한 뒤, 블로그 글 · 홈 · 일반 페이지의 본문이 **이전과 같은 글로** 보이고, `makemigrations --check`가 "No changes"다.
- **확인 방법** (복사본 DB로만)
  - 올리기 **전**: 블로그 글 하나(예: `/home/blog/wild-yeast/`)의 본문을 복사해 두거나 화면을 저장
  - 올린 **뒤**: 같은 주소의 본문이 같은지 눈으로 비교
  - `.venv\Scripts\python.exe manage.py makemigrations --check --dry-run`
  - 이 문제는 한 번에 되는지 근거를 찾지 못했다. 안 되면 단계를 나누는 것을 검토한다(`gap.md` 3번).

## P10. 올리기 전 기준을 기록하고, 올린 뒤 같은지 비교한다
- **얽힘**: P1~P9가 모두 끝난 뒤에만 끝낼 수 있다. 다만 **기준 기록은 올리기 전에 먼저** 해야 한다.
- **문제**
  - 막는 것: 없음.
  - 깨질 수 있는 것: keep.md의 모든 기능. 원인을 코드에서 못 찾았지만 올리면 달라질 수 있는 것이다. 외부 API 값 · 블로그 순서와 태그 · 빵 · 매장 영업 상태 · 문의 · ☰ 메뉴.
- **근거**
  - 코드는 이 기능들이 8.1에서도 그대로 동작할 수 있음을 보인다: 메뉴 코드가 쓰는 `find_for_request` `W81/models/sites.py:150`, `in_menu()` `W81/query.py:333`, `url_path` `W81/models/pages.py:389`, 템플릿의 `self` `W81/models/pages.py:1334`, 폼 클래스 `W81/contrib/forms/models.py:391`, `@route` `W81/contrib/routable_page/models.py:46`.
  - API 기본 항목 이름은 같다. 2.16.3 `api/v2/views.py:384-398` ↔ 8.1 `api/v2/views.py:495-525` (`id` · `title` · `type` · `detail_url` · `html_url` · `slug` · `show_in_menus` · `seo_title` · `search_description` · `first_published_at` · `alias_of` · `parent` · `locale`). 값이 같은지는 **코드만으로는 알 수 없다.**
  - 영업 상태 문구는 서버의 `datetime.now()`에 의존한다: [locations/models.py:185-196](../bakerydemo/locations/models.py#L185-L196), [settings/base.py:148,154](../bakerydemo/settings/base.py#L148) `TIME_ZONE='UTC'`, `USE_TZ=True`.
- **완료 상태**: 아래 확인 방법의 모든 항목이 올리기 전과 같다. **판 번호**는 `pip list`에서 Wagtail 8.1 · Django 6.0.x · Python 3.12.x.
- **확인 방법**
  - 올리기 **전**: `Copy-Item bakerydemodb bakerydemodb.before`, 개수 명령(P8 확인 방법의 `31 37` 명령), `curl.exe "http://localhost:8000/api/v2/pages/?limit=100&fields=*" -o api_before.json`
  - 올린 **뒤**: 같은 개수 명령과 `api_after.json`을 만들어 `fc api_before.json api_after.json`
  - 화면(keep.md 표 그대로): 홈에서 Breads · Blog · Locations · Contact Us · Gallery · About으로 간다. 좁은 화면에서 ☰가 열린다. 블로그가 Icelandic(3/21) → Desserts(2/24) → Circuses(2/14) → Soda(2/8) → Sliced(2/2) → Wild Yeast(1/12) 순이다. `yeast` 태그를 누르면 3편만 남는다. Anadama는 United States (New England) · Yeast bread, Anpan은 Japan · Sweet bun이다. 매장 상세에 영업시간 표와 열림 / 닫힘 문구가 시각에 맞다. `circus`를 검색하면 Bread and Circuses가 나온다. Contact Us에서 보내면 감사 화면이 뜬다.

---

## 올리지 않은 줄

| gap.md의 줄 | 올리지 않은 이유 |
|---|---|
| 옛 Django 설정(`USE_L10N` · `STATICFILES_STORAGE`, `settings/base.py:152`, `settings/production.py:92`) | 추천에서 제외했다. 8.1 프로젝트 템플릿에 없다는 것까지만 확인했고 Django가 없앤 버전은 확인하지 못했다. 개발 서버(`dev.py`)에서는 `STATICFILES_STORAGE`를 쓰지 않는다. P2 이후 `manage.py check`나 `collectstatic`에서 걸리면 그때 올린다. |
| Elasticsearch 5 (`production.txt:2`, `production.py:54`) | 운영에서 ES를 켤 때만 막힌다. 설정 기본값은 `database` 백엔드(`settings/base.py:179-184`)라서 이 PC 실습에서는 걸리지 않는다. ES를 쓰게 되면 P2 옆에 올린다. |
| 옛 운영 패키지 고정(`django-redis==5.2.0`, `django-storages<1.9`, `whitenoise<5.1`, `dj-database-url==0.4.1`, `django_cache_url==2.0.0`) | `pip install --dry-run`이 오류 없이 해결됐다. 막지 않는다. 동작은 미확인이라 운영 배포를 다룰 때 따로 본다. |
| Willow · draftjs_exporter · 새 필수 패키지(`django-ninja`, `pydantic`, `modelsearch` 등) | pip가 자동으로 맞춘다(dry-run `Willow-1.12.0`, `draftjs_exporter-7.3.1` 등). P2에 포함된다. |
| 문의의 `MAILERS` 변경 | 8.1 문서상 Django **6.1**에서만 바뀌는 항목이고 목표는 6.0이다(웹 문서). 6.1로 올릴 때 다시 본다. |
| ☰ 단추(jQuery 1.12 · Bootstrap) | 정적 파일이라 Wagtail 판과 무관하다. 눈으로 보는 확인은 P10에 들어 있다. |
| 블로그 순서 · 빵 원산지와 종류 · 문의 화면 · 태그 라우트(`@route`) · `ClusterTaggableManager` | 코드로 8.1과 맞는 것을 확인했고(`routable_page/models.py:46`, taggit 6.1.0의 `require_instance_manager` · `_TaggableManager`), 깨질 원인이 없다. 화면 비교는 P10에서 한다. |
| 메뉴 코드의 `Site.find_for_request` · `in_menu()` · `url_path` · `wagtailuserbar` · 템플릿 `self` | 8.1에 모두 있다(`sites.py:150`, `query.py:333`, `pages.py:389`, `templatetags/wagtailuserbar.py`, `pages.py:1334`). 막는 것이 아니다. |
| 8.1 프로젝트 템플릿의 `INSTALLED_APPS`에 있는 `django_filters` | 우리 설정에는 없다. 필요한지는 **확인하지 못했다.** P4 · P2를 끝낸 뒤 `manage.py check`가 걸 때 올린다. |
| 단계 업그레이드(중간 버전을 거치기) | 필요하다는 근거를 찾지 못했다. wagtail 자체 마이그레이션은 이어진다. 필요 여부는 P9를 복사본 DB로 돌려 봐야 알 수 있어 P9의 확인 방법에 포함했다. |
| Dockerfile의 apt 패키지(`libpcre3`, `mime-support` 등) | 이번에 확인하지 않았다. 근거가 없어 문제로 올리지 않는다. Docker 이미지를 다룰 때 확인한다. |

---

## 확정

### 풀 문제: P1 ~ P10
- **P1 · P2 · P3**: 환경이 없으면 아무것도 돌려 볼 수 없다. P3은 gap.md에서 새로 찾은 것이라 놓치기 쉽다.
- **P4 · P5 · P6 · P7**: 시작 단계에서 걸리는 막힘이다. 한 묶음으로 같이 풀어야 `manage.py check`가 통과한다. `settings/base.py:60`의 `'wagtail.core'`는 gap.md에 없던 줄이다.
- **P8 · P9**: 데이터가 관련된 문제다. 순서가 틀리면 DB가 손상될 수 있어 별도로 올렸다.
- **P10**: 올리기 전 기준 기록은 **제일 먼저** 한다. 기준이 없으면 "그대로인가"를 판정할 수 없다.

### 순서
1. **기준 기록** (P10의 올리기 전 부분)
2. **환경**: P1 → P2 → P3
3. **시작 단계**: P4 · P5 · P6 · P7 (함께, `manage.py check`가 통과할 때까지)
4. **데이터**: P9 → P8 (복사본 DB로, 본문이 같은지 보면서)
5. **비교**: P10의 올린 뒤 부분

### 알아 둘 것
- 코드는 고치지 않았다. 확인 방법 중 ✔ 표시가 없는 명령은 아직 돌려 보지 않았다.
- P8의 "적재 실패"와 P9의 "본문이 그대로 읽히는가"는 코드와 fixture를 읽은 추정이다. 둘 다 실제로 돌려 봐야 확정된다.
- 가장 위험한 것은 **P9**다. 먼저 `bakerydemodb.before`로 복사해 두고 복사본에서만 시험한다.
