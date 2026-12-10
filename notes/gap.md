# 올리기 전 점검 — 막는 것과 깨질 수 있는 기능

목표: Wagtail 8.1 · Django 6 · Python 3.12. 아직 아무것도 고치지 않았다.

## 어떻게 확인했나
- **8.1 코드**: PyPI의 `wagtail-8.1-py3-none-any.whl`을 내려받아 열어 봤다(`W81`로 줄여 쓴다. 위치는 임시 폴더 `C:\Users\ki_hw\AppData\Local\Temp\claude\54cf04da987b6d05\1d56b6e1-17ea-4033-b677-2afcfe816a5a\scratchpad\w81\wagtail`).
- **패키지 요구 범위**: PyPI JSON과 8.1 `METADATA`의 `Requires-Dist`, `Requires-Python`.
- **설치 가능 여부**: Python 3.12로 `pip install --dry-run`을 돌렸다(설치하지 않음).
- **현재 코드**: 이 저장소의 파일:줄.
- **하지 않은 것**: 앱 실행, 8.1 설치, DB 마이그레이션. 그래서 "화면에서 직접 확인" 칸은 아직 실행으로 확인하지 못한 항목이다.

## 1. 올리기를 막는 것

### 1-1. 패키지: 누가 어느 판 범위를 요구하나

