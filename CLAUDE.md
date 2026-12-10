# bakerydemo — 현행 판으로 올리는 레거시 앱

목표: **Wagtail 8.1 · Django 6 · Python 3.12**. 올린 뒤에도 지킬 기능은 `notes/request.md`대로다(거기서 가리키는 `notes/keep.md`). 올리기를 막는 것과 깨질 수 있는 것은 `notes/problems.md`에 있다.

## 폴더

| 폴더 | 역할 | Claude 권한 |
|---|---|---|
| `notes/` | 메모: 요청 · 지킬 기능 · 문제 기록 | 묻지 않고 쓴다 |
| `tests/expected/` | 테스트의 기대값 | 고치지 않는다 |
| `requirements/` · `.claude/` | 패키지 목록 · 권한 설정 | 묻고 고친다 |
| `bakerydemo/` 등 앱 코드 | 앱 코드 | 규칙을 두지 않는다(고칠 때마다 묻는다) |

## 실행 환경

가상환경을 활성화하지 않고 가상환경의 Python을 직접 부른다. 명령은 이 폴더(저장소 루트)에서 실행한다. 표기는 Windows PowerShell이고, Git Bash에서는 `.venv/Scripts/python.exe`를 쓴다.

- 앱 Python: `.\.venv\Scripts\python.exe`
- 서버: `.\.venv\Scripts\python.exe manage.py runserver 8040`
- 테스트: `.\.venv\Scripts\python.exe manage.py test`

## 공통 규칙

- 목표 판으로 한 번에 올린다.
- 테스트가 실패하면 테스트와 기대값은 그대로 두고 멈춘다.
- 커밋과 태그는 사용자가 한다. 요청받지 않으면 `git commit` · `git tag`를 하지 않는다.

## 보고 형식

1. 결론 한 줄
2. 근거가 있는 표 (항목 | 결과 | 근거: 파일:줄 또는 명령 출력)
3. 사용자가 판단할 것

- 직접 확인하지 못한 것은 「추측」이라고 쓴다.
