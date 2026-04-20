"""컨플루언스 단일 페이지 → sources/ 마크다운 변환"""
import sys
from pathlib import Path

from confluence_utils import ConfluenceClient, load_config, transform_url


def main(url: str) -> None:
    config = load_config()
    mirror_url = transform_url(url, config)

    root = Path(__file__).parent.parent
    sources_dir = root / "sources"
    attachments_dir = root / "sources" / "attachments"

    client = ConfluenceClient(config)

    print(f"페이지 조회: {mirror_url}")
    page = client.resolve(mirror_url)
    print(f"변환 중: {page['title']}")

    output = client.save_page(page, sources_dir, attachments_dir)
    print(f"완료: {output.relative_to(root)}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("사용법: python confluence_page.py <Confluence URL>")
        print("예시:   python confluence_page.py https://confluence.samsungds.net/pages/viewpage.action?pageId=12345")
        sys.exit(1)
    main(sys.argv[1])