| 패키지 | 지금 | 요구하는 쪽과 범위 | 근거 |
|---|---|---|---|
| Python | 3.10(`.venv`) · `python-3.10.2` · Docker 3.9 | Wagtail 8.1 `Requires-Python >=3.11`, Django 6.0 `>=3.12` | [runtime.txt:1](../runtime.txt#L1), [Dockerfile:1](../Dockerfile#L1), [Dockerfile:33](../Dockerfile#L33), 8.1 `METADATA`. 이 PC에 3.12가 있다: `py -0p` → `C:\Users\ki_hw\AppData\Local\Programs\Python\Python312\python.exe` |
| Django | `>=4.0,<4.1` (설치 4.0.10) | Wagtail 8.1 `Django>=5.2` (분류: 5.2 · 6.0 · 6.1) | [requirements/base.txt:1](../requirements/base.txt#L1). dry-run 출력: `The user requested Django<4.1 and >=4.0` / `wagtail 8.1 depends on Django>=5.2` / `ResolutionImpossible` |
| wagtail | `>=2.16,<2.17` (설치 2.16.3) | 8.1로 올려야 함 | [requirements/base.txt:3](../requirements/base.txt#L3) |
| django-taggit | 2.1.0 | Wagtail 8.1 `>=5.0,<7` (최신 7.0.0은 범위 밖. pip는 6.1.0을 고름) | 8.1 `METADATA`, dry-run `django-taggit-6.1.0` |
| django-modelcluster | 5.3 | Wagtail 8.1 `>=6.5,<7.0` | 8.1 `METADATA`, dry-run `django-modelcluster-6.5.1` |
| django-treebeard | 4.7.1 | Wagtail 8.1 `>=4.8,<6.0` (최신 7.0.3은 범위 밖. pip는 5.3.1을 고름) | 8.1 `METADATA`, dry-run `django-treebeard-5.3.1` |
| djangorestframework | 3.15.1 | Wagtail 8.1 `>=3.18.0,<4.0` | 8.1 `METADATA`, dry-run `djangorestframework-3.18.3` |
| django-filter | 21.1 | Wagtail 8.1 `>=23.3` | 8.1 `METADATA`, dry-run `django-filter-26.2` |
| Willow · draftjs_exporter | 1.4.1 · 2.1.7 | Wagtail 8.1 `Willow[heif]>=1.11,<2` · `draftjs_exporter>=7.3.0,<8.0` | 8.1 `METADATA`, dry-run `Willow-1.12.0` `draftjs_exporter-7.3.1` |
| 새로 생기는 필수 패키지 | 없음 | `django-ninja`, `pydantic`, `django-permissionedforms`, `django-tasks`, `modelsearch`, `laces`, `swapper` 등 | 8.1 `METADATA`. pip가 자동 설치 |
| django-debug-toolbar | `>=3.2,<4` (설치 3.8.1) | 최신 9.0.0이 `django>=5.2`를 요구. 이 고정을 풀어야 함 | [requirements/base.txt:5](../requirements/base.txt#L5), PyPI JSON. 코드는 항상 불러옴: [urls.py:5](../bakerydemo/urls.py#L5), [urls.py:24](../bakerydemo/urls.py#L24) |
| **wagtailfontawesome** | `>=1.1.3,<1.2` | 최신 1.2.1은 메타데이터상 `wagtail>=1.4.0`(상한 없음)이지만 **코드가 시작 때 죽는다** | 아래 1-2의 1번 |

### 1-2. 코드와 설정: 8.1에 없는 것

| # | 막는 것 | 우리 코드 (파일:줄) | 8.1에서 확인한 것 (근거) |
|---|---|---|---|
| 1 | **wagtailfontawesome** 시작 때 불러오는 파일 | 앱 등록 [settings/base.py:65](../bakerydemo/settings/base.py#L65), 템플릿 [head.html:30-31](../bakerydemo/templates/includes/head.html#L30-L31) | 1.2.1 `wagtail_hooks.py:2` `from pkg_resources import parse_version`, `:11` `from wagtail.core import hooks`(실패 시 `:13` `wagtail.wagtailcore`). 8.1에 `wagtail.core`가 없고, 3.12에서 `import pkg_resources` → `ModuleNotFoundError: No module named 'pkg_resources'`. `blocks.py:1`도 `wagtail.core.blocks` |
| 2 | `wagtail.core.*` 가져오기 | [base/models.py:16-17](../bakerydemo/base/models.py#L16-L17), [blog/models.py:14-15](../bakerydemo/blog/models.py#L14-L15), [breads/models.py:10-11](../bakerydemo/breads/models.py#L10-L11), [locations/models.py:9,11](../bakerydemo/locations/models.py#L9), [blocks.py:3](../bakerydemo/base/blocks.py#L3), [navigation_tags.py:3](../bakerydemo/base/templatetags/navigation_tags.py#L3), [search/views.py:5](../bakerydemo/search/views.py#L5), [load_initial_data.py:8](../bakerydemo/base/management/commands/load_initial_data.py#L8), [urls.py:9](../bakerydemo/urls.py#L9) | `W81` 최상위에 `core/` 폴더가 없다(`ls wagtail`). `wagtail.core`를 쓰는 파일이 없다(`grep` 결과는 `wagtail.coreutils`뿐). 대체: `wagtail.models` · `wagtail.fields` · `wagtail.blocks` |
| 3 | `wagtail.admin.edit_handlers` | [base/models.py:8-15](../bakerydemo/base/models.py#L8-L15), [blog/models.py:13](../bakerydemo/blog/models.py#L13), [breads/models.py:7-9](../bakerydemo/breads/models.py#L7-L9), [locations/models.py:10](../bakerydemo/locations/models.py#L10) | `W81/admin`에 `edit_handlers.py`가 없다. 대체: `wagtail.admin.panels`에 `FieldPanel`(`field_panel.py:18`) · `InlinePanel`(`inline_panel.py:17`) · `MultiFieldPanel`(`group.py:191`) · `FieldRowPanel`(`group.py:186`) · `PageChooserPanel`(`page_chooser_panel.py:6`) |
| 4 | `ImageChooserPanel` · `StreamFieldPanel` · `SnippetChooserPanel` | [base/models.py:14,19](../bakerydemo/base/models.py#L14), [blog/models.py:16,18,38,82-83](../bakerydemo/blog/models.py#L16), [breads/models.py:14,127-128](../bakerydemo/breads/models.py#L14), [locations/models.py:13,169-170](../bakerydemo/locations/models.py#L13) | 세 이름이 `W81` 어느 `.py`에도 없다. `images/edit_handlers.py`에는 `ImageFieldComparison`뿐이고, `snippets/`에는 `edit_handlers.py` 자체가 없다. 모두 `FieldPanel`로 바꿔야 한다 |
| 5 | 마이그레이션 8개가 `wagtail.core`를 가져옴 | `grep -rl "wagtail\.core" bakerydemo/*/migrations/*.py \| wc -l` → **8**. 예: [base/0001_initial.py:8-9](../bakerydemo/base/migrations/0001_initial.py#L8-L9), [blog/0001_initial.py:10-11](../bakerydemo/blog/migrations/0001_initial.py#L10-L11) | 2번과 같은 이유로 `migrate`가 이 파일들을 읽다가 실패한다 |
| 6 | `Query`의 위치 | [search/views.py:6](../bakerydemo/search/views.py#L6) `from wagtail.search.models import Query`, 사용 [views.py:38,42](../bakerydemo/search/views.py#L38) | `W81/search/models.py`의 클래스는 `IndexEntry` 하나뿐이다. `Query`는 `contrib/search_promotions/models.py:12`로 옮겨졌다(`add_hit`:21, `get`:53). 앱은 이미 등록됨: [settings/base.py:44](../bakerydemo/settings/base.py#L44) |
| 7 | **`wagtail.contrib.modeladmin`이 없다** | [settings/base.py:57](../bakerydemo/settings/base.py#L57), [wagtail_hooks.py:1-5](../bakerydemo/base/wagtail_hooks.py#L1-L5) | `ls W81/wagtail/contrib` → `forms frontend_cache legacy redirects routable_page search_promotions settings simple_translation sitemaps styleguide table_block typed_table_block`. `modeladmin`이 없다 |
| 8 | Elasticsearch 5 | [production.txt:2](../requirements/production.txt#L2) `elasticsearch==5.5.3`, [production.py:51,54](../bakerydemo/settings/production.py#L51) `elasticsearch5` | `ls W81/wagtail/search/backends` → `elasticsearch7.py elasticsearch8.py elasticsearch9.py opensearch2.py opensearch3.py database`. 5가 없다. 운영에서 ES를 쓸 때만 막는다 |
| 9 | `USE_L10N` · `STATICFILES_STORAGE` | [settings/base.py:152](../bakerydemo/settings/base.py#L152), [production.py:92](../bakerydemo/settings/production.py#L92) | 8.1 프로젝트 템플릿은 `STORAGES`를 쓴다(`project_template/.../settings/base.py:147`, `production.py:9`). `USE_L10N`은 템플릿 어디에도 없다. (Django가 이 두 설정을 없앤 버전은 이번에 직접 확인하지 못했다) |
| 10 | **StreamField 저장 형식** | `StreamField` 7곳: [base/models.py:124,174,306,350](../bakerydemo/base/models.py#L124), [blog/models.py:70](../bakerydemo/blog/models.py#L70), [breads/models.py:101](../bakerydemo/breads/models.py#L101), [locations/models.py:142](../bakerydemo/locations/models.py#L142) | 2.16.3 `core/fields.py:89-90` `get_internal_type` → `'TextField'`. 8.1 `fields.py:185-186` → `"JSONField"`, `__init__(…, use_json_field=True, …)`(`:111`)는 인수를 무시한다. 현재 DB의 본문 열은 텍스트이고 8.1은 JSON 열이므로, 프로젝트 마이그레이션에서 열 변환이 필요하다 |
| 11 | 옛 마이그레이션 이어짐 | wagtail 자체 마이그레이션 | 2.16.3의 마지막은 `0066_collection_management_permissions`. 8.1에도 `0064`~`0067`이 있어 이어진다(`ls W81/wagtail/migrations`). 이 부분은 막지 않는 쪽 근거다 |

### 1-3. 막지 않는 것 (확인했다)
- 옛 운영 패키지 고정(`django-redis==5.2.0` · `django-storages<1.9` · `whitenoise<5.1` · `dj-database-url==0.4.1` · `django_cache_url==2.0.0`)은 **설치를 막지 않는다**. 새 Wagtail 8.1 · Django 6.0과 함께 `pip install --dry-run`이 `Would install … dj-database-url-0.4.1 django-cache-url-2.0.0 django-redis-5.2.0 django-storages-1.8 …`로 해결됐다(`ERROR` 없음).
- 다만 이 패키지들의 분류가 3.7~3.8까지이고(PyPI: whitenoise 5.0.1 → 3.6-3.8, boto3 1.9.189 → 3.5-3.7, dj-database-url 0.4.1 → 3.3-3.5), Django 6 · Python 3.12에서의 **동작은 확인하지 못했다**.

## 2. 올리면 깨질 수 있는 기능 — `notes/keep.md`의 9개 기능 전부

상태: ● 근거로 확인 / ○ 실행해 봐야 안다.

| keep.md 기능 | 위험 | 근거 (파일:줄 / 명령 출력) | 상태 |
|---|---|---|---|
| **메뉴** | ① 아이콘 CSS 패키지가 시작 때 죽는다 | 1-2의 1번. `fontawesome_css` 태그는 [head.html:30-31](../bakerydemo/templates/includes/head.html#L30-L31) | ● |
| | ② 메뉴 만드는 코드가 쓰는 API가 8.1에 있다 | `Site.find_for_request` [navigation_tags.py:33](../bakerydemo/base/templatetags/navigation_tags.py#L33) ↔ `W81/models/sites.py:150`. `in_menu()` [:58](../bakerydemo/base/templatetags/navigation_tags.py#L58) ↔ `W81/query.py:333`. `url_path` [:64](../bakerydemo/base/templatetags/navigation_tags.py#L64) ↔ `W81/models/pages.py:389`. `wagtailuserbar` [base.html:1,8](../bakerydemo/templates/base.html#L1) ↔ `W81/admin/templatetags/wagtailuserbar.py` | ● |
| | ③ `self` 변수를 쓰는 템플릿이 그대로 동작한다 | [base.html:7,12](../bakerydemo/templates/base.html#L7) ↔ `W81/models/pages.py:1334` `"self": self` (이전에 "확인 못 함"이라 한 항목) | ● |
| | ④ ☰ 단추는 정적 파일(jQuery 1.12 · Bootstrap) | [base.html:42-43](../bakerydemo/templates/base.html#L42-L43). Wagtail과 무관하지만 좁은 화면에서 열리는지는 눈으로 봐야 한다 | ○ |
| **블로그 순서** | 순서는 ORM 정렬이라 코드가 그대로면 같다. 위험은 이 모델을 불러오지 못하는 것(1-2의 2~4번) | [blog/models.py:174-176](../bakerydemo/blog/models.py#L174-L176) `order_by('-date_published')` | ○ |
| **블로그 태그** | ① `ClusterTaggableManager`가 새 taggit(6.1.0)과 맞나 | [blog/models.py:74](../bakerydemo/blog/models.py#L74). 8.1이 요구하는 modelcluster 6.5.1의 `contrib/taggit.py`가 쓰는 `taggit.utils.require_instance_manager` · `taggit.managers._TaggableManager`가 taggit 6.1.0에 있다(확인 `True True True`) | ● |
| | ② `@route` 두 개 | [blog/models.py:182-183](../bakerydemo/blog/models.py#L182-L183) ↔ `W81/contrib/routable_page/models.py:46` `route = re_path`, `:49` `RoutablePageMixin` | ● |
| | ③ 태그를 눌렀을 때 그 태그 글만 남는지, 없는 태그의 안내 | [blog/models.py:186-198](../bakerydemo/blog/models.py#L186-L198) | ○ |
| **빵** | 원산지 · 종류는 FK의 `__str__`이다. 위험은 모델을 못 불러오는 것(1-2의 2~4번)뿐이다 | [bread_page.html:32-43](../bakerydemo/templates/breads/bread_page.html#L32-L43), [breads/models.py:33,79](../bakerydemo/breads/models.py#L33) | ○ |
| **매장** | 영업 상태는 서버의 `datetime.now()`와 요일 문자열 비교다. 시간대 설정은 그대로(`TIME_ZONE='UTC'`, `USE_TZ=True`)지만 올린 뒤 같은 시각에 같은 문구인지 봐야 한다 | [locations/models.py:185-196](../bakerydemo/locations/models.py#L185-L196), [settings/base.py:148,154](../bakerydemo/settings/base.py#L148) | ○ |
| **검색** | ① `Query` 가져오기 실패 | 1-2의 6번 | ● |
| | ② 검색 엔진이 `modelsearch`로 바뀌었다 | `W81/search/index.py:1` `from modelsearch.index import *`, `W81/search/backends/__init__.py:1`. 우리 설정 `wagtail.search.backends.database`([base.py:179-184](../bakerydemo/settings/base.py#L179-L184))는 `W81/search/backends/database`로 있다. 같은 검색어가 같은 결과를 내는지는 실행해야 안다 | ○ |
| | ③ **fixture 적재 실패**: `bakerydemo.json`에 `wagtailsearch.query` 3건 · `wagtailsearch.querydailyhits` 3건이 있다 | 8.1에서 이 모델의 앱 라벨은 `wagtailsearchpromotions`(`W81/contrib/search_promotions/apps.py:7`)다. `load_initial_data`가 `loaddata`로 이 파일을 읽는다([load_initial_data.py:41](../bakerydemo/base/management/commands/load_initial_data.py#L41)) | ● |
| **문의** | ① 폼 페이지 기반 클래스가 8.1에 있다 | [base/models.py:342](../bakerydemo/base/models.py#L342) ↔ `W81/contrib/forms/models.py:391` `AbstractEmailForm`, `:75` `FormSubmission` | ● |
| | ② 8.1 문서: 폼 메일이 Django 6.1에서 `MAILERS` 설정을 쓰도록 바뀜. 우리 목표는 6.0이라 해당 없음 | 웹 문서 [Upgrading Wagtail](https://docs.wagtail.org/en/latest/releases/upgrading.html) | ● |
| | ③ 감사 화면 · 필수 항목 오류 · 저장 · 메일 | [form_page.html:27-50](../bakerydemo/templates/base/form_page.html#L27-L50), [form_page_landing.html:10](../bakerydemo/templates/base/form_page_landing.html#L10), 메일은 콘솔 출력 [dev.py:5](../bakerydemo/settings/dev.py#L5) | ○ |
| **외부 API** | 기본 항목 이름은 같다. 2.16.3은 `body ['id','title']` · `meta ['type','detail_url','html_url','slug','show_in_menus','seo_title','search_description','first_published_at','alias_of','parent','locale']`, 8.1도 같은 이름이다(`show_in_menus` · `seo_title` · `search_description`은 모델에 있으면 추가). `api_fields`를 우리 모델이 정의하지 않아 목록의 항목은 이 기본값이다 | 2.16.3 `api/v2/views.py:384-398` ↔ 8.1 `api/v2/views.py:495-525`, [api.py:11-15](../bakerydemo/api.py#L11-L15) | ● |
| | **값**(주소 `detail_url` · `html_url`, 날짜 형식, `parent` · `locale` 중첩 모양)이 같은지는 코드만으로 알 수 없다 | 올리기 전 `/api/v2/pages/?limit=100&fields=*` 응답을 저장해 두고 올린 뒤 비교 | ○ |
| **데이터** | ① 본문(StreamField) 열 형식이 바뀐다 | 1-2의 10번 | ● |
| | ② 옛 `wagtail.core` 마이그레이션이 로드되지 않는다 | 1-2의 5번 | ● |
| | ③ 페이지 · 이미지 개수와 주소(`/home/breads/anpan/`)가 그대로인지 | `bakerydemodb`는 읽지 않았다. fixture 기준 페이지 31 · 이미지 37 | ○ |

## 3. 이전 표에서 바로잡은 것
- **마이그레이션 `wagtail.core` 파일 수**: 이전에 16개라고 했으나 그 숫자는 `wagtail.admin.edit_handlers`까지 센 값이었다. `wagtail.core`만 세면 **8개**다.
- **옛 운영 패키지 고정**: 이전에 "깨질 가능성이 크다"고 했으나, 설치는 막지 않는다(1-3). 동작은 미확인이다.
- **`modeladmin`**: 이전에 "확인하지 못했다"고 했으나, 8.1에 없다(1-2의 7번).
- **`self` 템플릿 변수**: 이전에 "확인하지 못했다"고 했으나, 8.1에 남아 있다(2번 표 ③).
- **API 기본 필드**: 이전에 "바뀔 수 있다"고만 했으나, 이름은 같다. 값은 미확인이다.
- **단계 업그레이드**: 이전에 "필요하다"고 했으나 이번에 근거를 찾지 못했다. wagtail 자체 마이그레이션은 이어진다(1-2의 11번). 다만 프로젝트의 StreamField 열 변환(10번)이 한 번에 되는지는 복사본 DB로 실제로 돌려 봐야 안다.
- **새로 찾은 것**: wagtailfontawesome 시작 실패(1-2의 1번), fixture의 `wagtailsearch.query` 적재 실패(2번 표 검색 ③).
