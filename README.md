# 교과용 Google Forms · Sheets · Apps Script 설문·꼬리물기·토의 실시간 대시보드 자동화

`https://github.com/roughkyo/subject_dashboardauto`

`subject_dashboardauto`는 기존 범용 설문 자동화(`https://github.com/roughkyo/form_dashboardauto`)를 **실제 교과 수업 전용**으로 확장·전환한 저장소입니다.

단순히 주제에 맞춰 문항을 만드는 것이 아니라, **`primary_data/`에 포함된 교과서 PDF 및 수업자료를 먼저 분석**한 뒤 교사가 지정한 **특정 페이지(또는 단원/주제)** 에 꼭 맞는:
1. **1차 핵심 개념 확인 문항** (이해 수준 A/B/C 분기 트리거)
2. **이해 수준별 분기형 꼬리물기 질문** (`PageBreakItem` 기반 Google Forms 네이티브 섹션 분기)
3. **교과서 페이지·발문 연계 토의 문제** (찬성/조건부 찬성/신중 입장 + 교과서 개념 근거 + 반론/절충안)
4. **네이티브 Google Sheets 학년/반 탭 자동 분리 + 리퀴드 글래스 실시간 대시보드**

까지 엔드투엔드로 자동 구축합니다.

> **참고**: `primary_data/` 폴더의 교과서 PDF·수업자료는 `.gitignore`에서 제외하지 않고 **의도적으로 저장소에 포함**합니다(예: `고_인공지능 기초(김현철)_교과서.pdf`, 약 90MB). 단, 학생 명단·명렬표·`.xlsx`·인증 토큰 파일은 모든 경로에서 영구 차단됩니다.

---

## 1. AI 에이전트용 한 줄 실행 명령어 (One-Line Prompts)

### 예시 A: 교과서 특정 페이지 지정 + 학년/반 구분 포함 (합성곱 신경망 실전 검증 예시)
```text
https://github.com/roughkyo/subject_dashboardauto 저장소의 AGENTS.md, README, PRD, TRD, DESIGN_SPEC을 읽고, primary_data/의 고_인공지능 기초(김현철)_교과서.pdf에서 [p.146~148 합성곱 신경망]을 먼저 분석해 [과목명: 인공지능 기초 CNN], [학년/반: 1학년 1~3반], [구글 드라이브 폴더: <폴더URL>] 기준으로 분기형 꼬리물기 질문과 토의 문제가 포함된 구글 설문 생성 → 구글 시트 연동(학년/반 탭 분리) → 실시간 대시보드 Apps Script 배포까지 끝까지 진행해줘.
```

### 예시 B: 주제 키워드로 교과서 내 페이지 탐색 후 생성
```text
https://github.com/roughkyo/subject_dashboardauto 저장소를 기준으로 primary_data/의 교과서에서 '튜링 테스트' 또는 '전이 학습' 관련 페이지를 찾아 분석한 뒤, 2학년 1~4반 대상 꼬리물기 설문 + 토의 문제 구글 폼과 실시간 대시보드를 구축해줘.
```

---

## 2. Agent Execution Protocol (5단계 실행 규약)

### Step 0. 필수 문서 선독 및 파라미터 파싱
- `AGENTS.md`, `docs/PRD_실시간_설문_분석_대시보드.md`, `docs/TRD_실시간_설문_분석_대시보드.md`, `docs/DESIGN_SPEC_대시보드_설계명세서.md`를 읽고 규칙을 확인합니다.
- 파라미터: `courseName`, `textbookFile`, `pageRange` (또는 `topic`), `useGradeClass` (`grades`, `classes`), `driveFolderUrl`.

### Step 1. 교과서 PDF·수업자료 선행 분석 (`scripts/01_analyze_textbook.py`)
```bash
# 인쇄 쪽수 146~148쪽(합성곱 신경망) 추출 + 오프셋(+3) 자동 보정 + 설문 블루프린트 생성
python scripts/01_analyze_textbook.py --pages 146-148 --generate-blueprint --topic "합성곱 신경망"
```
- `pymupdf`로 본문을 읽고 인쇄 쪽수 ↔ PDF 쪽수 오프셋(`고_인공지능 기초` 기준 `+3`)을 자동 보정하며, 단원 제목·발문·참고 실습 URL·핵심 용어를 추출합니다.
- `secondary_data/textbook_extract_p<범위>.md` / `.json`과 `survey_blueprint_p<범위>.json`을 생성해 교사·에이전트가 본문을 직접 확인한 뒤 문항을 설계합니다.

### Step 2. 학년/반 확인 게이트 & 네이티브 시트 원칙
- 학년/반 구분이 명시되지 않았거나 미사용일 경우 **반드시 1회 재확인**합니다:
  > "현재 설문에 학년/반 구분이 포함되어 있지 않습니다. 학년/반 구분 없이 전체 통합 설문으로 생성할까요?"
- `.xlsx` 사용 금지: 반드시 **네이티브 Google Spreadsheet(`.gsheet`)** 에 연동하며, 학생 명단 파일 없이 100% 독립 작동합니다.

