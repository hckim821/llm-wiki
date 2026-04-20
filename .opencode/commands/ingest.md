---
description: 소스 파일을 위키 페이지로 변환 (Ingest 워크플로우)
---

AGENTS.md의 Ingest 워크플로우를 수행해줘.

먼저 scripts/config.yaml에서 python.executable 값을 읽어 Python 경로를 확인해.
그 다음 아래 순서로 진행해:

1. `<python> scripts/ingest.py $ARGUMENTS` 를 실행해서 소스 파일 상태를 확인해
2. $ARGUMENTS 가 있으면 해당 파일만, 없으면 [미처리] 파일 전체를 처리해
3. 각 파일 내용을 읽고 핵심 내용을 파악해
4. AGENTS.md 페이지 형식(frontmatter 포함)에 맞게 wiki/ 하위 적절한 위치에 페이지를 생성 또는 업데이트해
5. index.md를 업데이트하고 log.md에 오늘 날짜로 작업 기록을 추가해

작업 완료 후 생성/수정된 파일 목록을 요약해줘.
