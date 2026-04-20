---
description: 컨플루언스 단일 페이지를 마크다운으로 변환하여 sources/에 저장
---

scripts/config.yaml에서 python.executable 값을 읽어 Python 경로를 확인해.

다음 명령을 실행해줘:
```
<python> scripts/confluence_page.py $ARGUMENTS
```

실행 후:
1. 변환된 마크다운 파일이 sources/ 에 저장된 경로를 확인해
2. 이미지는 sources/attachments/ 에 저장됐는지 확인해
3. 변환이 완료되면 "이 파일을 /ingest 할까요?" 라고 물어봐줘

오류 발생 시:
- 인증 오류(401/403): scripts/config.yaml의 username/password 확인 안내
- 페이지 없음(404): URL 형식 확인 안내 (pageId= 또는 /display/SPACE/Title)
- 패키지 없음: `<python> -m pip install -r scripts/requirements.txt` 실행 안내
