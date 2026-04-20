"""Confluence 페이지 파싱 공통 유틸리티"""
import re
import datetime
from pathlib import Path
from urllib.parse import urlparse, parse_qs

import requests
import yaml
from markdownify import markdownify


def load_config() -> dict:
    config_path = Path(__file__).parent / "config.yaml"
    with open(config_path, encoding="utf-8") as f:
        return yaml.safe_load(f)


def transform_url(url: str, config: dict) -> str:
    """confluence.samsungds.net → confluence-mirror 도메인 교체"""
    original = config["confluence"]["original_domain"]
    mirror = config["confluence"]["mirror_domain"]
    return url.replace(original, mirror)


def extract_page_id(url: str) -> str | None:
    """URL에서 Confluence 페이지 ID 추출"""
    parsed = urlparse(url)

    # ?pageId=12345
    params = parse_qs(parsed.query)
    if "pageId" in params:
        return params["pageId"][0]

    # /pages/12345 또는 /pages/12345/...
    m = re.search(r"/pages/(\d+)", parsed.path)
    if m:
        return m.group(1)

    return None


def extract_space_title(url: str) -> tuple[str, str] | None:
    """/display/SPACE/Title 형식에서 space key와 title 추출"""
    parsed = urlparse(url)
    m = re.search(r"/display/([^/]+)/(.+)", parsed.path)
    if m:
        title = m.group(2).replace("+", " ").replace("%20", " ")
        return m.group(1), title
    return None


def preprocess_storage(html: str) -> str:
    """Confluence storage 형식의 전용 태그를 표준 HTML로 변환"""
    # 코드 블록 (CDATA)
    html = re.sub(
        r'<ac:structured-macro[^>]*ac:name="code"[^>]*>.*?'
        r'<ac:plain-text-body><!\[CDATA\[(.*?)\]\]></ac:plain-text-body>'
        r'.*?</ac:structured-macro>',
        lambda m: f"<pre><code>{m.group(1)}</code></pre>",
        html, flags=re.DOTALL,
    )

    # 인라인 코드
    html = re.sub(
        r'<ac:structured-macro[^>]*ac:name="code"[^>]*>.*?'
        r'<ac:plain-text-body>(.*?)</ac:plain-text-body>'
        r'.*?</ac:structured-macro>',
        lambda m: f"<pre><code>{m.group(1)}</code></pre>",
        html, flags=re.DOTALL,
    )

    # 첨부 이미지: <ac:image><ri:attachment ri:filename="foo.png"/></ac:image>
    html = re.sub(
        r'<ac:image[^>]*>\s*<ri:attachment\s+ri:filename="([^"]+)"[^/]*/>\s*</ac:image>',
        lambda m: f'<img src="../attachments/{m.group(1)}" alt="{m.group(1)}">',
        html, flags=re.DOTALL,
    )

    # 외부 이미지: <ac:image><ri:url ri:value="..."/></ac:image>
    html = re.sub(
        r'<ac:image[^>]*>\s*<ri:url\s+ri:value="([^"]+)"[^/]*/>\s*</ac:image>',
        lambda m: f'<img src="{m.group(1)}">',
        html, flags=re.DOTALL,
    )

    # 나머지 ac:/ri: 태그 제거
    html = re.sub(r"</?ac:[^>]+>", "", html)
    html = re.sub(r"<ri:[^>]+/?>", "", html)

    return html


def html_to_md(html: str) -> str:
    processed = preprocess_storage(html)
    return markdownify(processed, heading_style="ATX", bullets="-", strip=["script", "style"])


def safe_filename(title: str) -> str:
    """페이지 제목 → 소문자 하이픈 파일명"""
    name = re.sub(r"[^\w\s-]", "", title).strip()
    name = re.sub(r"[\s_]+", "-", name).lower()
    return f"{name}.md"


