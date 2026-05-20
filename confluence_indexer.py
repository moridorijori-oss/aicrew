"""
Confluence Document Indexer MCP Server
=======================================
Confluence 문서를 인덱싱하고, 자동으로 목차를 생성하며,
Claude를 활용해 rules.md를 생성·업데이트하는 MCP 서버입니다.

[제공 Tool]
  - load_dummy_data      : 더미 데이터 로드 (테스트용, Confluence 불필요)
  - index_confluence     : 실제 Confluence space 인덱싱
  - get_toc              : 현재 목차(TOC) 조회
  - list_categories      : 카테고리별 페이지 수 조회
  - search_knowledge     : 인덱스에서 키워드 검색
  - get_page_content     : 특정 페이지 내용 조회
  - generate_rules       : 인덱스 기반으로 rules.md 생성/업데이트

[환경 변수]
  CONFLUENCE_BASE_URL    : https://yourname.atlassian.net
  CONFLUENCE_EMAIL       : your@email.com
  CONFLUENCE_API_TOKEN   : Confluence API 토큰
  ANTHROPIC_API_KEY      : Claude API 키 (generate_rules 사용 시 필수)

[실행]
  python confluence_indexer.py

[Claude Code 등록]
  claude mcp add confluence python /절대경로/confluence_indexer.py
"""

from __future__ import annotations

import json
import os
import re
from datetime import datetime
from pathlib import Path
from typing import Any

import anthropic
from mcp.server.fastmcp import FastMCP

# ─────────────────────────────────────────────────────────────
# 설정
# ─────────────────────────────────────────────────────────────
BASE_DIR = Path(__file__).parent
INDEX_FILE = BASE_DIR / "knowledge_index.json"
RULES_FILE = BASE_DIR / "rules.md"
DUMMY_DATA_FILE = BASE_DIR / "dummy_data" / "pages.json"

CONFLUENCE_BASE_URL = os.environ.get("CONFLUENCE_BASE_URL", "").rstrip("/")
CONFLUENCE_EMAIL = os.environ.get("CONFLUENCE_EMAIL", "")
CONFLUENCE_API_TOKEN = os.environ.get("CONFLUENCE_API_TOKEN", "")

# 카테고리 자동 감지 키워드 (우선순위 순 — 더 구체적인 것을 앞에 배치)
CATEGORY_KEYWORDS: dict[str, list[str]] = {
    "회의록": ["회의록", "주간 미팅", "팀 미팅", "weekly meeting", "meeting minutes", "주간 팀"],
    "프로젝트 관리": ["okr", "kpi", "로드맵", "roadmap", "마일스톤", "milestone", "스프린트", "sprint", "분기별 목표"],
    "기술 가이드": ["개발 환경", "rest api", "api 사용", "sdk", "설치 가이드", "개발자 가이드", "기술 스택", "엔드포인트"],
    "인사/조직": ["온보딩", "onboarding", "신입사원", "채용 프로세스", "복리후생", "연차", "인사팀", "채용담당"],
    "정책/규정": ["정책", "규정", "policy", "법인카드", "compliance", "취급 규정", "처벌 규정", "비용 처리"],
    "업무 프로세스": ["프로세스", "워크플로", "workflow", "procedure", "코드 리뷰", "pr 제출", "가이드라인"],
    "기타": [],
}

mcp = FastMCP("confluence-indexer")


# ─────────────────────────────────────────────────────────────
# 내부 헬퍼
# ─────────────────────────────────────────────────────────────
def _load_index() -> dict[str, Any]:
    if INDEX_FILE.exists():
        return json.loads(INDEX_FILE.read_text(encoding="utf-8"))
    return {"pages": {}, "categories": {}, "toc": [], "indexed_at": None, "source": None}


def _save_index(index: dict[str, Any]) -> None:
    INDEX_FILE.write_text(json.dumps(index, ensure_ascii=False, indent=2), encoding="utf-8")


def _html_to_text(html: str) -> str:
    """HTML을 plain text로 변환. beautifulsoup4 없어도 동작."""
    try:
        from bs4 import BeautifulSoup
        return BeautifulSoup(html, "html.parser").get_text(separator="\n", strip=True)
    except ImportError:
        text = re.sub(r"<[^>]+>", " ", html)
        return re.sub(r" {2,}", " ", text).strip()


def _categorize(title: str, content: str) -> str:
    """제목과 내용 키워드로 자동 카테고리 분류."""
    text = (title + " " + content).lower()
    for category, keywords in CATEGORY_KEYWORDS.items():
        if category == "기타":
            continue
        if any(kw.lower() in text for kw in keywords):
            return category
    return "기타"


