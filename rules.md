# Rules & Knowledge Base
> 마지막 업데이트: 2026-05-20 00:49
> 총 문서 수: 10개 | 소스: Dummy Confluence Data

## 목차 (Table of Contents)
- **기술 가이드** (2개): 개발 환경 설정 가이드 (Mac/Windows), 내부 REST API 사용 가이드
- **업무 프로세스** (1개): 코드 리뷰 프로세스 및 가이드라인
- **인사/조직** (2개): 신입사원 온보딩 가이드, 채용 프로세스 가이드 (채용담당자용)
- **정책/규정** (2개): 비용 처리 및 법인카드 사용 규정, 정보보안 정책 v2.1
- **프로젝트 관리** (2개): 2024년 프로덕트 로드맵, OKR 2024 Q1 - 개발팀
- **회의록** (1개): 주간 팀 미팅 - 2024.03.15

## 카테고리별 핵심 정리

### 기술 가이드
- 개발 환경: Git 2.40+, Docker Desktop, Node.js 20 LTS, Python 3.11+ 필수
- .env 파일은 절대 Git 커밋 금지
- 로컬 서버: 
- API 인증: Bearer 토큰 (POST /auth/token으로 발급, 만료 1시간)
- Rate Limit: 일반 100req/min, 관리자 500req/min

### 업무 프로세스
- PR 규모: 파일 10개 이내, 500줄 이하 권장
- PR 형식: [feat/fix/refactor/docs] 제목
- 리뷰어: 최소 2명 (팀 리드 필수 포함)
- 리뷰 기한: 24시간 이내 (긴급: 4시간)
- 머지: LGTM 2개 + CI 통과 + Squash merge

### 인사/조직
- 연차: 1년 미만 15일, 1년 이상 20일
- 식대: 월 20만원 (복지카드)
- 교육비: 연 200만원 한도
- 재택근무: 주 2회 (팀장 승인)

### 정책/규정
- 비밀번호: 12자 이상, 90일 주기 변경, MFA 필수
- 보안 사고 신고: security@company.com (30분 내 초기 대응)
- 비용 처리: 지출 후 7일 이내 영수증 제출
- 법인카드 개인 사용 절대 금지

### 프로젝트 관리
- 2024 주요 목표: MAU 10만, ARR M, 엔터프라이즈 10개사
- CI/CD 빌드 시간 목표: 10분 이하
- 코드 커버리지: 80% 이상 유지

## 빠른 참조 (Quick Reference)
| 항목 | 내용 | 연락처 |
|------|------|--------|
| IT 지원 | 계정/장비 문제 | it-support@company.com |
| 인사팀 | 온보딩/인사 | hr@company.com |
| 재무팀 | 비용/법인카드 | finance@company.com (내선 1234) |
| 보안팀 | 보안 사고 | security@company.com |
| 회식비 한도 | 1인 5만원 | 팀장 사전 승인 |
| 출장 식비 | 일 3만원 | 영수증 필수 |

## 문서 인덱스
| 제목 | 카테고리 | URL |
|------|----------|-----|
| 개발 환경 설정 가이드 (Mac/Windows) | 기술 가이드 | https://mycompany.atlassian.net/wiki/spaces/TECH/pages/p002 |
| 내부 REST API 사용 가이드 | 기술 가이드 | https://mycompany.atlassian.net/wiki/spaces/TECH/pages/p007 |
| 코드 리뷰 프로세스 및 가이드라인 | 업무 프로세스 | https://mycompany.atlassian.net/wiki/spaces/TECH/pages/p003 |
| 신입사원 온보딩 가이드 | 인사/조직 | https://mycompany.atlassian.net/wiki/spaces/HR/pages/p001 |
| 채용 프로세스 가이드 (채용담당자용) | 인사/조직 | https://mycompany.atlassian.net/wiki/spaces/HR/pages/p008 |
| 정보보안 정책 v2.1 | 정책/규정 | https://mycompany.atlassian.net/wiki/spaces/POLICY/pages/p006 |
| 비용 처리 및 법인카드 사용 규정 | 정책/규정 | https://mycompany.atlassian.net/wiki/spaces/POLICY/pages/p010 |
| 2024년 프로덕트 로드맵 | 프로젝트 관리 | https://mycompany.atlassian.net/wiki/spaces/PROD/pages/p004 |
| OKR 2024 Q1 - 개발팀 | 프로젝트 관리 | https://mycompany.atlassian.net/wiki/spaces/PROD/pages/p009 |
| 주간 팀 미팅 - 2024.03.15 | 회의록 | https://mycompany.atlassian.net/wiki/spaces/TEAM/pages/p005 |
