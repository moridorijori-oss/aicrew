"""
Investment Portfolio MCP Server
================================
Claude(Claude Code / Claude Enterprise)에서 자연어로 투자 포트폴리오를
조회·수정할 수 있게 해주는 MCP 서버입니다.

[제공 Tool]
  - search_portfolio   : 조건별 투자 내역 조회 (기업명, 분야, 지역, 연도 등)
  - update_portfolio   : 신규 투자 추가 또는 기존 항목 수정
  - summary_portfolio  : 포트폴리오 요약 (총 투자금액, 분야별/지역별 통계)
  - list_companies     : 투자 기업 전체 목록 반환

[실행 방법]
  1) pip install mcp openpyxl
  2) PORTFOLIO_XLSX 경로를 본인 환경에 맞게 수정
  3) python portfolio_mcp_server.py

[Claude Code 등록]
  claude mcp add portfolio python /절대경로/portfolio_mcp_server.py
"""

from __future__ import annotations
import os
import json
from datetime import datetime
from typing import Any
from openpyxl import load_workbook
from mcp.server.fastmcp import FastMCP

# ─────────────────────────────────────────────────────────────
# 설정: Excel 파일 경로 (본인 환경에 맞게 수정)
# ─────────────────────────────────────────────────────────────
PORTFOLIO_XLSX = os.environ.get(
    "PORTFOLIO_XLSX",
    "/Users/yourname/Documents/sample_portfolio.xlsx"  # ← 수정
)

# 컬럼 정의 (Excel 헤더와 1:1 매칭)
COLUMNS = [
    "기업명", "분야", "지역", "투자유형", "Exit 여부", "회사 개요",
    "투자년도", "투자월", "합계 투자금액(M$)",
    "당시 투자 Round 정보", "당시 투자 Round 금액(M$)", "지분율(%)"
]

mcp = FastMCP("portfolio")


# ─────────────────────────────────────────────────────────────
# 내부 헬퍼: Excel 읽기 / 쓰기
# ─────────────────────────────────────────────────────────────
def _load_rows() -> list[dict[str, Any]]:
    """Excel 전체를 dict 리스트로 로드."""
    wb = load_workbook(PORTFOLIO_XLSX, data_only=True)
    ws = wb.active
    rows = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r[0] is None:  # 빈 행 스킵
            continue
        rows.append(dict(zip(COLUMNS, r)))
    return rows


def _append_row(record: dict[str, Any]) -> int:
    """신규 행 추가. 추가된 행 번호 반환."""
    wb = load_workbook(PORTFOLIO_XLSX)
    ws = wb.active
    new_row = [record.get(col) for col in COLUMNS]
    ws.append(new_row)
    wb.save(PORTFOLIO_XLSX)
    return ws.max_row


def _update_row(row_idx: int, updates: dict[str, Any]) -> None:
    """특정 행(1-indexed, 헤더 포함)의 셀 값을 업데이트."""
    wb = load_workbook(PORTFOLIO_XLSX)
    ws = wb.active
    for col_name, val in updates.items():
        if col_name not in COLUMNS:
            continue
        col_idx = COLUMNS.index(col_name) + 1
        ws.cell(row=row_idx, column=col_idx, value=val)
    wb.save(PORTFOLIO_XLSX)