### Step 3. 분기형 꼬리물기 + 토의 Google Form 생성 및 시트 연동 (`Code.gs`)
- `createCourseFormAndSync(config)`가 2-Pass 방식으로 `FormApp.create()`를 실행합니다:
  - `collectEmail = false`, `requireLogin = false`, 닉네임 기본값
  - `DriveApp.moveTo()`로 스프레드시트와 동일한 Drive 폴더에 폼 자동 배치
  - `sections[]`의 선택지(`goToSection`)와 섹션 종료 이동(`goToAfter`)을 `PageBreakItem`으로 네이티브 연결
  - 학년/반 사용 시 `{과목}_{학년}_{반}` `QUERY` 탭 자동 생성 및 `onFormSubmit` 트리거 설치

### Step 4. 도메인 사전 커스터마이징 및 Apps Script 배포
- `apps_script/Code.gs`의 `SURVEY_PROFILE`, `CONCEPT_ALIASES`, `CLUSTERS`, `PROTECTED_NOUN_END_RE`, `COMPOUND_PATTERNS`를 분석한 교과서 단원 용어로 조정합니다.
- `apps_script/`의 `Code.gs`, `Index.html`, `Styles.html`, `Scripts.html`, `appsscript.json`을 스프레드시트 `[확장 프로그램] > [Apps Script]`에 저장 후 웹 앱으로 배포합니다.
- Google OAuth `[액세스 승인]` 팝업이 뜨면 보안 경계에 따라 사용자에게 직접 클릭을 안내합니다.

### Step 5. 자동 검증 체크리스트
- `node scripts/03_test_korean_nlp.js` 통과 (복합어 보호 + CNN p.146~148 + Mock `FormApp`/`SpreadsheetApp` 2-Pass 분기 + Sparse QA + 토의 집계)
- `python scripts/02_build_survey_xlsx_and_preview.py`로 로컬 프리뷰(`intermediate_results/dashboard_preview.html`) 정상 빌드 확인

---

## 3. 저장소 구조

| 경로 | 역할 |
|---|---|
| `primary_data/` | 교과서 PDF 및 원문 수업자료 (`.gitignore`에서 추적 포함, 개인정보·xlsx·토큰은 차단) |
| `scripts/01_analyze_textbook.py` | 교과서 PDF/텍스트 선행 분석기 (오프셋 자동 보정, 발문·참고URL·핵심어 추출, 블루프린트 생성) |
| `scripts/02_build_survey_xlsx_and_preview.py` | 교과서 기반 로컬 인터랙티브 프리뷰 HTML 빌드 스크립트 |
| `scripts/03_test_korean_nlp.js` | 한국어 복합어 보호·Mock `FormApp` 2-Pass 분기·Sparse QA·토의 집계 통합 테스트 |
| `secondary_data/textbook_extract_p146-148.*` | p.146~148 합성곱 신경망(CNN) 교과서 분석 추출 결과 |
| `secondary_data/survey_blueprint_p146-148.json` | p.146~148 분기형 꼬리물기·토의 문제 설문 블루프린트 |
| `apps_script/Code.gs` | Apps Script 백엔드 (분기형 꼬리물기·토의 폼 생성, Sparse QA 매핑, 한국어 NLP, MD5 v3 캐시, 선택적 `gemini-3.8-flash`) |
| `apps_script/Index.html` | 교과 수업 리퀴드 글래스 대시보드 UI (교과서 컨텍스트 배너, 토의·군집 분석 탭, 분기형 폼 생성 모달) |
| `apps_script/Styles.html` | 화이트/다크모드 리퀴드 글래스 디자인 시스템 및 QA 카테고리 배지 CSS |
| `apps_script/Scripts.html` | 구름형 워드클라우드, 토의 입장/군집/개념 3단 전환 차트, 동적 `qaPairs` 피드, 5초 증분 폴링 |
| `apps_script/appsscript.json` | V8 런타임, `Asia/Seoul` 시간대, 웹앱 배포 매니페스트 |
| `docs/PRD_실시간_설문_분석_대시보드.md` | 제품 요구사항 정의서 (v3.0 교과용) |
| `docs/TRD_실시간_설문_분석_대시보드.md` | 기술 요구사항 정의서 (v3.0 교과용) |
| `docs/DESIGN_SPEC_대시보드_설계명세서.md` | 상세 설계 명세서 (v3.0 교과용) |

---

## 4. 핵심 기능 요약

- **교과서 PDF 선행 분석**: 인쇄 쪽수 기준(`--pages 146-148`)으로 본문·단원 제목·탐구 발문·참고 실습 URL·핵심 용어를 추출해 설문 블루프린트 생성
- **Google Forms 네이티브 분기형 꼬리물기**: 학생의 1차 개념 이해 수준(A/B/C)에 따라 서로 다른 심화·연결·기초 꼬리물기 섹션으로 자동 분기 후 공통 토의 문제 섹션으로 합류
- **토의 문제 실시간 집계 & 대시보드**: 토의 입장(찬성/조건부/신중) 분포, 꼬리물기 분기별 응답 현황, 구름형 워드클라우드, 엣지케이스(소수 정예 반론·질문) 실시간 시각화
- **Zero-API 한국어 NLP + 선택적 Gemini 3.8 Flash**: 외부 유료 API 키 없이도 즉시 동작하며, 필요 시 `GEMINI_API_KEY` 설정으로 고도화 가능
