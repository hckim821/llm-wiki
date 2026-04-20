# LLM Wiki Schema

이 문서는 LLM Wiki의 구조, 규칙, 워크플로우를 정의합니다. LLM은 이 문서를 참조하여 위키를 관리합니다.

---

## 목적

컨플루언스 위키에 분산된 팀 지식을 **구조화된 마크다운 위키**로 재정리하는 도구입니다.
인간은 소스를 제공하고 질문하며, LLM이 위키 페이지 생성·업데이트·교차 참조를 담당합니다.

---

## 디렉토리 구조

```
llm-wiki/
├── AGENTS.md          # OpenCode용 스키마 및 규칙 정의
├── CLAUDE.md          # 이 파일 - Claude Code용 스키마 및 규칙 정의
├── index.md           # 위키 페이지 카탈로그 (LLM이 관리)
├── log.md             # 작업 기록 로그 (LLM이 추가만 함)
├── .opencode/
│   └── commands/               # OpenCode 슬래시 커맨드
│       ├── ingest.md           # /ingest            — 소스 → 위키 변환
│       ├── query.md            # /query             — 위키 검색
│       ├── lint.md             # /lint              — 품질 점검
│       ├── confluence-page.md  # /confluence-page   — 컨플루언스 단일 페이지 변환
│       └── confluence-tree.md  # /confluence-tree   — 컨플루언스 페이지 트리 변환
├── scripts/                    # Python 헬퍼 스크립트
│   ├── config.yaml             # Python 경로 및 Confluence 설정
│   ├── requirements.txt        # Python 패키지 의존성
│   ├── confluence_utils.py     # Confluence API 공통 유틸리티
│   ├── confluence_page.py      # 단일 페이지 변환
│   ├── confluence_tree.py      # 페이지 트리 변환
│   ├── ingest.py
│   ├── query.py
│   └── lint.py
├── sources/           # 원본 소스 (불변 - LLM은 읽기만)
│   ├── attachments/   # 소스 문서 이미지 (Obsidian 자동 저장)
│   └── .gitkeep
└── wiki/              # LLM이 관리하는 위키 페이지들
    ├── overview.md    # 전체 지식 베이스 개요
    ├── concepts/      # 개념 설명 페이지
    ├── entities/      # 시스템, 서비스, 팀 등 엔티티 페이지
    ├── processes/     # 프로세스 및 절차 페이지
    └── summaries/     # 소스 문서 요약 페이지
```

---

## 페이지 유형

| 유형 | 위치 | 설명 |
|------|------|------|
| overview | `wiki/overview.md` | 전체 지식 베이스 요약 및 내비게이션 |
| concept | `wiki/concepts/` | 용어, 기술 개념, 도메인 지식 |
| entity | `wiki/entities/` | 시스템, 서비스, 팀, 사람 |
| process | `wiki/processes/` | 업무 절차, 가이드, How-to |
| summary | `wiki/summaries/` | 컨플루언스 페이지 요약 |

---

## 페이지 형식

### 헤더 (모든 페이지 필수)
```markdown
---
title: 페이지 제목
type: concept | entity | process | summary
tags: [태그1, 태그2]
source: 컨플루언스 URL 또는 파일명 (있는 경우)
updated: YYYY-MM-DD
---
```

### 본문 규칙
- 교차 참조는 `[[페이지명]]` 형식 사용 (Obsidian 위키링크)
- 미검증 또는 오래된 정보는 `> ⚠️ 확인 필요: ...` 블록으로 표시
- 중요 용어 첫 등장 시 굵게 처리 후 concepts 페이지 링크
- 각 페이지 하단에 `## 관련 페이지` 섹션 추가

---

## 작업 워크플로우

### 1. Ingest (소스 처리)
새 컨플루언스 내용을 처리할 때:
1. `sources/` 폴더에 원본 텍스트 저장
2. 핵심 내용 파악 및 사용자와 논의
3. 해당 위키 페이지 생성 또는 업데이트 (10-15개 범위)
4. `index.md` 업데이트
5. `log.md`에 작업 기록 추가

**명령어**: "이 내용을 ingest해줘" 또는 소스 파일 경로 제공

### 2. Query (질의)
위키에서 정보를 찾을 때:
1. 관련 위키 페이지 검색
2. 답변 합성
3. 가치 있는 결과는 새 페이지로 저장 (사용자 동의 시)

**명령어**: 자연어로 질문

### 3. Lint (품질 검사)
주기적 위키 상태 점검:
- 모순되는 정보 탐지
- 오래된 클레임 플래그
- 고아 페이지 (교차 참조 없음) 확인
- 누락된 교차 참조 보완

**명령어**: "위키 lint해줘"

---

## 규칙

1. **소스는 불변**: `sources/` 내 파일은 절대 수정하지 않음
2. **로그는 추가 전용**: `log.md`에 기존 항목 삭제/수정 금지
3. **한국어 우선**: 모든 위키 페이지는 한국어로 작성
4. **인덱스 동기화**: 페이지 추가/삭제 시 반드시 `index.md` 업데이트
5. **날짜 형식**: YYYY-MM-DD 통일
6. **파일명**: 소문자 영문, 하이픈 구분 (예: `api-gateway.md`)