class ConfluenceClient:
    def __init__(self, config: dict):
        conf = config["confluence"]
        self.base_url = f"https://{conf['mirror_domain']}"
        self.original_domain = conf["original_domain"]
        self.session = requests.Session()
        self.session.auth = (conf["username"], conf["password"])
        self.session.headers.update({"Accept": "application/json"})

    def get_page(self, page_id: str) -> dict:
        url = f"{self.base_url}/rest/api/content/{page_id}"
        resp = self.session.get(url, params={
            "expand": "body.storage,version,space,title,ancestors"
        })
        resp.raise_for_status()
        return resp.json()

    def get_page_by_space_title(self, space_key: str, title: str) -> dict:
        resp = self.session.get(f"{self.base_url}/rest/api/content", params={
            "spaceKey": space_key,
            "title": title,
            "expand": "body.storage,version,space,title,ancestors",
        })
        resp.raise_for_status()
        results = resp.json().get("results", [])
        if not results:
            raise ValueError(f"페이지 없음: {space_key} / {title}")
        return results[0]

    def resolve(self, url: str) -> dict:
        """원본 또는 미러 URL → 페이지 dict"""
        page_id = extract_page_id(url)
        if page_id:
            return self.get_page(page_id)
        st = extract_space_title(url)
        if st:
            return self.get_page_by_space_title(*st)
        raise ValueError(f"URL에서 페이지 ID / Space+Title 추출 실패: {url}")

    def get_children(self, page_id: str) -> list[dict]:
        url = f"{self.base_url}/rest/api/content/{page_id}/child/page"
        params: dict = {"limit": 50}
        children = []
        while True:
            resp = self.session.get(url, params=params)
            resp.raise_for_status()
            data = resp.json()
            children.extend(data["results"])
            next_link = data.get("_links", {}).get("next")
            if not next_link:
                break
            url = f"{self.base_url}{next_link}"
            params = {}
        return children

    def get_attachments(self, page_id: str) -> list[dict]:
        resp = self.session.get(
            f"{self.base_url}/rest/api/content/{page_id}/child/attachment",
            params={"limit": 100},
        )
        resp.raise_for_status()
        return resp.json().get("results", [])

    def download_attachment(self, attachment: dict, dest_dir: Path) -> Path:
        filename = attachment["title"]
        dest = dest_dir / filename
        if dest.exists():
            return dest
        download_url = self.base_url + attachment["_links"]["download"]
        resp = self.session.get(download_url, stream=True)
        resp.raise_for_status()
        with open(dest, "wb") as f:
            for chunk in resp.iter_content(chunk_size=8192):
                f.write(chunk)
        return dest

    def save_page(self, page: dict, sources_dir: Path, attachments_dir: Path) -> Path:
        """페이지 데이터 → sources/에 마크다운 파일로 저장"""
        page_id = page["id"]
        title = page["title"]
        space_key = page["space"]["key"]
        version = page["version"]["number"]

        # 이미지 첨부파일 다운로드
        attachments = self.get_attachments(page_id)
        image_names = set()
        for att in attachments:
            if att.get("metadata", {}).get("mediaType", "").startswith("image/"):
                self.download_attachment(att, attachments_dir)
                image_names.add(att["title"])
                print(f"    이미지 저장: {att['title']}")

        # HTML → Markdown
        html = page["body"]["storage"]["value"]
        markdown = html_to_md(html)

        # frontmatter
        today = datetime.date.today().strftime("%Y-%m-%d")
        original_url = (
            f"https://{self.original_domain}/pages/viewpage.action?pageId={page_id}"
        )
        frontmatter = (
            f"---\n"
            f"title: {title}\n"
            f"type: summary\n"
            f"tags: [confluence, {space_key.lower()}]\n"
            f"source: {original_url}\n"
            f"updated: {today}\n"
            f"confluence_id: {page_id}\n"
            f"confluence_version: {version}\n"
            f"---\n\n"
        )

        filename = safe_filename(title)
        output_path = sources_dir / filename
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(frontmatter + markdown)

        return output_path
