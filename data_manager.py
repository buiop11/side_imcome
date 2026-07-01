"""
부업 정산 통합 관리 시스템 - 데이터 관리 모듈 (CRUD)
현재: JSON 파일 기반 저장
향후: SQLAlchemy를 통한 SQLite → MySQL 전환 대비
"""

import json
import os
import uuid
from datetime import datetime
from typing import Optional

import pandas as pd

from constants import (
    DATA_DIR,
    DEFAULT_MONTHLY_GOAL,
    DEFAULT_PLATFORMS,
    EARNINGS_FILE,
    PLATFORMS_FILE,
)


def _ensure_data_dir():
    os.makedirs(DATA_DIR, exist_ok=True)


def _load_json(filepath: str) -> list[dict]:
    if not os.path.exists(filepath):
        return []
    with open(filepath, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_json(filepath: str, data: list[dict]):
    _ensure_data_dir()
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, default=str)


# ─── 플랫폼 CRUD ──────────────────────────────────────────────

def load_platforms() -> list[dict]:
    platforms = _load_json(PLATFORMS_FILE)
    if not platforms:
        platforms = [
            {"id": str(uuid.uuid4()), **p} for p in DEFAULT_PLATFORMS
        ]
        _save_json(PLATFORMS_FILE, platforms)
    return platforms


def get_platform_names() -> list[str]:
    return [p["name"] for p in load_platforms()]


def get_platform_by_name(name: str) -> Optional[dict]:
    for p in load_platforms():
        if p["name"] == name:
            return p
    return None


def add_platform(name: str, currency: str = "KRW") -> bool:
    platforms = load_platforms()
    if any(p["name"] == name for p in platforms):
        return False
    platforms.append({
        "id": str(uuid.uuid4()),
        "name": name,
        "currency": currency,
    })
    _save_json(PLATFORMS_FILE, platforms)
    return True


def update_platform(platform_id: str, **kwargs) -> bool:
    platforms = load_platforms()
    for p in platforms:
        if p["id"] == platform_id:
            p.update(kwargs)
            _save_json(PLATFORMS_FILE, platforms)
            return True
    return False


def delete_platform(platform_id: str) -> bool:
    platforms = load_platforms()
    updated = [p for p in platforms if p["id"] != platform_id]
    if len(updated) == len(platforms):
        return False
    _save_json(PLATFORMS_FILE, updated)
    return True


# ─── 수익 기록 CRUD ──────────────────────────────────────────

def load_earnings() -> list[dict]:
    return _load_json(EARNINGS_FILE)


def add_earning(
    platform_name: str,
    amount: float,
    record_date: str,
    memo: str = "",
) -> dict:
    earnings = load_earnings()
    new_record = {
        "id": str(uuid.uuid4()),
        "platform_name": platform_name,
        "amount": amount,
        "record_date": record_date,
        "memo": memo,
        "created_at": datetime.now().isoformat(),
    }
    earnings.append(new_record)
    _save_json(EARNINGS_FILE, earnings)
    return new_record


def update_earning(earning_id: str, **kwargs) -> bool:
    earnings = load_earnings()
    for e in earnings:
        if e["id"] == earning_id:
            e.update(kwargs)
            _save_json(EARNINGS_FILE, earnings)
            return True
    return False


def delete_earning(earning_id: str) -> bool:
    earnings = load_earnings()
    updated = [e for e in earnings if e["id"] != earning_id]
    if len(updated) == len(earnings):
        return False
    _save_json(EARNINGS_FILE, updated)
    return True


# ─── 데이터 분석 헬퍼 ──────────────────────────────────────────

def get_earnings_df() -> pd.DataFrame:
    earnings = load_earnings()
    if not earnings:
        return pd.DataFrame(columns=[
            "id", "platform_name", "amount",
            "record_date", "memo", "created_at",
        ])
    df = pd.DataFrame(earnings)
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
    df["record_date"] = pd.to_datetime(df["record_date"], errors="coerce")
    return df


def get_monthly_summary(year: int, month: int) -> dict:
    """지정 월의 수입 요약 통계를 반환"""
    df = get_earnings_df()
    if df.empty:
        return {"total": 0, "count": 0}

    mask = (df["record_date"].dt.year == year) & (df["record_date"].dt.month == month)
    monthly = df[mask]

    return {
        "total": monthly["amount"].sum(),
        "count": len(monthly),
    }


def get_platform_breakdown(year: int, month: int) -> pd.DataFrame:
    """선택 월의 플랫폼별 합계(금액 내림차순)를 반환"""
    empty = pd.DataFrame(columns=["platform_name", "amount"])
    df = get_earnings_df()
    if df.empty:
        return empty

    mask = (df["record_date"].dt.year == year) & (df["record_date"].dt.month == month)
    monthly = df[mask]
    if monthly.empty:
        return empty

    breakdown = (
        monthly.groupby("platform_name")["amount"].sum().reset_index()
    )
    return breakdown.sort_values("amount", ascending=False).reset_index(drop=True)


def get_monthly_trend(year: int, month: int, months: int = 6) -> pd.DataFrame:
    """선택 월 기준 직전 N개월(선택월 포함) 월별 총액을 반환"""
    empty = pd.DataFrame(columns=["month", "total"])

    anchor = pd.Timestamp(year=year, month=month, day=1)
    period_index = pd.period_range(end=anchor.to_period("M"), periods=months, freq="M")
    labels = [p.strftime("%Y-%m") for p in period_index]

    df = get_earnings_df()
    if df.empty:
        return empty

    valid = df.dropna(subset=["record_date"]).copy()
    if valid.empty:
        return empty

    valid["month"] = valid["record_date"].dt.strftime("%Y-%m")
    totals = valid.groupby("month")["amount"].sum()

    trend = pd.DataFrame({
        "month": labels,
        "total": [float(totals.get(label, 0)) for label in labels],
    })
    return trend


# ─── 월 목표 설정 ──────────────────────────────────────────────

SETTINGS_FILE = "data/settings.json"


def load_settings() -> dict:
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return {"monthly_goal": DEFAULT_MONTHLY_GOAL}


def save_settings(settings: dict):
    _ensure_data_dir()
    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)
