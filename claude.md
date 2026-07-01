# My Side-Hustle Tracker — AI 컨텍스트 문서

## 프로젝트 개요

부업 정산 통합 관리 시스템. 여러 부업처(쿠팡파트너스, 애드센스 등)의 수익을 한곳에서 기록·관리하고, 대시보드를 통해 정산 현황을 시각적으로 파악하는 Streamlit 웹 앱.

## 아키텍처

```
[Streamlit UI (app.py)]
        ↓
[Data Manager (data_manager.py)]  ←  비즈니스 로직 + CRUD
        ↓
[JSON Files (data/)]              ←  현재 저장소 (향후 DB 전환)
```

### 파일별 역할

| 파일 | 역할 |
|------|------|
| `app.py` | Streamlit UI, 4개 페이지(대시보드/플랫폼관리/수입입력/내역조회), 사이드바, CSS |
| `data_manager.py` | 모든 CRUD 함수, 데이터 분석 헬퍼 (월간 요약, 잔액 계산, 정산 가능 여부) |
| `constants.py` | 기본 플랫폼 9개 목록, 상태값, 색상, 파일 경로, 기본 목표금액 |
| `data/platforms.json` | 플랫폼 마스터 데이터 |
| `data/earnings.json` | 수익 기록 데이터 |
| `data/settings.json` | 사용자 설정 (월 목표 금액 등) |

## 데이터 스키마

### Platform
```json
{
  "id": "uuid",
  "name": "플랫폼명",
  "min_payout": 50000,
  "currency": "KRW"
}
```

### Earning
```json
{
  "id": "uuid",
  "platform_name": "플랫폼명",
  "amount": 15000,
  "status": "대기중 | 정산가능 | 입금완료",
  "record_date": "2026-03-15",
  "payout_date": "",
  "memo": "메모",
  "created_at": "ISO datetime"
}
```

## 핵심 비즈니스 로직

1. **정산 가능 여부**: 플랫폼별 누적 미지급(입금완료가 아닌) 잔액 ≥ 최소 정산금이면 '정산가능' 배지 표시. 이 배지는 `check_payout_ready()`로 계산되며 Earning의 `status="정산가능"` 값과는 별개다.
2. **상태 흐름**: 대기중 → 정산가능 → 입금완료 (입금완료 시 payout_date 자동 기록). 상태 문자열은 `constants.EARNING_STATUS`에서 가져온다.
3. **목표 달성률**: 이번 달 **입금완료** 금액 ÷ 월 목표 금액 (총수입이 아님 — `render_kpi_cards`는 `summary["paid"]` 사용)

## 실행

```bash
streamlit run app.py   # http://localhost:8501
```

## 기술 스택

- Python 3.10+
- Streamlit (UI 프레임워크)
- Pandas (데이터 처리)
- Plotly (시각화)

## 개발 컨벤션

- 한국어 UI, 한국어 변수명 최소화 (영어 변수명 사용)
- JSON 파일은 `data/` 디렉토리에 자동 생성
- `data_manager.py`의 함수만 데이터 파일에 접근 (app.py에서 직접 파일 I/O 하지 않음)
- 향후 DB 전환 시 `data_manager.py`만 수정하면 됨 (의존성 역전 원칙)

## 향후 고도화 (미구현, 메모만)

1. 환율 자동 계산 — 달러 수익 실시간 원화 환산 (환율 API 연동)
2. 수익 분석 리포트 — 플랫폼별 점유율 차트로 효율 분석
3. 정산 주기 자동 예측 — 과거 데이터 기반 다음 정산일 알림
4. 증빙 자료 첨부 — 정산 화면 캡처본 이미지 업로드
5. 부업처 정산 주기 자동 계산 — 익월 15일 등 주기 로직
6. SQLAlchemy를 통한 SQLite → MySQL 전환
