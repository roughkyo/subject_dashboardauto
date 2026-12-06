# CLAUDE.md

이 프로젝트(`교과용_구글설문응답대시보드자동화`)의 에이전트 자동 실행 규약은 `AGENTS.md`에 정의되어 있습니다.
사용자가 교과서/수업자료와 페이지를 제시하며 `"진행시켜"`, `"시작해"`, `"실행해"` 등 명령을 입력하면 반드시 아래 순서로 수행하세요:

1. `AGENTS.md`, `README.md`, 그리고 `docs/` 폴더의 `PRD`, `TRD`, `DESIGN_SPEC` 3종 문서를 읽습니다.
2. `scripts/01_analyze_textbook.py`로 `primary_data/`의 교과서 PDF·수업자료 지정 페이지를 선행 분석해 본문·핵심 개념·발문을 추출합니다.
3. 추출 내용을 바탕으로 **1차 핵심 개념 문항 → 분기형 꼬리물기(A/B/C) → 교과서 연계 토의 문제**를 설계하고 `apps_script/Code.gs` 도메인 사전(`CONCEPT_ALIASES`, `CLUSTERS`)을 맞춤 조정합니다.
4. `node scripts/03_test_korean_nlp.js` 검증 후 Google Forms 생성 → 네이티브 Google Sheets 연동(학년/반 탭 분리) → Apps Script 실시간 대시보드 배포까지 끝까지 수행합니다.
