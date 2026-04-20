---
description: 컨플루언스 페이지 + 모든 자식 페이지를 재귀적으로 마크다운 변환하여 sources/에 저장
---

scripts/config.yaml에서 python.executable 값을 읽어 Python 경로를 확인해.

다음 명령을 실행해줘:
```
<python> scripts/confluence_tree.py $ARGUMENTS
```

실행 후:
1. 변환된 파일 목록(루트 + 자식 페이지)을 트리 형태로 요약해줘
2. 이미지 파일이 sources/attachments/ 에 저장됐는지 확인해
3. 변환 완료 후 "변환된 파일들을 모두 /ingest 할까요?" 라고 물어봐줘

오류 발생 시:
- 인증 오류(401/403): scripts/config.yaml의 username/password 확인 안내
- 페이지 없음(404): URL 형식 확인 안내 (pageId= 또는 /display/SPACE/Title)
- 패키지 없음: `<python> -m pip install -r scripts/requirements.txt` 실행 안내
