"""
Dummy Confluence Data Generator
================================
테스트용 더미 Confluence 페이지 데이터를 생성합니다.
다양한 형식(HTML, 마크다운 스타일 텍스트)의 문서 10개를 생성합니다.

실행: python create_dummy_confluence.py
"""

import json
from pathlib import Path
from datetime import datetime, timedelta
import random

OUTPUT_DIR = Path(__file__).parent / "dummy_data"
OUTPUT_DIR.mkdir(exist_ok=True)

BASE_URL = "https://mycompany.atlassian.net/wiki/spaces"

PAGES = [
    {
        "id": "p001",
        "title": "신입사원 온보딩 가이드",
        "space_key": "HR",
        "is_html": True,
        "url": f"{BASE_URL}/HR/pages/p001",
        "last_updated": (datetime.now() - timedelta(days=10)).isoformat(),
        "content": """
<h1>신입사원 온보딩 가이드</h1>
<p>우리 회사에 오신 것을 환영합니다! 이 가이드는 입사 첫 주에 필요한 모든 정보를 담고 있습니다.</p>

<h2>첫째 날 체크리스트</h2>
<ul>
  <li>인사팀에서 사원증 및 노트북 수령</li>
  <li>이메일 계정 활성화 (IT 팀 연락: it-support@company.com)</li>
  <li>Slack, Jira, Confluence 계정 설정</li>
  <li>보안 서약서 서명</li>
  <li>팀 소개 미팅 참석</li>
</ul>

<h2>복리후생 안내</h2>
<ul>
  <li><strong>연차:</strong> 입사 1년 미만 15일, 1년 이상 20일</li>
  <li><strong>의료보험:</strong> 4대보험 전액 지원</li>
  <li><strong>식대:</strong> 월 20만원 지원 (복지카드로 지급)</li>
  <li><strong>교육비:</strong> 연간 200만원 한도 지원</li>
  <li><strong>재택근무:</strong> 주 2회 가능 (팀장 승인 필요)</li>
</ul>

<h2>주요 연락처</h2>
<table>
  <tr><th>부서</th><th>담당자</th><th>이메일</th></tr>
  <tr><td>인사팀</td><td>김지영</td><td>hr@company.com</td></tr>
  <tr><td>IT 지원</td><td>이민준</td><td>it-support@company.com</td></tr>
  <tr><td>총무팀</td><td>박소연</td><td>admin@company.com</td></tr>
</table>

<h2>첫 달 목표</h2>
<p>입사 후 첫 달은 아래 항목을 완료해야 합니다:</p>
<ol>
  <li>부서별 업무 파악 및 팀원 인사</li>
  <li>사내 시스템 교육 이수 (LMS에서 필수 교육 3개)</li>
  <li>30-60-90일 업무 계획서 제출 (직속 상사에게)</li>
</ol>
""",
    },
    {
        "id": "p002",
        "title": "개발 환경 설정 가이드 (Mac/Windows)",
        "space_key": "TECH",
        "is_html": True,
        "url": f"{BASE_URL}/TECH/pages/p002",
        "last_updated": (datetime.now() - timedelta(days=5)).isoformat(),
        "content": """
<h1>개발 환경 설정 가이드</h1>
<p>이 문서는 신규 개발자가 개발 환경을 설정하는 방법을 단계별로 안내합니다.</p>

<h2>필수 설치 도구</h2>
<h3>공통</h3>
<ul>
  <li>Git 2.40 이상</li>
  <li>Docker Desktop 최신 버전</li>
  <li>VS Code (권장 확장 목록: ESLint, Prettier, GitLens)</li>
  <li>Node.js 20 LTS</li>
  <li>Python 3.11 이상</li>
</ul>

<h2>환경 변수 설정</h2>
<p>프로젝트 루트에 <code>.env</code> 파일을 생성하세요:</p>
<pre>
DATABASE_URL=postgresql://localhost:5432/mydb
REDIS_URL=redis://localhost:6379
API_BASE_URL=https://api.company.com
SECRET_KEY=your-secret-key-here
</pre>
<p><strong>주의:</strong> .env 파일은 절대 Git에 커밋하지 마세요!</p>

<h2>로컬 서버 실행</h2>
<ol>
  <li>저장소 클론: <code>git clone https://github.com/company/main-app.git</code></li>
  <li>의존성 설치: <code>npm install</code></li>
  <li>DB 마이그레이션: <code>npm run db:migrate</code></li>
  <li>개발 서버 시작: <code>npm run dev</code></li>
</ol>

<h2>자주 발생하는 문제</h2>
<h3>포트 충돌</h3>
<p>3000번 포트 사용 중일 경우: <code>PORT=3001 npm run dev</code></p>

<h3>Docker 권한 오류 (Linux)</h3>
<p><code>sudo usermod -aG docker $USER</code> 후 재로그인</p>
""",
    },
    {
        "id": "p003",
        "title": "코드 리뷰 프로세스 및 가이드라인",
        "space_key": "TECH",
        "is_html": False,
        "url": f"{BASE_URL}/TECH/pages/p003",
        "last_updated": (datetime.now() - timedelta(days=3)).isoformat(),
        "content": """코드 리뷰 프로세스 및 가이드라인

목적
====
코드 품질을 높이고 지식을 공유하며 버그를 조기에 발견하기 위한 코드 리뷰 프로세스입니다.

PR 제출 규칙
============
1. PR 크기: 변경 파일 10개 이내, 변경 라인 500줄 이하 권장
2. PR 제목: [feat/fix/refactor/docs] 간결한 설명 형식 사용
3. PR 설명: 변경 이유, 테스트 방법, 스크린샷(UI 변경 시) 포함 필수
4. 셀프 리뷰: 제출 전 본인이 먼저 변경사항 검토
5. 테스트: 단위 테스트 커버리지 80% 이상 유지

리뷰어 배정
===========
- 최소 리뷰어 수: 2명
- 팀 리드: 항상 포함
- 도메인 전문가: 해당 영역 담당자 포함
- 리뷰 기한: PR 제출 후 24시간 이내 (긴급: 4시간)

리뷰 기준
=========
체크리스트:
- [ ] 비즈니스 로직이 올바른가?
- [ ] 엣지 케이스가 처리되었는가?
- [ ] 보안 취약점은 없는가?
- [ ] 성능에 영향은 없는가?
- [ ] 코드가 이해하기 쉬운가?
- [ ] 테스트가 충분한가?

승인 기준
=========
- LGTM 2개 이상 획득 시 머지 가능
- 모든 CI/CD 체크 통과 필수
- Conflict 해결 후 머지

머지 방법
=========
- Squash and merge 사용 (커밋 이력 정리)
- 머지 후 브랜치 자동 삭제 설정 권장
""",
    },
    {
        "id": "p004",
        "title": "2024년 프로덕트 로드맵",
        "space_key": "PROD",
        "is_html": True,
        "url": f"{BASE_URL}/PROD/pages/p004",
        "last_updated": (datetime.now() - timedelta(days=15)).isoformat(),
        "content": """
<h1>2024년 프로덕트 로드맵</h1>
<p>이 문서는 2024년도 제품 개발 계획을 설명합니다. 분기별 목표와 주요 마일스톤을 포함합니다.</p>

<h2>Q1 (1월~3월): 기반 구축</h2>
<ul>
  <li>사용자 인증 시스템 개선 (SSO 도입)</li>
  <li>대시보드 UI/UX 리뉴얼</li>
  <li>API 응답 속도 30% 개선</li>
  <li>모바일 앱 iOS/Android 배포</li>
</ul>
<p><strong>KPI:</strong> MAU 10만 달성, 앱 스토어 평점 4.5 이상</p>

<h2>Q2 (4월~6월): 기능 확장</h2>
<ul>
  <li>AI 추천 엔진 도입 (Claude API 활용)</li>
  <li>팀 협업 기능 (실시간 편집, 댓글)</li>
  <li>데이터 분석 대시보드 v2</li>
  <li>엔터프라이즈 플랜 출시</li>
</ul>
<p><strong>KPI:</strong> 엔터프라이즈 고객 10개사 확보, ARR $1M 달성</p>

<h2>Q3 (7월~9월): 글로벌 확장</h2>
<ul>
  <li>영어, 일본어 다국어 지원</li>
  <li>해외 결제 시스템 연동 (Stripe)</li>
  <li>GDPR/개인정보 컴플라이언스</li>
  <li>일본 시장 진출</li>
</ul>

<h2>Q4 (10월~12월): 최적화</h2>
<ul>
  <li>성능 최적화 및 기술 부채 해소</li>
  <li>고객 성공 프로그램 런칭</li>
  <li>2025년 전략 수립</li>
</ul>

<h2>리스크 및 의존성</h2>
<table>
  <tr><th>리스크</th><th>영향도</th><th>대응방안</th></tr>
  <tr><td>외부 API 의존성</td><td>높음</td><td>폴백 시스템 구축</td></tr>
  <tr><td>인력 부족</td><td>중간</td><td>Q2부터 채용 시작</td></tr>
</table>
""",
    },
    {
        "id": "p005",
        "title": "주간 팀 미팅 - 2024.03.15",
        "space_key": "TEAM",
        "is_html": False,
        "url": f"{BASE_URL}/TEAM/pages/p005",
        "last_updated": (datetime.now() - timedelta(days=7)).isoformat(),
        "content": """주간 팀 미팅 회의록

날짜: 2024년 3월 15일 (금)
시간: 오후 2:00 ~ 3:00
참석자: 김철수(팀장), 이영희, 박민수, 정수진, 최동훈

진행 상황 공유
==============

이영희:
- 사용자 인증 모듈 개발 완료, QA 팀에 전달
- 다음 주 SSO 연동 시작 예정

박민수:
- 대시보드 UI 디자인 최종 확정, 개발 착수
- 피그마 링크: (내부 공유)

정수진:
- API 성능 테스트 결과: 평균 응답시간 320ms → 195ms (39% 개선)
- 추가 최적화 여지 있음, 캐싱 전략 검토 중

최동훈:
- iOS 앱 심사 제출 완료, 3~5 영업일 소요 예상
- Android는 다음 주 제출 예정

논의 사항
=========
1. 엔터프라이즈 플랜 가격 정책
   - 월 $99/user vs 연간 $79/user 논의
   - 결론: 영업팀과 추가 협의 필요 (3/20까지)

2. AI 추천 엔진 기술 스택
   - Claude API 활용 결정 (만장일치)
   - PoC 2주 내 완료 목표

액션 아이템
===========
- 이영희: QA 완료 후 스테이징 배포 (3/18까지)
- 박민수: 대시보드 개발 1차 버전 (3/29까지)
- 김철수: 엔터프라이즈 가격 정책 영업팀 미팅 (3/20)
- 최동훈: Android 앱 제출 (3/19까지)

다음 미팅
=========
2024년 3월 22일 (금) 오후 2:00
""",
    },
    {
        "id": "p006",
        "title": "정보보안 정책 v2.1",
        "space_key": "POLICY",
        "is_html": True,
        "url": f"{BASE_URL}/POLICY/pages/p006",
        "last_updated": (datetime.now() - timedelta(days=30)).isoformat(),
        "content": """
<h1>정보보안 정책 v2.1</h1>
<p>시행일: 2024년 1월 1일 | 작성: 보안팀 | 승인: CTO</p>

<h2>1. 비밀번호 정책</h2>
<ul>
  <li>최소 12자 이상 (영문 대/소문자, 숫자, 특수문자 조합)</li>
  <li>90일마다 변경 의무</li>
  <li>이전 5개 비밀번호 재사용 금지</li>
  <li>모든 업무 시스템에 MFA 필수 적용</li>
</ul>

<h2>2. 데이터 분류 및 취급</h2>
<table>
  <tr><th>등급</th><th>예시</th><th>취급 방법</th></tr>
  <tr><td>극비</td><td>고객 개인정보, 결제정보</td><td>암호화 저장, 접근 로그 필수</td></tr>
  <tr><td>기밀</td><td>영업 전략, 계약서</td><td>내부 시스템에서만 접근</td></tr>
  <tr><td>내부</td><td>사내 문서, 코드</td><td>사내망에서만 접근</td></tr>
  <tr><td>공개</td><td>마케팅 자료</td><td>제한 없음</td></tr>
</table>

<h2>3. 접근 제어</h2>
<ul>
  <li>최소 권한 원칙(Principle of Least Privilege) 적용</li>
  <li>퇴직/이직 시 24시간 이내 모든 접근 권한 회수</li>
  <li>외부 공유 링크 사용 시 팀장 승인 필수</li>
  <li>개인 기기로 업무 데이터 접근 시 MDM 등록 필수</li>
</ul>

<h2>4. 인시던트 대응</h2>
<ol>
  <li>보안 사고 발생 즉시 security@company.com 신고</li>
  <li>보안팀이 30분 내 초기 대응</li>
  <li>72시간 내 영향 범위 파악 및 보고서 작성</li>
  <li>사후 Review 및 재발 방지 대책 수립</li>
</ol>

<h2>5. 처벌 규정</h2>
<p>본 정책 위반 시 경위서 제출, 재발 시 인사위원회 회부 가능.</p>
""",
    },
    {
        "id": "p007",
        "title": "내부 REST API 사용 가이드",
        "space_key": "TECH",
        "is_html": False,
        "url": f"{BASE_URL}/TECH/pages/p007",
        "last_updated": (datetime.now() - timedelta(days=2)).isoformat(),
        "content": """내부 REST API 사용 가이드

개요
====
이 문서는 우리 회사 내부 API를 사용하는 방법을 설명합니다.
Base URL: https://api.company.com/v1

인증
====
모든 API 요청에 Bearer 토큰 필요:
  Authorization: Bearer {your_token}

토큰 발급: POST /auth/token
  Body: {"email": "user@company.com", "password": "..."}
  Response: {"token": "...", "expires_in": 3600}

주요 엔드포인트
===============

사용자 관련
-----------
GET    /users          - 사용자 목록 조회
GET    /users/{id}     - 특정 사용자 조회
POST   /users          - 사용자 생성
PUT    /users/{id}     - 사용자 수정
DELETE /users/{id}     - 사용자 삭제 (관리자 전용)

프로젝트 관련
-------------
GET    /projects              - 프로젝트 목록
POST   /projects              - 프로젝트 생성
GET    /projects/{id}/members - 프로젝트 멤버
POST   /projects/{id}/members - 멤버 추가

에러 코드
=========
400 Bad Request    - 잘못된 요청 파라미터
401 Unauthorized   - 인증 실패 (토큰 만료 또는 없음)
403 Forbidden      - 권한 없음
404 Not Found      - 리소스 없음
429 Too Many Req.  - Rate limit 초과 (분당 100회)
500 Server Error   - 서버 오류 (보안팀 즉시 신고)

Rate Limiting
=============
- 일반 사용자: 분당 100 요청
- 관리자: 분당 500 요청
- 초과 시 429 반환, X-RateLimit-Reset 헤더에 초기화 시간

요청 예시 (Python)
==================
import requests

headers = {"Authorization": "Bearer YOUR_TOKEN"}
response = requests.get("https://api.company.com/v1/users", headers=headers)
users = response.json()
""",
    },
    {
        "id": "p008",
        "title": "채용 프로세스 가이드 (채용담당자용)",
        "space_key": "HR",
        "is_html": True,
        "url": f"{BASE_URL}/HR/pages/p008",
        "last_updated": (datetime.now() - timedelta(days=20)).isoformat(),
        "content": """
<h1>채용 프로세스 가이드</h1>
<p>채용담당자와 면접관을 위한 채용 프로세스 안내서입니다.</p>

<h2>채용 단계</h2>
<ol>
  <li><strong>서류 검토:</strong> 제출 후 5 영업일 이내</li>
  <li><strong>1차 면접:</strong> 인사팀 문화 적합성 면접 (30분, 화상)</li>
  <li><strong>2차 면접:</strong> 직무 기술 면접 (60분, 현장)</li>
  <li><strong>3차 면접:</strong> 임원 면접 (30분, 시니어급 이상만)</li>
  <li><strong>레퍼런스 체크:</strong> 최종 합격 전 2~3명</li>
  <li><strong>처우 협의 및 오퍼:</strong> 합격 결정 후 3 영업일 이내</li>
</ol>

<h2>면접관 가이드라인</h2>
<ul>
  <li>질문 목록은 반드시 사전에 공유 (면접 전날까지)</li>
  <li>불법 질문 금지: 나이, 혼인 여부, 임신 계획, 종교, 출신지역</li>
  <li>면접 후 72시간 이내 평가서 제출 필수</li>
  <li>평가 기준: 직무 역량(40%), 성장 가능성(30%), 문화 적합성(30%)</li>
</ul>

<h2>채용 예산</h2>
<table>
  <tr><th>직급</th><th>헤드헌터 수수료</th><th>채용 광고비</th></tr>
  <tr><td>사원/주임</td><td>연봉 15%</td><td>최대 50만원</td></tr>
  <tr><td>대리/과장</td><td>연봉 18%</td><td>최대 100만원</td></tr>
  <tr><td>차장 이상</td><td>연봉 20%</td><td>최대 200만원</td></tr>
</table>

<h2>합격/불합격 통보</h2>
<p>모든 지원자에게 결과 통보 의무 (합격: 전화+이메일, 불합격: 이메일)</p>
<p>불합격 사유는 구체적으로 명시하지 않음 (법적 리스크 방지)</p>
""",
    },
    {
        "id": "p009",
        "title": "OKR 2024 Q1 - 개발팀",
        "space_key": "PROD",
        "is_html": False,
        "url": f"{BASE_URL}/PROD/pages/p009",
        "last_updated": (datetime.now() - timedelta(days=45)).isoformat(),
        "content": """OKR 2024 Q1 - 개발팀

작성일: 2024년 1월 2일
담당: 개발팀 전체

목표 1 (Objective 1): 제품 안정성 강화
========================================

KR 1.1: 서비스 가동률 99.9% 달성 (현재 99.2%)
  - 달성 방법: 모니터링 고도화, 자동 복구 시스템
  - 현재 상태: 진행 중 (99.7% 달성)

KR 1.2: 평균 API 응답시간 200ms 이하 달성 (현재 320ms)
  - 달성 방법: 캐싱 도입, DB 쿼리 최적화
  - 현재 상태: 달성 (195ms)

KR 1.3: P1/P2 버그 24시간 내 해결율 90%
  - 달성 방법: 온콜 로테이션 정비, 런북 작성
  - 현재 상태: 미달 (75% - 런북 작성 미완료)

목표 2 (Objective 2): 개발 생산성 향상
========================================

KR 2.1: CI/CD 파이프라인 빌드 시간 50% 단축
  - 달성 방법: 캐싱 최적화, 병렬 빌드
  - 현재 상태: 달성 (18분 → 8분)

KR 2.2: 코드 커버리지 80% 이상 유지
  - 현재 상태: 진행 중 (76%)

KR 2.3: 주간 배포 횟수 3회 이상
  - 현재 상태: 달성 (평균 4.2회/주)

목표 3 (Objective 3): AI 기능 PoC 완료
========================================

KR 3.1: Claude API 기반 추천 엔진 PoC 개발
  - 현재 상태: 완료 (3/15)

KR 3.2: 내부 사용자 테스트 NPS 70 이상
  - 현재 상태: 진행 예정 (3/25~)

전체 달성률: 73%
""",
    },
    {
        "id": "p010",
        "title": "비용 처리 및 법인카드 사용 규정",
        "space_key": "POLICY",
        "is_html": True,
        "url": f"{BASE_URL}/POLICY/pages/p010",
        "last_updated": (datetime.now() - timedelta(days=60)).isoformat(),
        "content": """
<h1>비용 처리 및 법인카드 사용 규정</h1>
<p>시행일: 2024년 1월 1일 | 작성: 재무팀</p>

<h2>비용 처리 원칙</h2>
<ul>
  <li>업무 관련 비용만 처리 가능</li>
  <li>지출 발생 후 <strong>7일 이내</strong> 영수증 제출 (영수증 없으면 처리 불가)</li>
  <li>팀장 승인 필수 (50만원 이상은 이사 승인)</li>
</ul>

<h2>항목별 한도</h2>
<table>
  <tr><th>항목</th><th>1인 한도</th><th>비고</th></tr>
  <tr><td>회식/접대</td><td>1인 5만원</td><td>팀장 사전 승인</td></tr>
  <tr><td>출장 식비</td><td>일 3만원</td><td>영수증 필수</td></tr>
  <tr><td>택시</td><td>야간/긴급 시 허용</td><td>사유 기재 필수</td></tr>
  <tr><td>도서/교육</td><td>연 20만원</td><td>팀장 승인</td></tr>
  <tr><td>소모품</td><td>건당 10만원</td><td>구매 전 신청</td></tr>
</table>

<h2>법인카드 사용 규정</h2>
<ul>
  <li>법인카드는 반드시 업무 목적으로만 사용</li>
  <li>개인 구매 절대 금지 (발견 시 즉시 환급 및 징계)</li>
  <li>해외 사용 시 출장 전 재무팀 사전 신청</li>
  <li>분실 시 즉시 재무팀(finance@company.com) 신고</li>
</ul>

<h2>비용 처리 절차</h2>
<ol>
  <li>지출 발생</li>
  <li>영수증 보관 (원본 또는 사진)</li>
  <li>경비 처리 시스템(ERP) 신청 입력</li>
  <li>팀장 온라인 승인</li>
  <li>재무팀 검토 (3 영업일 이내)</li>
  <li>급여일 함께 지급</li>
</ol>

<h2>문의</h2>
<p>재무팀: finance@company.com | 내선 1234</p>
""",
    },
]


def main():
    data = {"pages": PAGES, "generated_at": datetime.now().isoformat()}
    output_file = OUTPUT_DIR / "pages.json"
    output_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"더미 데이터 생성 완료: {output_file}")
    print(f"총 {len(PAGES)}개 페이지:")
    for p in PAGES:
        print(f"  [{p['space_key']}] {p['title']}")


if __name__ == "__main__":
    main()