# ─────────────────────────────────────────────────────────────
# Tool 1: search_portfolio
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def search_portfolio(
    company: str | None = None,
    sector: str | None = None,
    region: str | None = None,
    year: int | None = None,
    investment_type: str | None = None,
    exit_only: bool = False,
) -> str:
    """투자 포트폴리오를 조건으로 검색합니다.

    Args:
        company: 기업명 (부분 일치)
        sector: 분야 (예: 'AI/SaaS', 'Bio/Healthcare')
        region: 지역 (예: '한국', '미국')
        year: 투자년도 (예: 2024)
        investment_type: 투자유형 ('지분투자' 또는 '전환채권')
        exit_only: True이면 Exit한 건만 반환

    Returns:
        조건에 맞는 투자 내역 (JSON 문자열)
    """
    rows = _load_rows()
    out = []
    for r in rows:
        if company and company.lower() not in str(r["기업명"]).lower():
            continue
        if sector and sector.lower() not in str(r["분야"]).lower():
            continue
        if region and region != r["지역"]:
            continue
        if year and r["투자년도"] != year:
            continue
        if investment_type and r["투자유형"] != investment_type:
            continue
        if exit_only and r["Exit 여부"] != "Y":
            continue
        out.append(r)

    return json.dumps({
        "count": len(out),
        "results": out
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# Tool 2: update_portfolio
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def update_portfolio(
    company: str,
    year: int,
    month: int,
    amount_musd: float,
    round_info: str,
    round_amount_musd: float,
    equity_pct: float,
    sector: str | None = None,
    region: str | None = None,
    investment_type: str = "지분투자",
    exit_status: str = "N",
    description: str | None = None,
    mode: str = "append",
) -> str:
    """투자 내역을 신규 추가하거나 기존 항목을 수정합니다.

    Args:
        company: 기업명 (필수)
        year: 투자년도 (필수, 예: 2026)
        month: 투자월 (필수, 1~12)
        amount_musd: 합계 투자금액 (백만 달러, 필수)
        round_info: 당시 투자 Round 정보 (예: 'Series B')
        round_amount_musd: 당시 Round 투자금액 (백만 달러)
        equity_pct: 지분율 (%) — 전환채권은 0
        sector: 분야 (신규 추가 시 권장)
        region: 지역 (신규 추가 시 권장)
        investment_type: '지분투자' 또는 '전환채권' (기본: 지분투자)
        exit_status: 'Y' 또는 'N' (기본: N)
        description: 회사 개요
        mode: 'append'(신규 추가) 또는 'update'(기존 항목 갱신)

    Returns:
        처리 결과 메시지
    """
    record = {
        "기업명": company,
        "분야": sector,
        "지역": region,
        "투자유형": investment_type,
        "Exit 여부": exit_status,
        "회사 개요": description,
        "투자년도": year,
        "투자월": month,
        "합계 투자금액(M$)": amount_musd,
        "당시 투자 Round 정보": round_info,
        "당시 투자 Round 금액(M$)": round_amount_musd,
        "지분율(%)": equity_pct,
    }

    if mode == "append":
        # 기존 행에서 분야/지역/개요가 비어있으면 자동 보완
        existing = [r for r in _load_rows() if r["기업명"] == company]
        if existing and not record["분야"]:
            record["분야"] = existing[0]["분야"]
        if existing and not record["지역"]:
            record["지역"] = existing[0]["지역"]
        if existing and not record["회사 개요"]:
            record["회사 개요"] = existing[0]["회사 개요"]

        new_row_num = _append_row(record)
        return json.dumps({
            "status": "appended",
            "row_number": new_row_num,
            "record": record,
            "message": f"{company} {year}년 {month}월 투자 내역이 추가되었습니다."
        }, ensure_ascii=False, indent=2)

    elif mode == "update":
        # 동일 기업·년도·월 매칭하여 업데이트
        wb = load_workbook(PORTFOLIO_XLSX)
        ws = wb.active
        target_row = None
        for idx, r in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
            if r[0] == company and r[6] == year and r[7] == month:
                target_row = idx
                break
        if target_row is None:
            return json.dumps({
                "status": "error",
                "message": f"{company} {year}년 {month}월 항목을 찾을 수 없습니다. mode='append'로 추가하세요."
            }, ensure_ascii=False)

        _update_row(target_row, {k: v for k, v in record.items() if v is not None})
        return json.dumps({
            "status": "updated",
            "row_number": target_row,
            "message": f"{company} {year}년 {month}월 항목이 수정되었습니다."
        }, ensure_ascii=False, indent=2)

    else:
        return json.dumps({
            "status": "error",
            "message": "mode는 'append' 또는 'update'여야 합니다."
        }, ensure_ascii=False)


# ─────────────────────────────────────────────────────────────
# Tool 3: summary_portfolio
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def summary_portfolio(
    group_by: str = "sector",
    year_from: int | None = None,
    year_to: int | None = None,
) -> str:
    """포트폴리오 요약 통계를 반환합니다.

    Args:
        group_by: 'sector'(분야별), 'region'(지역별), 'year'(연도별), 'company'(기업별)
        year_from: 시작 연도 필터
        year_to: 종료 연도 필터

    Returns:
        그룹별 투자 건수, 합계 금액, Exit 건수 (JSON)
    """
    rows = _load_rows()
    if year_from:
        rows = [r for r in rows if r["투자년도"] and r["투자년도"] >= year_from]

    if year_to:
        rows = [r for r in rows if r["투자년도"] and r["투자년도"] <= year_to]

    key_map = {
        "sector": "분야",
        "region": "지역",
        "year": "투자년도",
        "company": "기업명",
    }
    key = key_map.get(group_by, "분야")

    summary: dict[Any, dict[str, Any]] = {}
    for r in rows:
        k = r.get(key) or "미지정"
        if k not in summary:
            summary[k] = {"건수": 0, "총_투자금액_M$": 0.0, "Exit_건수": 0, "기업_목록": set()}
        summary[k]["건수"] += 1
        summary[k]["총_투자금액_M$"] += float(r.get("합계 투자금액(M$)") or 0)
        if r.get("Exit 여부") == "Y":
            summary[k]["Exit_건수"] += 1
        summary[k]["기업_목록"].add(r["기업명"])

    # set → list, 정렬
    output = []
    for k, v in summary.items():
        output.append({
            group_by: k,
            "건수": v["건수"],
            "총_투자금액_M$": round(v["총_투자금액_M$"], 2),
            "Exit_건수": v["Exit_건수"],
            "기업_목록": sorted(v["기업_목록"]),
        })
    output.sort(key=lambda x: x["총_투자금액_M$"], reverse=True)

    total_amount = sum(float(r.get("합계 투자금액(M$)") or 0) for r in rows)
    return json.dumps({
        "filter": {"year_from": year_from, "year_to": year_to},
        "group_by": group_by,
        "전체_투자건수": len(rows),
        "전체_투자금액_M$": round(total_amount, 2),
        "groups": output,
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# Tool 4: list_companies
# ─────────────────────────────────────────────────────────────
@mcp.tool()
def list_companies() -> str:
    """투자한 모든 기업의 고유 목록을 반환합니다.

    Returns:
        기업명, 분야, 지역, 누적 투자금액, 누적 투자건수 (JSON)
    """
    rows = _load_rows()
    by_company: dict[str, dict[str, Any]] = {}
    for r in rows:
        name = r["기업명"]
        if name not in by_company:
            by_company[name] = {
                "기업명": name,
                "분야": r["분야"],
                "지역": r["지역"],
                "Exit 여부": r["Exit 여부"],
                "누적_투자건수": 0,
                "누적_투자금액_M$": 0.0,
            }
        by_company[name]["누적_투자건수"] += 1
        by_company[name]["누적_투자금액_M$"] += float(r.get("합계 투자금액(M$)") or 0)
        if r["Exit 여부"] == "Y":
            by_company[name]["Exit 여부"] = "Y"

    out = list(by_company.values())
    for item in out:
        item["누적_투자금액_M$"] = round(item["누적_투자금액_M$"], 2)
    out.sort(key=lambda x: x["누적_투자금액_M$"], reverse=True)

    return json.dumps({
        "전체_기업수": len(out),
        "기업_목록": out,
    }, ensure_ascii=False, indent=2)


# ─────────────────────────────────────────────────────────────
# 서버 실행
# ─────────────────────────────────────────────────────────────
if __name__ == "__main__":
    mcp.run()
