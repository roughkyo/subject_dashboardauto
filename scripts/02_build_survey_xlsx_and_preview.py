"""교과용 로컬 인터랙티브 프리뷰 HTML 조립 스크립트 (명단·xlsx 무의존)."""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
APPS_SCRIPT_DIR = ROOT / "apps_script"
PREVIEW_HTML = ROOT / "intermediate_results" / "dashboard_preview.html"
PREVIEW_HTML.parent.mkdir(parents=True, exist_ok=True)


def build_local_preview_html() -> Path:
    """Apps Script HTML/CSS/JS와 교과서(p.14~17) 분기형 샘플 응답을 결합해 로컬 프리뷰 HTML을 생성한다."""
    styles = (APPS_SCRIPT_DIR / "Styles.html").read_text(encoding="utf-8")
    index_html = (APPS_SCRIPT_DIR / "Index.html").read_text(encoding="utf-8")
    scripts = (APPS_SCRIPT_DIR / "Scripts.html").read_text(encoding="utf-8")

    html = index_html.replace("<?!= include('Styles'); ?>", styles)
    html = html.replace("<?!= JSON.stringify(typeof modalAdminToken !== 'undefined' ? modalAdminToken : '') ?>", '""')

    demo_bootstrap = r"""
<script>
  // 교과용 로컬 QA 및 시연용 실시간 시뮬레이션 엔진 (Code.gs 교과 로직 미러링)
  const DEMO_LESSON_META = {
    courseName: '인공지능 기초 1차시',
    textbookName: '고_인공지능 기초(김현철)_교과서.pdf',
    pageRange: 'p.14~17',
    lessonTopic: '01. 인공지능의 원리 — 인간의 지능 vs 컴퓨터의 지능(튜링 테스트·중국어 방)',
    discussionTopic: '튜링 테스트를 통과한 인공지능은 진정으로 내용을 이해하고 생각한다고 볼 수 있는가?'
  };

  const DEMO_CLUSTERS = [
    { id: 'concept', name: '핵심 개념·원리 이해', shortName: '개념·원리', color: '#2563EB', bg: '#EFF6FF', description: '교과서 본문의 핵심 용어, 지능의 요소, 튜링 테스트 등 원리 정리', keywords: ['지능','원리','튜링','추론','인식','학습','예측','탐색','지식','규칙'] },
    { id: 'application', name: '실생활 적용·사례 연결', shortName: '실생활·적용', color: '#0EA5E9', bg: '#F0F9FF', description: '자율주행, 음성비서, 추천 시스템 등 실생활 AI 사례와의 연결', keywords: ['실생활','사례','자율주행','자동차','번역','음성','의료','일상'] },
    { id: 'critical', name: '비판적 사고·윤리·한계', shortName: '비판·한계', color: '#EC4899', bg: '#FDF2F8', description: '중국어 방 사고 실험, 모방의 한계, 오류·편향·책임에 대한 비판적 점검', keywords: ['중국어방','사고실험','존설','한계','모방','오류','편향','윤리','책임'] },
    { id: 'discussion_pro', name: '토의: 찬성·적극 활용', shortName: '토의·찬성', color: '#10B981', bg: '#ECFDF5', description: '기술 발전과 기능적 지능 수행을 긍정적으로 평가하는 토의 논증', keywords: ['찬성','적극','도입','기능적','효율','해결','유용'] },
    { id: 'discussion_con', name: '토의: 신중·규제·우려', shortName: '토의·신중', color: '#F59E0B', bg: '#FFFBEB', description: '안전장치·인간 감독·규제 및 진정한 이해 부족을 강조하는 신중 논증', keywords: ['신중','규제','우려','반대','안전장치','단정','위험'] },
    { id: 'creative', name: '창의적 대안·절충 탐구', shortName: '대안·절충', color: '#6366F1', bg: '#EEF2FF', description: '양측 입장의 절충안, 새로운 평가 기준, 후속 탐구 질문 제시', keywords: ['절충','대안','보완','조건부','질문','기준','공존'] }
  ];

  const INITIAL_CASES = [
    {
      rowNumber: 2, timeLabel: '12/05 09:05', grade: '1학년', classNum: '1반', gradeClass: '1학년 1반',
      respondent: '튜링탐구자',
      rawTools: '인간 지능, 튜링 테스트, 중국어 방', tools: ['인간 지능', '튜링 테스트', '중국어 방'],
      situation: '인식·추론·학습·예측·문제해결·생성 연결', details: '중국어 방 사고 실험처럼 기호 조작만으로는 진정한 이해가 아님',
      discussionStance: '신중·규제 우선(한계·위험 관리 우선)', hasDiscussion: true, followUpCount: 2,
      usageStatus: '신중·규제 우선(한계·위험 관리 우선)', usageTier: 'high', resourceLink: '', hasLink: false,
      keywords: ['중국어방', '튜링테스트', '인간지능', '의미이해', '사고실험'],
      clusterId: 'critical', clusterName: '비판적 사고·윤리·한계',
      summary: '중국어 방 논증을 근거로 튜링 테스트 통과만으로 지능 보유를 단정할 수 없다고 주장함',
      qaPairs: [
        { header: '1️⃣ [핵심 개념] 이해 수준', value: 'A. 개념과 원리를 사례를 들어 명확히 설명할 수 있다', category: 'core' },
        { header: '2️⃣ [꼬리물기 A-1] 원리·사례 근거', value: '인간 지능은 인식·추론·학습·예측·문제해결·생성이 유기적으로 연결되며, 컴퓨터는 튜링 테스트로 모방 여부를 검증함.', category: 'followup' },
        { header: '3️⃣ [꼬리물기 A-2] 한계·반례', value: '음성 비서가 질문을 잘 답하지만 중국어 방처럼 진짜 의미를 이해하는지는 한계가 있음.', category: 'followup' },
        { header: '4️⃣ [토의 입장]', value: '신중·규제 우선(한계·위험 관리 우선)', category: 'discussion' },
        { header: '5️⃣ [토의 주장]', value: '존 설의 중국어 방 논증처럼 규칙표에 따라 대답을 출력할 뿐 의미 이해가 없으므로 지능 보유를 단정할 수 없음.', category: 'discussion' },
        { header: '6️⃣ [토의 확장]', value: '실제 물리 환경과 상호작용하며 경험을 학습한다면 이해했다고 볼 수 있을까?', category: 'discussion' }
      ]
    },
    {
      rowNumber: 3, timeLabel: '12/05 09:09', grade: '1학년', classNum: '1반', gradeClass: '1학년 1반',
      respondent: '알파고냥이',
      rawTools: '자율주행, 인식·예측, AI 윤리·책임', tools: ['자율주행', '인식·예측', 'AI 윤리·책임'],
      situation: '자율주행 자동차 보행자 인식 및 예측 제어', details: '기능적 지능은 인정하되 목적별 보조 지능으로 구분',
      discussionStance: '조건부 찬성(안전장치·기준 보완)', hasDiscussion: true, followUpCount: 2,
      usageStatus: '조건부 찬성(안전장치·기준 보완)', usageTier: 'high', resourceLink: '', hasLink: false,
      keywords: ['자율주행', '보행자인식', '보조지능', '안전장치', '윤리판단'],
      clusterId: 'application', clusterName: '실생활 적용·사례 연결',
      summary: '자율주행 사례로 기능적 지능을 설명하고 목적별 보조 지능 구분을 절충안으로 제시',
      qaPairs: [
        { header: '1️⃣ [핵심 개념] 이해 수준', value: 'A. 개념과 원리를 사례를 들어 명확히 설명할 수 있다', category: 'core' },
        { header: '2️⃣ [꼬리물기 A-1] 원리·사례 근거', value: '자율주행 자동차가 보행자를 인식하고 브레이크를 예측 제어하는 과정이 지능적 판단의 대표 사례임.', category: 'followup' },
        { header: '3️⃣ [꼬리물기 A-2] 한계·반례', value: '돌발 상황의 윤리적 선택이나 악천후 센서 오인식에서는 한계가 드러남.', category: 'followup' },
        { header: '4️⃣ [토의 입장]', value: '조건부 찬성(안전장치·기준 보완)', category: 'discussion' },
        { header: '5️⃣ [토의 주장]', value: '튜링 테스트를 통과하면 기능적 지능은 인정하되, 인간과 같은 의식이 있다고 단정하지 말고 보조 지능으로 구분해야 함.', category: 'discussion' }
      ]
    },
    {
      rowNumber: 4, timeLabel: '12/05 09:13', grade: '1학년', classNum: '1반', gradeClass: '1학년 1반',
      respondent: '화분지킴이',
      rawTools: '튜링 테스트, 중국어 방, 생성형 AI', tools: ['튜링 테스트', '중국어 방', '생성형 AI'],
      situation: '튜링 테스트와 중국어 방의 대립 지점 질문', details: '규칙 책자 기반 기호 조작은 내용 이해로 보기 어려움',
      discussionStance: '신중·규제 우선(한계·위험 관리 우선)', hasDiscussion: true, followUpCount: 2,
      usageStatus: '신중·규제 우선(한계·위험 관리 우선)', usageTier: 'high', resourceLink: '', hasLink: false,
      keywords: ['기호조작', '챗봇환각', '튜링테스트', '중국어방'],
      clusterId: 'critical', clusterName: '비판적 사고·윤리·한계',
      summary: '중국어 방과 챗봇 환각 현상을 연결하며 단순 기호 조작의 한계를 지적함',
      qaPairs: [
        { header: '1️⃣ [핵심 개념] 이해 수준', value: 'B. 개념은 알겠으나 실생활 사례나 작동 원리가 헷갈린다', category: 'core' },
        { header: '2️⃣ [꼬리물기 B-1] 헷갈린 개념', value: '튜링 테스트와 존 설의 중국어 방 사고 실험이 정확히 어떤 점에서 대립하는지 헷갈림.', category: 'followup' },
        { header: '3️⃣ [꼬리물기 B-2] 헷갈린 이유', value: '질문자 입장에서는 같아 보이는데 왜 지능이 아니라고 하는지 실제 챗봇 사례와 비교하고 싶음.', category: 'followup' },
        { header: '4️⃣ [토의 입장]', value: '신중·규제 우선(한계·위험 관리 우선)', category: 'discussion' },
        { header: '5️⃣ [토의 주장]', value: '규칙 책자만 보고 한자를 조합하는 것은 단순 기호 조작이므로 내용을 이해했다고 보기 어려움.', category: 'discussion' },
        { header: '6️⃣ [토의 확장]', value: '챗봇이 틀린 정보를 그럴듯하게 말할 때도 튜링 테스트를 통과할 수 있지 않을까?', category: 'discussion' }
      ]
    },
    {
      rowNumber: 5, timeLabel: '12/05 09:18', grade: '1학년', classNum: '2반', gradeClass: '1학년 2반',
      respondent: '미래엔지니어',
      rawTools: '기계학습, 데이터 편향, 튜링 테스트', tools: ['기계학습', '데이터 편향', '튜링 테스트'],
      situation: '데이터 패턴 학습과 이미테이션 게임 모방 능력', details: '실용적 관점에서 합리적 문제 해결 수행 시 지능 인정',
      discussionStance: '찬성(적극 인정·도입 우선)', hasDiscussion: true, followUpCount: 2,
      usageStatus: '찬성(적극 인정·도입 우선)', usageTier: 'high', resourceLink: '', hasLink: false,
      keywords: ['이미테이션게임', '기계학습', '데이터편향', '실용적지능'],
      clusterId: 'discussion_pro', clusterName: '토의: 찬성·적극 활용',
      summary: '합리적 문제 해결 수행을 근거로 실용적 지능 인정 및 사회적 책임 기준 제안',
      qaPairs: [
        { header: '1️⃣ [핵심 개념] 이해 수준', value: 'A. 개념과 원리를 사례를 들어 명확히 설명할 수 있다', category: 'core' },
        { header: '2️⃣ [꼬리물기 A-1] 원리·사례 근거', value: '컴퓨터 지능은 방대한 데이터를 학습해 패턴을 찾는 데 강하고, 이미테이션 게임의 모방 능력이 핵심임.', category: 'followup' },
        { header: '3️⃣ [꼬리물기 A-2] 한계·반례', value: '번역기나 AI 튜터도 학습 데이터 편향이 있으면 잘못된 추론을 반복할 수 있음.', category: 'followup' },
        { header: '4️⃣ [토의 입장]', value: '찬성(적극 인정·도입 우선)', category: 'discussion' },
        { header: '5️⃣ [토의 주장]', value: '외부에서 관찰했을 때 인간과 구분할 수 없을 정도로 문제 해결을 수행한다면 실용적 관점에서 지능을 인정할 수 있음.', category: 'discussion' },
        { header: '6️⃣ [토의 확장]', value: '내부 사고 과정보다 사회적 역할과 책임 기준을 먼저 정하는 절충안은 어떨까?', category: 'discussion' }
      ]
    },
    {
      rowNumber: 6, timeLabel: '12/05 09:22', grade: '1학년', classNum: '2반', gradeClass: '1학년 2반',
      respondent: '호기심로봇',
      rawTools: '지식 표현·추론, AI 윤리·책임', tools: ['지식 표현·추론', 'AI 윤리·책임'],
      situation: '이미테이션 게임과 추론 용어 기초 확인', details: '새로운 상황에서 스스로 판단할 때만 지능 인정',
      discussionStance: '조건부 찬성(안전장치·기준 보완)', hasDiscussion: true, followUpCount: 2,
      usageStatus: '조건부 찬성(안전장치·기준 보완)', usageTier: 'medium', resourceLink: '', hasLink: false,
      keywords: ['추론', '화분식물', '이미테이션게임', '책임소재'],
      clusterId: 'concept', clusterName: '핵심 개념·원리 이해',
      summary: '추론·예측 개념 예시 보충을 요청하고 AI 오류 시 책임 소재 토의를 제안함',
      qaPairs: [
        { header: '1️⃣ [핵심 개념] 이해 수준', value: 'C. 용어가 낯설어 기초 개념부터 다시 확인이 필요하다', category: 'core' },
        { header: '2️⃣ [꼬리물기 C-1] 낯선 용어', value: '이미테이션 게임과 추론이라는 단어의 정확한 차이가 아직 낯설게 느껴짐.', category: 'followup' },
        { header: '3️⃣ [꼬리물기 C-2] 희망 예시', value: '그림 I-1의 화분 식물 사례처럼 쉬운 일상 예시로 추론과 예측의 차이를 다시 짚어주시면 좋겠음.', category: 'followup' },
        { header: '4️⃣ [토의 입장]', value: '조건부 찬성(안전장치·기준 보완)', category: 'discussion' },
        { header: '5️⃣ [토의 주장]', value: '단순 암기 응답이 아니라 새로운 상황에서 스스로 판단을 내릴 수 있을 때만 지능으로 인정해야 함.', category: 'discussion' }
      ]
    },
    {
      rowNumber: 7, timeLabel: '12/05 09:27', grade: '1학년', classNum: '1반', gradeClass: '1학년 1반',
      respondent: '논리왕민수',
      rawTools: '탐색 알고리즘, 인간 지능, 중국어 방', tools: ['탐색 알고리즘', '인간 지능', '중국어 방'],
      situation: '확률·탐색 기반 계산과 인간 맥락 판단 비교', details: '과도한 신뢰 위험 방지를 위해 상식 추론 테스트 제안',
      discussionStance: '신중·규제 우선(한계·위험 관리 우선)', hasDiscussion: true, followUpCount: 2,
      usageStatus: '신중·규제 우선(한계·위험 관리 우선)', usageTier: 'high', resourceLink: '', hasLink: false,
      keywords: ['탐색알고리즘', '의료영상', '과도한신뢰', '상식추론'],
      clusterId: 'creative', clusterName: '창의적 대안·절충 탐구',
      summary: '의료 영상 AI 반례를 들고 튜링 테스트를 보완할 상식 추론 검증 테스트를 제안함',
      qaPairs: [
        { header: '1️⃣ [핵심 개념] 이해 수준', value: 'A. 개념과 원리를 사례를 들어 명확히 설명할 수 있다', category: 'core' },
        { header: '2️⃣ [꼬리물기 A-1] 원리·사례 근거', value: '인간 지능은 맥락과 감정을 함께 고려하지만 인공지능은 확률과 탐색 알고리즘 중심으로 최적값을 계산함.', category: 'followup' },
        { header: '3️⃣ [꼬리물기 A-2] 한계·반례', value: '의료 영상 진단 AI가 병변을 잘 찾아내도 희귀 질환이나 데이터 밖 상황에서는 오판할 수 있음.', category: 'followup' },
        { header: '4️⃣ [토의 입장]', value: '신중·규제 우선(한계·위험 관리 우선)', category: 'discussion' },
        { header: '5️⃣ [토의 주장]', value: '의미를 모른 채 출력만 하는 시스템에 진정한 지능을 부여하면 과도한 신뢰 위험이 커짐.', category: 'discussion' },
        { header: '6️⃣ [토의 확장]', value: '튜링 테스트 외에 의미 이해와 상식 추론을 검증하는 새로운 테스트를 만들면 어떨까?', category: 'discussion' }
      ]
    },
    {
      rowNumber: 8, timeLabel: '12/05 09:31', grade: '1학년', classNum: '2반', gradeClass: '1학년 2반',
      respondent: '새벽별빛',
      rawTools: '인식·예측, 분류·군집, AI 윤리·책임', tools: ['인식·예측', '분류·군집', 'AI 윤리·책임'],
      situation: '학습과 예측의 경계 및 스팸 메일 분류 비교', details: '특정 영역 지능 인정 및 인간 최종 확인 절차 제안',
      discussionStance: '조건부 찬성(안전장치·기준 보완)', hasDiscussion: true, followUpCount: 2,
      usageStatus: '조건부 찬성(안전장치·기준 보완)', usageTier: 'high', resourceLink: '', hasLink: false,
      keywords: ['스팸메일', '학습예측', '인간최종확인', '절충안'],
      clusterId: 'creative', clusterName: '창의적 대안·절충 탐구',
      summary: '스팸 메일 분류로 학습·예측을 구분하고 인간 최종 확인 절차를 절충안으로 제시',
      qaPairs: [
        { header: '1️⃣ [핵심 개념] 이해 수준', value: 'B. 개념은 알겠으나 실생활 사례나 작동 원리가 헷갈린다', category: 'core' },
        { header: '2️⃣ [꼬리물기 B-1] 헷갈린 개념', value: '학습과 예측의 경계가 교과서 그림에서 비슷해 보여서 구분 기준이 헷갈렸음.', category: 'followup' },
        { header: '3️⃣ [꼬리물기 B-2] 헷갈린 이유', value: '스팸 메일 필터처럼 과거 데이터를 학습해 미래 메일을 예측 분류하는 예시를 들으면 더 명확할 것 같음.', category: 'followup' },
        { header: '4️⃣ [토의 입장]', value: '조건부 찬성(안전장치·기준 보완)', category: 'discussion' },
        { header: '5️⃣ [토의 주장]', value: '인간의 생물학적 지능과 똑같지는 않더라도 특정 영역의 문제 해결 지능으로 인정하고 검증 절차를 두어야 함.', category: 'discussion' },
        { header: '6️⃣ [토의 확장]', value: '의료·자율주행 분야에서는 인간 최종 확인 절차를 필수로 두는 절충안을 제안함.', category: 'discussion' }
      ]
    },
    {
      rowNumber: 9, timeLabel: '12/05 09:36', grade: '1학년', classNum: '1반', gradeClass: '1학년 1반',
      respondent: '자율주행러',
      rawTools: '자율주행, AI 윤리·책임, 지식 표현·추론', tools: ['자율주행', 'AI 윤리·책임', '지식 표현·추론'],
      situation: '12쪽 자율주행 자동차 좌회전·직진 의사결정 분석', details: '사고 책임 소재 불명확으로 설명 가능성·안전 규제 우선',
      discussionStance: '신중·규제 우선(한계·위험 관리 우선)', hasDiscussion: true, followUpCount: 2,
      usageStatus: '신중·규제 우선(한계·위험 관리 우선)', usageTier: 'high', resourceLink: '', hasLink: false,
      keywords: ['설명가능성', '운전자개입', '자율주행', '안전규제'],
      clusterId: 'discussion_con', clusterName: '토의: 신중·규제·우려',
      summary: '12쪽 자율주행 의사결정 사례와 연계해 설명 가능성 및 운전자 개입 기준을 제기함',
      qaPairs: [
        { header: '1️⃣ [핵심 개념] 이해 수준', value: 'A. 개념과 원리를 사례를 들어 명확히 설명할 수 있다', category: 'core' },
        { header: '2️⃣ [꼬리물기 A-1] 원리·사례 근거', value: '12쪽 자율주행 자동차가 좌회전과 직진 사이에서 자전거 보행자를 인식해 의사결정하는 것이 지능 시스템의 대표 사례임.', category: 'followup' },
        { header: '3️⃣ [꼬리물기 A-2] 한계·반례', value: '악천후로 센서 인식이 흐려지거나 도로 표지판이 훼손된 반례 상황에서는 추론 오류가 발생할 수 있음.', category: 'followup' },
        { header: '4️⃣ [토의 입장]', value: '신중·규제 우선(한계·위험 관리 우선)', category: 'discussion' },
        { header: '5️⃣ [토의 주장]', value: '모방 능력만으로 지능을 인정하면 자율주행 사고 시 책임 소재가 불명확해지므로 설명 가능성과 안전 규제가 우선되어야 함.', category: 'discussion' },
        { header: '6️⃣ [토의 확장]', value: '완전 자율주행 전 단계에서는 운전자 개입 알림 기준을 어떻게 정해야 할까?', category: 'discussion' }
      ]
    },
    {
      rowNumber: 10, timeLabel: '12/05 09:40', grade: '1학년', classNum: '2반', gradeClass: '1학년 2반',
      respondent: '코딩초보',
      rawTools: '인간 지능, 문제 해결, 생성형 AI', tools: ['인간 지능', '문제 해결', '생성형 AI'],
      situation: '생성 지능과 문제 해결 연결 이해', details: '실제 학습과 생활 문제를 해결하면 지능적 존재로 볼 수 있음',
      discussionStance: '찬성(적극 인정·도입 우선)', hasDiscussion: true, followUpCount: 2,
      usageStatus: '찬성(적극 인정·도입 우선)', usageTier: 'medium', resourceLink: '', hasLink: false,
      keywords: ['생성지능', '감정모방', '문제해결', '식물성장일지'],
      clusterId: 'concept', clusterName: '핵심 개념·원리 이해',
      summary: '생성·문제 해결 지능의 연결을 질문하고 감정 모방과 실제 감정의 구별을 제안함',
      qaPairs: [
        { header: '1️⃣ [핵심 개념] 이해 수준', value: 'C. 용어가 낯설어 기초 개념부터 다시 확인이 필요하다', category: 'core' },
        { header: '2️⃣ [꼬리물기 C-1] 낯선 용어', value: '생성 지능과 문제 해결 지능이 어떻게 이어지는지 처음 접해서 어렵게 느껴짐.', category: 'followup' },
        { header: '3️⃣ [꼬리물기 C-2] 희망 예시', value: '식물 성장 일지 작성 예시처럼 학생이 직접 AI로 아이디어를 생성해보는 짧은 체험이 있으면 좋겠음.', category: 'followup' },
        { header: '4️⃣ [토의 입장]', value: '찬성(적극 인정·도입 우선)', category: 'discussion' },
        { header: '5️⃣ [토의 주장]', value: '사람처럼 보이도록 설계된 대화형 AI가 실제로 학습과 생활 문제를 해결해 준다면 지능적 존재로 볼 수 있다고 생각함.', category: 'discussion' },
        { header: '6️⃣ [토의 확장]', value: '기계가 감정을 흉내 내는 것과 진짜 느끼는 것은 어떻게 구별할 수 있을까?', category: 'discussion' }
      ]
    }
  ];

  function buildDemoPayload(cases, opts) {
    const o = opts || {};
    const filterGrade = o.grade || 'all';
    const filterClass = o.classNum || 'all';
    const gradeSet = Array.from(new Set(cases.map(c => c.grade).filter(Boolean))).sort();
    const classSet = Array.from(new Set(cases.map(c => c.classNum).filter(Boolean))).sort();

    const scoped = cases.filter(c => {
      if (filterGrade !== 'all' && c.grade !== filterGrade) return false;
      if (filterClass !== 'all' && c.classNum !== filterClass) return false;
      return true;
    });

    const total = scoped.length;
    const conceptMap = {};
    const kwMap = {};
    const kwCasesMap = {};
    const clMap = {};
    const stanceMap = {};
    const branchMap = {};
    DEMO_CLUSTERS.forEach(c => clMap[c.id] = 0);
    let highCnt = 0, followUpCnt = 0, discCnt = 0, linkCnt = 0;

    scoped.forEach(c => {
      if (c.usageTier === 'high') highCnt++;
      if ((c.followUpCount || 0) >= 1) followUpCnt++;
      if (c.hasDiscussion) discCnt++;
      if (c.hasLink) linkCnt++;
      if (c.discussionStance) stanceMap[c.discussionStance] = (stanceMap[c.discussionStance] || 0) + 1;

      const seenBr = new Set();
      (c.qaPairs || []).forEach(p => {
        if (p.category === 'followup' && !seenBr.has(p.header)) {
          seenBr.add(p.header);
          branchMap[p.header] = (branchMap[p.header] || 0) + 1;
        }
      });

      clMap[c.clusterId] = (clMap[c.clusterId] || 0) + 1;
      c.tools.forEach(t => conceptMap[t] = (conceptMap[t] || 0) + 1);
      c.keywords.forEach(k => {
        kwMap[k] = (kwMap[k] || 0) + 1;
        if (!kwCasesMap[k]) kwCasesMap[k] = [];
        kwCasesMap[k].push(c);
      });
    });

    const topConcepts = Object.entries(conceptMap).sort((a,b) => b[1]-a[1]).map(([name, count]) => ({ name, count, share: total ? Math.round(count/total*100) : 0 }));
    const discussionStanceStats = Object.entries(stanceMap).sort((a,b) => b[1]-a[1]).map(([name, count]) => ({ name, count, share: total ? Math.round(count/total*100) : 0 }));
    const followUpBranchStats = Object.entries(branchMap).sort((a,b) => b[1]-a[1]).map(([question, count]) => ({ question, count, share: total ? Math.round(count/total*100) : 0 }));
    const wordCloud = Object.entries(kwMap).sort((a,b) => b[1]-a[1]).map(([word, count]) => ({ word, count }));
    const mainstream = new Set(wordCloud.slice(0, 5).map(w => w.word));
    const edgeCaseKeywords = Object.entries(kwCasesMap)
      .filter(([w, list]) => !mainstream.has(w) && list.length === 1)
      .map(([w, list]) => {
        const s = list[0];
        return {
          word: w,
          count: list.length,
          rarityPct: total ? Math.max(1, Math.round(list.length / total * 100)) : 0,
          sampleRespondent: s.respondent,
          sampleTools: s.rawTools,
          sampleCluster: s.clusterName,
          sampleSummary: s.summary,
          sampleLink: s.resourceLink
        };
      })
      .slice(0, 12);

    const clusterStats = DEMO_CLUSTERS.map(c => {
      const members = scoped.filter(x => x.clusterId === c.id);
      const localKw = {};
      members.forEach(m => m.keywords.forEach(k => localKw[k] = (localKw[k] || 0) + 1));
      return {
        ...c,
        count: clMap[c.id],
        share: total ? Math.round(clMap[c.id] / total * 100) : 0,
        topKeywords: Object.entries(localKw).sort((a,b)=>b[1]-a[1]).slice(0,4).map(x=>x[0])
      };
    }).sort((a,b) => b.count - a.count);

    const followUpRate = total ? Math.round(followUpCnt / total * 100) : 0;
    const discussionRate = total ? Math.round(discCnt / total * 100) : 0;
    const highRate = total ? Math.round(highCnt / total * 100) : 0;
    const topStance = discussionStanceStats[0];

    return {
      spreadsheetTitle: '교과서 연계 설문·토의 실시간 시트 (프리뷰)',
      spreadsheetUrl: '#',
      activeSheetName: '설문응답',
      lessonMeta: DEMO_LESSON_META,
      hasGradeClass: true,
      availableGrades: gradeSet,
      availableClasses: classSet,
      selectedGrade: filterGrade,
      selectedClass: filterClass,
      liveVersion: String(total),
      geminiEnabled: false,
      updatedAt: '2026-12-05 09:40:00 (교과 프리뷰)',
      clustersMeta: DEMO_CLUSTERS,
      cases: scoped.slice().reverse(),
      stats: {
        totalResponses: total,
        uniqueTools: topConcepts.length,
        uniqueConcepts: topConcepts.length,
        highUsageCount: highCnt,
        highUsageRate: highRate,
        followUpRate,
        discussionRate,
        linkCount: linkCnt,
        linkShareRate: 0,
        topTools: topConcepts.slice(0, 10),
        topConcepts: topConcepts.slice(0, 10),
        discussionStanceStats,
        followUpBranchStats,
        wordCloud,
        edgeCaseKeywords,
        clusterStats,
        timeline: scoped.map((c, idx) => ({ label: c.timeLabel.slice(6), count: 1, cumulative: idx + 1 })),
        executiveSummary: {
          headline: total
            ? `교과서(${DEMO_LESSON_META.pageRange}) 연계 설문에 총 ${total}명이 참여했으며, '${clusterStats[0].name}'(${clusterStats[0].share}%) 중심의 사고 흐름이 두드러집니다.`
            : '선택한 학년/반 범위의 응답이 아직 없습니다.',
          bullets: total ? [
            `가장 많이 언급된 교과 개념은 ${topConcepts[0]?.name || '-'} · ${topConcepts[1]?.name || '-'}이며, 꼬리물기 응답률은 ${followUpRate}%, 토의 참여율은 ${discussionRate}%입니다.`,
            topStance ? `토의 입장 분포에서는 '${topStance.name}'(${topStance.share}%, ${topStance.count}명)이 가장 높은 비중을 보였습니다.` : '',
            `핵심 키워드 [${wordCloud.slice(0,5).map(w=>w.word).join(', ')}]와 엣지케이스 질문(${edgeCaseKeywords.length}건)을 수업 중 즉석 토의 발문으로 활용할 수 있습니다.`
          ].filter(Boolean) : ['다른 학년/반을 선택하거나 새 응답을 등록해 주세요.'],
          highlights: scoped.slice(0, 3).map(c => ({
            respondent: c.respondent,
            tools: c.tools.slice(0, 2).join(', '),
            clusterName: c.clusterName,
            summary: c.summary,
            resourceLink: c.resourceLink
          }))
        }
      }
    };
  }

  window.__LOCAL_CASES__ = [...INITIAL_CASES];
  window.__LOCAL_DEMO_DATA__ = buildDemoPayload(window.__LOCAL_CASES__);

  // 프리뷰 환경에서도 학년/반 드롭다운 필터링이 즉시 동작하도록 fetchDashboardData 래핑
  window.addEventListener('DOMContentLoaded', () => {
    const origFetch = window.fetchDashboardData;
    window.fetchDashboardData = function(showNotify) {
      if (typeof google === 'undefined' || !google.script || !google.script.run) {
        window.__LOCAL_DEMO_DATA__ = buildDemoPayload(window.__LOCAL_CASES__, {
          grade: selectedGrade,
          classNum: selectedClass
        });
      }
      return origFetch(showNotify);
    };
  });

  window.__LOCAL_DEMO_SUBMIT__ = function(payload) {
    const combined = [payload.coreAnswer, payload.followUpReason, payload.followUpApply, payload.discussionStance, payload.discussionArgument, payload.discussionCounter].join(' ').toLowerCase();
    let best = DEMO_CLUSTERS[0];
    let bestScore = -1;
    DEMO_CLUSTERS.forEach(c => {
      let sc = 0;
      c.keywords.forEach(k => { if (combined.includes(k)) sc++; });
      if (sc > bestScore) { bestScore = sc; best = c; }
    });
    const kws = (payload.followUpReason + ' ' + payload.discussionArgument).split(/\s+/).filter(w => w.length >= 2).slice(0, 4);
    const newCase = {
      rowNumber: window.__LOCAL_CASES__.length + 2,
      timeLabel: '방금 전',
      grade: payload.grade || '1학년',
      classNum: payload.classNum || '1반',
      gradeClass: [payload.grade || '1학년', payload.classNum || '1반'].filter(Boolean).join(' '),
      respondent: payload.respondent,
      rawTools: kws.slice(0, 2).join(', ') || '교과 탐구',
      tools: kws.slice(0, 2).length ? kws.slice(0, 2) : ['교과 핵심 개념'],
      situation: payload.followUpReason,
      details: payload.discussionArgument || payload.followUpApply,
      discussionStance: payload.discussionStance,
      hasDiscussion: Boolean(payload.discussionStance || payload.discussionArgument),
      followUpCount: payload.followUpReason ? 2 : 1,
      usageStatus: payload.discussionStance || '기본 참여',
      usageTier: (payload.followUpReason && payload.discussionArgument) ? 'high' : 'medium',
      resourceLink: '',
      hasLink: false,
      keywords: Array.from(new Set(kws)),
      clusterId: best.id,
      clusterName: best.name,
      summary: `${payload.followUpReason} · 토의: ${payload.discussionArgument || payload.discussionStance}`.slice(0, 68),
      qaPairs: [
        { header: '1️⃣ [핵심 개념]', value: payload.coreAnswer, category: 'core' },
        { header: '2️⃣ [꼬리물기]', value: payload.followUpReason, category: 'followup' },
        ...(payload.followUpApply ? [{ header: '3️⃣ [꼬리물기 심화]', value: payload.followUpApply, category: 'followup' }] : []),
        ...(payload.discussionStance ? [{ header: '4️⃣ [토의 입장]', value: payload.discussionStance, category: 'discussion' }] : []),
        ...(payload.discussionArgument ? [{ header: '5️⃣ [토의 주장]', value: payload.discussionArgument, category: 'discussion' }] : []),
        ...(payload.discussionCounter ? [{ header: '6️⃣ [토의 확장]', value: payload.discussionCounter, category: 'discussion' }] : [])
      ]
    };
    window.__LOCAL_CASES__.push(newCase);
    window.__LOCAL_DEMO_DATA__ = buildDemoPayload(window.__LOCAL_CASES__, { grade: selectedGrade, classNum: selectedClass });
    appData = window.__LOCAL_DEMO_DATA__;
    populateScopeDropdowns(appData);
    renderAll();
    showToast('✅ [프리뷰] 새 학생 응답이 등록되어 토의·워드클라우드가 즉시 갱신되었습니다!');
  };
</script>
"""
    html = html.replace("<?!= include('Scripts'); ?>", demo_bootstrap + "\n" + scripts)
    PREVIEW_HTML.write_text(html, encoding="utf-8")
    return PREVIEW_HTML


if __name__ == "__main__":
    preview = build_local_preview_html()
    print(f"Built Curriculum Preview: {preview}")
