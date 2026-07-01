"""
부업 정산 통합 관리 시스템 - 상수 및 기본 설정값
"""

# 기본 플랫폼 목록: (이름, 통화)
DEFAULT_PLATFORMS = [
    {"name": "쿠팡파트너스", "currency": "KRW"},
    {"name": "애드포스트(네이버)", "currency": "KRW"},
    {"name": "애드센스(구글)", "currency": "USD"},
    {"name": "애드핏(카카오톡)", "currency": "KRW"},
    {"name": "세시간전", "currency": "KRW"},
    {"name": "유튜브", "currency": "USD"},
    {"name": "다이닝코드", "currency": "KRW"},
    {"name": "해피캠퍼스", "currency": "KRW"},
    {"name": "서베이링크", "currency": "KRW"},
]

CURRENCY_SYMBOLS = {
    "KRW": "₩",
    "USD": "$",
}

DATA_DIR = "data"
PLATFORMS_FILE = "data/platforms.json"
EARNINGS_FILE = "data/earnings.json"

DEFAULT_MONTHLY_GOAL = 500000
