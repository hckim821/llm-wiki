---
description: 위키에서 정보 검색 및 답변 합성 (Query 워크플로우)
---

AGENTS.md의 Query 워크플로우를 수행해줘.

먼저 scripts/config.yaml에서 python.executable 값을 읽어 Python 경로를 확인해.
그 다음 아래 순서로 진행해:

1. `<python> scripts/query.py $ARGUMENTS` 를 실행해서 관련 페이지를 검색해
2. 검색 결과로 나온 위키 페이지들을 직접 읽어 내용을 파악해
3. 질문에 대한 답변을 위키 내용을 기반으로 합성해줘 (출처 페이지 명시)
4. 위키에 없는 내용이면 명확히 알려줘

답변이 새로운 위키 페이지로 저장할 가치가 있으면 저장 여부를 물어봐줘.