def _build_toc(index: dict[str, Any]) -> list[dict[str, Any]]:
    """카테고리별 목차 구조 생성."""
    toc = []
    for category in sorted(index["categories"].keys()):
        page_ids = index["categories"][category]
        pages = []
        for pid in page_ids:
            p = index["pages"].get(pid, {})
            pages.append({
                "id": pid,
                "title": p.get("title", ""),
                "url": p.get("url", ""),
                "last_updated": p.get("last_updated", ""),
            })
        pages.sort(key=lambda x: x["title"])
        toc.append({"category": category, "count": len(pages), "pages": pages})
    return toc


def _index_page(page: dict[str, Any]) -> dict[str, Any]:
    """페이지 dict를 인덱스 형식으로 변환."""
    raw_content = page.get("content", "")
    content = _html_to_text(raw_content) if page.get("is_html") else raw_content
    content = content[:5000]  # 인덱스 크기 제한

    return {
        "id": page["id"],
        "title": page.get("title", ""),
        "category": _categorize(page.get("title", ""), content),
        "content": content,
        "url": page.get("url", ""),
        "space_key": page.get("space_key", ""),
        "last_updated": page.get("last_updated", ""),
    }


# ─────────────────────────────────────────────────────────────
# Tool 1: load_dummy_data
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def load_dummy_data() -> str:
    """더미 데이터를 로드하여 인덱스를 초기화합니다 (Confluence 계정 없이 테스트 가능).

    Returns:
        로드된 페이지 수, 카테고리 분류 결과 (JSON)
    """
    if not DUMMY_DATA_FILE.exists():
        return json.dumps({
            "status": "error",
            "message": "더미 데이터 파일이 없습니다. 먼저 'python create_dummy_confluence.py'를 실행하세요.",
        }, ensure_ascii=False)

    pages_data = json.loads(DUMMY_DATA_FILE.read_text(encoding="utf-8"))
    index: dict[str, Any] = {
        "pages": {},
        "categories": {},
        "toc": [],
        "indexed_at": datetime.now().isoformat(),
        "source": "dummy",
    }

    for raw_page in pages_data["pages"]:
        indexed = _index_page(raw_page)
        pid = indexed["id"]
        index["pages"][pid] = indexed

        cat = indexed["category"]
        index["categories"].setdefault(cat, [])
        if pid not in index["categories"][cat]:
            index["categories"][cat].append(pid)

    index["toc"] = _build_toc(index)
    _save_index(index)

    return json.dumps({
        "status": "success",
        "total_pages": len(index["pages"]),
        "categories": {k: len(v) for k, v in index["categories"].items()},
        "message": f"더미 데이터 {len(index['pages'])}개 페이지 인덱싱 완료.",
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# Tool 2: index_confluence
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def index_confluence(space_key: str, max_pages: int = 100) -> str:
    """실제 Confluence space의 모든 페이지를 가져와 인덱싱합니다.

    Args:
        space_key: Confluence space 키 (예: 'HR', 'TECH')
        max_pages: 최대 가져올 페이지 수 (기본 100)

    Returns:
        인덱싱된 페이지 수와 카테고리 결과 (JSON)
    """
    if not all([CONFLUENCE_BASE_URL, CONFLUENCE_EMAIL, CONFLUENCE_API_TOKEN]):
        return json.dumps({
            "status": "error",
            "message": "환경 변수 CONFLUENCE_BASE_URL, CONFLUENCE_EMAIL, CONFLUENCE_API_TOKEN을 설정하세요.",
        }, ensure_ascii=False)

    try:
        import requests
    except ImportError:
        return json.dumps({"status": "error", "message": "requests 패키지 필요: pip install requests"}, ensure_ascii=False)

    auth = (CONFLUENCE_EMAIL, CONFLUENCE_API_TOKEN)
    headers = {"Accept": "application/json"}
    base = f"{CONFLUENCE_BASE_URL}/wiki/api/v2"

    index = _load_index()
    index["indexed_at"] = datetime.now().isoformat()
    index["source"] = "confluence"

    fetched = 0
    cursor = None

    while fetched < max_pages:
        params: dict[str, Any] = {
            "spaceKey": space_key,
            "limit": min(50, max_pages - fetched),
            "body-format": "storage",
        }
        if cursor:
            params["cursor"] = cursor

        resp = requests.get(f"{base}/pages", params=params, auth=auth, headers=headers, timeout=30)
        if not resp.ok:
            return json.dumps({
                "status": "error",
                "message": f"Confluence API 오류: {resp.status_code} {resp.text[:200]}",
            }, ensure_ascii=False)

        data = resp.json()
        results = data.get("results", [])
        if not results:
            break

        for page in results:
            body = page.get("body", {}).get("storage", {}).get("value", "")
            raw_page = {
                "id": page["id"],
                "title": page["title"],
                "space_key": space_key,
                "content": body,
                "is_html": True,
                "url": f"{CONFLUENCE_BASE_URL}/wiki{page.get('_links', {}).get('webui', '')}",
                "last_updated": page.get("version", {}).get("createdAt", ""),
            }
            indexed = _index_page(raw_page)
            pid = indexed["id"]
            index["pages"][pid] = indexed

            cat = indexed["category"]
            index["categories"].setdefault(cat, [])
            if pid not in index["categories"][cat]:
                index["categories"][cat].append(pid)

            fetched += 1

        next_cursor = data.get("_links", {}).get("next")
        if not next_cursor:
            break
        cursor = next_cursor.split("cursor=")[-1] if "cursor=" in next_cursor else None

    index["toc"] = _build_toc(index)
    _save_index(index)

    return json.dumps({
        "status": "success",
        "space_key": space_key,
        "total_pages": fetched,
        "categories": {k: len(v) for k, v in index["categories"].items()},
        "message": f"Confluence space '{space_key}'에서 {fetched}개 페이지 인덱싱 완료.",
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# Tool 3: get_toc
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def get_toc() -> str:
    """현재 인덱싱된 문서의 목차(Table of Contents)를 반환합니다.

    Returns:
        카테고리별로 정리된 목차 (JSON)
    """
    index = _load_index()
    if not index["pages"]:
        return json.dumps({
            "status": "empty",
            "message": "인덱스가 비어 있습니다. load_dummy_data() 또는 index_confluence()를 먼저 실행하세요.",
        }, ensure_ascii=False)

    return json.dumps({
        "status": "ok",
        "indexed_at": index.get("indexed_at"),
        "source": index.get("source"),
        "total_pages": len(index["pages"]),
        "toc": index.get("toc", []),
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# Tool 4: list_categories
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def list_categories() -> str:
    """카테고리별 페이지 수와 페이지 제목 목록을 반환합니다.

    Returns:
        카테고리 요약 (JSON)
    """
    index = _load_index()
    result = []
    for cat, page_ids in sorted(index["categories"].items()):
        titles = [index["pages"][pid]["title"] for pid in page_ids if pid in index["pages"]]
        result.append({"category": cat, "count": len(page_ids), "titles": sorted(titles)})

    return json.dumps({
        "total_pages": len(index["pages"]),
        "total_categories": len(result),
        "categories": result,
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# Tool 5: search_knowledge
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def search_knowledge(query: str, category: str | None = None, top_k: int = 5) -> str:
    """인덱싱된 문서에서 키워드를 검색합니다.

    Args:
        query: 검색할 키워드 또는 질문
        category: 특정 카테고리로 필터링 (None이면 전체 검색)
        top_k: 반환할 최대 결과 수 (기본 5)

    Returns:
        관련 페이지 목록과 매칭 내용 발췌 (JSON)
    """
    index = _load_index()
    if not index["pages"]:
        return json.dumps({"status": "empty", "message": "인덱스가 비어 있습니다."}, ensure_ascii=False)

    query_lower = query.lower()
    results = []

    for pid, page in index["pages"].items():
        if category and page.get("category") != category:
            continue

        title = page.get("title", "")
        content = page.get("content", "")
        title_lower = title.lower()
        content_lower = content.lower()

        score = 0
        if query_lower in title_lower:
            score += 10
        for word in query_lower.split():
            if word in title_lower:
                score += 3
            score += content_lower.count(word)

        if score > 0:
            # 매칭 발췌문 추출
            idx = content_lower.find(query_lower)
            if idx == -1:
                for word in query_lower.split():
                    idx = content_lower.find(word)
                    if idx != -1:
                        break
            snippet = ""
            if idx != -1:
                start = max(0, idx - 100)
                end = min(len(content), idx + 200)
                snippet = "..." + content[start:end].strip() + "..."

            results.append({
                "id": pid,
                "title": title,
                "category": page.get("category"),
                "url": page.get("url", ""),
                "score": score,
                "snippet": snippet,
            })

    results.sort(key=lambda x: x["score"], reverse=True)
    results = results[:top_k]

    return json.dumps({
        "query": query,
        "category_filter": category,
        "total_results": len(results),
        "results": results,
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# Tool 6: get_page_content
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def get_page_content(title_or_id: str) -> str:
    """특정 페이지의 전체 내용을 반환합니다.

    Args:
        title_or_id: 페이지 제목(부분 일치) 또는 페이지 ID

    Returns:
        페이지 전체 내용 (JSON)
    """
    index = _load_index()
    if not index["pages"]:
        return json.dumps({"status": "empty", "message": "인덱스가 비어 있습니다."}, ensure_ascii=False)

    # ID로 직접 찾기
    if title_or_id in index["pages"]:
        page = index["pages"][title_or_id]
        return json.dumps({"status": "ok", "page": page}, ensure_ascii=False, indent=2)

    # 제목 부분 일치로 찾기
    query_lower = title_or_id.lower()
    matches = [
        p for p in index["pages"].values()
        if query_lower in p.get("title", "").lower()
    ]

    if not matches:
        return json.dumps({
            "status": "not_found",
            "message": f"'{title_or_id}'와 일치하는 페이지를 찾을 수 없습니다.",
        }, ensure_ascii=False)

    if len(matches) == 1:
        return json.dumps({"status": "ok", "page": matches[0]}, ensure_ascii=False, indent=2)

    return json.dumps({
        "status": "multiple",
        "message": f"{len(matches)}개 페이지가 일치합니다. ID를 지정하세요.",
        "matches": [{"id": p["id"], "title": p["title"]} for p in matches],
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# Tool 7: generate_rules
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def generate_rules(focus: str | None = None) -> str:
    """인덱싱된 모든 문서를 분석하여 rules.md를 생성·업데이트합니다.
    Claude API를 사용해 핵심 규칙, 프로세스, 참고 정보를 추출합니다.

    Args:
        focus: 특정 카테고리 집중 분석 (None이면 전체 분석)

    Returns:
        생성 결과 및 rules.md 경로 (JSON)
    """
    api_key = os.environ.get("ANTHROPIC_API_KEY", "")
    if not api_key:
        return json.dumps({
            "status": "error",
            "message": "ANTHROPIC_API_KEY 환경 변수를 설정하세요.",
        }, ensure_ascii=False)

    index = _load_index()
    if not index["pages"]:
        return json.dumps({
            "status": "error",
            "message": "인덱스가 비어 있습니다. 먼저 load_dummy_data() 또는 index_confluence()를 실행하세요.",
        }, ensure_ascii=False)

    # 분석할 페이지 선택
    pages = list(index["pages"].values())
    if focus:
        pages = [p for p in pages if p.get("category") == focus]

    if not pages:
        return json.dumps({
            "status": "error",
            "message": f"카테고리 '{focus}'에 해당하는 페이지가 없습니다.",
        }, ensure_ascii=False)

    # 문서 요약 구성 (토큰 절약을 위해 각 페이지 2000자 제한)
    docs_summary = []
    for p in pages:
        docs_summary.append(
            f"### [{p['category']}] {p['title']}\n"
            f"URL: {p.get('url', 'N/A')}\n"
            f"{p['content'][:2000]}"
        )

    combined_docs = "\n\n---\n\n".join(docs_summary)

    # 목차 구조
    toc_text = "\n".join(
        f"- **{item['category']}** ({item['count']}개): "
        + ", ".join(pg["title"] for pg in item["pages"])
        for item in index.get("toc", [])
    )

    prompt = f"""당신은 사내 지식 관리 전문가입니다.
아래는 우리 회사의 Confluence 문서들입니다.

## 문서 목차
{toc_text}

## 문서 내용
{combined_docs}

위 문서들을 분석하여 **rules.md** 파일을 작성해주세요.
rules.md는 Claude Code 등 AI 도구가 회사 맥락을 빠르게 파악하고 질문에 답변하기 위한 참고 자료입니다.

다음 형식을 따라 주세요:

```markdown
# Rules & Knowledge Base
> 마지막 업데이트: {datetime.now().strftime('%Y-%m-%d %H:%M')}
> 총 문서 수: {len(index['pages'])}개

## 목차 (Table of Contents)
[카테고리별 자동 생성]

## 카테고리별 핵심 정리
[각 카테고리마다 bullet point로 핵심 규칙/정보 정리]

## 빠른 참조 (Quick Reference)
[자주 찾는 정보: 연락처, 한도, 기한 등]

## 문서 인덱스
[전체 문서 목록 + URL + 카테고리]
```

markdown 코드블록 없이 순수 markdown 내용만 출력하세요."""

    client = anthropic.Anthropic(api_key=api_key)
    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        messages=[{"role": "user", "content": prompt}],
    )

    rules_content = message.content[0].text
    RULES_FILE.write_text(rules_content, encoding="utf-8")

    return json.dumps({
        "status": "success",
        "rules_file": str(RULES_FILE),
        "pages_analyzed": len(pages),
        "focus": focus,
        "message": f"rules.md 생성 완료 ({len(rules_content)}자). 경로: {RULES_FILE}",
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# 서버 실행
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
