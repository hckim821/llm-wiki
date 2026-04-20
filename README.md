# LLM Wiki

컨플루언스 위키에 분산된 팀 지식을 **구조화된 마크다운 위키**로 재정리하는 Obsidian 기반 지식베이스입니다.

## 개요

인간은 소스를 제공하고 질문하며, LLM이 위키 페이지 생성·업데이트·교차 참조를 담당합니다.

## AI 도구 연동

| 도구 | 설정 파일 | 사용 환경 |
|------|-----------|-----------|
| [OpenCode](https://github.com/sst/opencode) | `AGENTS.md` | 사내 |
| [Claude Code](https://claude.ai/claude-code) | `CLAUDE.md` | 개인 |

## 디렉토리 구조

```
llm-wiki/
├── AGENTS.md          # OpenCode용 스키마 및 규칙
├── CLAUDE.md          # Claude Code용 스키마 및 규칙
├── index.md           # 위키 페이지 카탈로그
├── log.md             # 작업 기록 로그
├── sources/           # 원본 소스 (읽기 전용)
└── wiki/              # LLM이 관리하는 위키 페이지
    ├── overview.md
    ├── concepts/
    ├── entities/
    ├── processes/
    └── summaries/
```

## 주요 명령어

- **Ingest**: "이 내용을 ingest해줘" — 컨플루언스 내용을 위키 페이지로 변환
- **Query**: 자연어로 질문 — 위키에서 정보 검색 및 답변 합성
- **Lint**: "위키 lint해줘" — 위키 품질 점검 (모순, 고아 페이지 등)
