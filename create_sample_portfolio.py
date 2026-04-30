"""샘플 포트폴리오 Excel 파일 생성 스크립트."""
from openpyxl import Workbook

COLUMNS = [
    "기업명", "분야", "지역", "투자유형", "Exit 여부", "회사 개요",
    "투자년도", "투자월", "합계 투자금액(M$)",
    "당시 투자 Round 정보", "당시 투자 Round 금액(M$)", "지분율(%)"
]

SAMPLE_DATA = [
    ["AlphaAI", "AI/SaaS", "미국", "지분투자", "N", "LLM 기반 엔터프라이즈 자동화 플랫폼", 2022, 3, 5.0, "Series A", 20.0, 8.5],
    ["BioNova", "Bio/Healthcare", "한국", "지분투자", "N", "mRNA 치료제 개발 스타트업", 2021, 7, 3.0, "Series A", 15.0, 6.0],
    ["FinEdge", "Fintech", "싱가포르", "전환채권", "N", "동남아 B2B 결제 인프라", 2023, 1, 2.5, "Series B", 40.0, 0.0],
    ["CloudMesh", "AI/SaaS", "미국", "지분투자", "Y", "멀티클라우드 오케스트레이션 SaaS", 2020, 9, 8.0, "Series B", 50.0, 12.0],
    ["GreenLoop", "Climate Tech", "유럽", "지분투자", "N", "산업 탄소 포집 솔루션", 2023, 5, 4.0, "Series A", 25.0, 7.0],
    ["MedSync", "Bio/Healthcare", "미국", "지분투자", "N", "AI 기반 임상시험 매칭 플랫폼", 2024, 2, 6.0, "Series B", 45.0, 9.0],
    ["RetailBot", "AI/SaaS", "한국", "지분투자", "N", "리테일 재고·수요 예측 AI", 2022, 11, 2.0, "Series A", 12.0, 5.5],
    ["CryptoVault", "Fintech", "미국", "전환채권", "Y", "기관 디지털 자산 커스터디", 2021, 4, 10.0, "Series C", 80.0, 0.0],
    ["AgriSense", "Climate Tech", "한국", "지분투자", "N", "스마트팜 IoT 센서 플랫폼", 2024, 6, 1.5, "Seed", 5.0, 10.0],
    ["NeuralDx", "Bio/Healthcare", "유럽", "지분투자", "N", "신경과학 기반 조기진단 솔루션", 2023, 9, 7.0, "Series B", 55.0, 11.0],
]


def create_sample(path: str = "sample_portfolio.xlsx") -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "Portfolio"
    ws.append(COLUMNS)
    for row in SAMPLE_DATA:
        ws.append(row)
    wb.save(path)
    print(f"샘플 파일 생성 완료: {path}")


if __name__ == "__main__":
    import sys
    out = sys.argv[1] if len(sys.argv) > 1 else "sample_portfolio.xlsx"
    create_sample(out)
