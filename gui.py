"""ApplicationGUI 클래스 (Gradio)

- 브라우저에서 실행되는 화면과 사용자 입력 관리
- gr.Blocks 안에 홈, 초기 재고 배분, 일별 운영, 최종 결과의 4개 화면 영역 구성
- 진행 단계에 따라 해당 화면 영역만 표시
- 진행 중인 도전은 세션별로 관리하고 완료한 도전은 같은 브라우저에 저장
- 7일 운영을 마친 도전의 최종 결과와 일별 결과를 저장해 홈 화면에서 도전별로 확인
- 홈에서 최고·평균 매출과 판매 전략 지표를 확인하고 도전별 7일 기록을 CSV로 다운로드
- 초기 배분 시 수용량·창고 재고를 확인하고, 일별 운영 시 당일 조건과 남은 재고를 확인
- 최종 결과에서 이전 최고 매출과의 차이와 다음 도전의 배분 제안 확인
- 도전 중 홈으로 이동 후 이어하기 가능 (진행 중인 도전의 화면 번호를 gr.State로 관리)
- 입력 오류는 gr.Warning 팝업 알림으로 안내
- 일별 운영 화면의 힌트 버튼으로 기온별 옷차림 이미지 팝업 표시 (숨긴 화면 영역을 CSS로 화면 위에 표시)
- 하루 진행 시 판매 결과를 시간대별로 나눠 차례로 표시 (yield 사용)
- 기본 테마의 대표색·보조색을 버건디로 통일 (주요 버튼, 선택 강조, 입력란 테두리, 링크 등)
"""

import base64
import csv
import io
import os
import time
from html import escape

import gradio as gr

# 화면 번호
HOME_SCREEN = 0        # 홈 (도전 기록)
ALLOCATION_SCREEN = 1  # 초기 재고 배분
DAILY_SCREEN = 2       # 일별 운영
RESULT_SCREEN = 3      # 최종 결과

# 표 열 이름
DAY_RESULT_HEADERS = ["Product ID", "Product", "Display Rank", "Demand", "Sold", "Lost Sales", "Revenue", "Remaining"]
FINAL_HEADERS = ["Product ID", "Product", "Initial Stock", "Total Sold", "Lost to Sold-Out", "Remaining (Before Return)"]
HISTORY_HEADERS = ["Challenge", "Total Revenue", "Total Sold", "Lost to Sold-Out"]

# 하루 판매 연출: 시간대 시작 시각(11시~19시)과 시간대별 수요 비율(%, 합 100)
# 점심(12~14시)과 저녁(17~19시)에 손님이 몰리는 고정 패턴
SALES_HOURS = [11, 12, 13, 14, 15, 16, 17, 18, 19]
HOURLY_DEMAND_RATIOS = [6, 14, 14, 8, 8, 10, 14, 16, 10]
# 연출 단계 간격 (초)
ANIMATION_STEP_SECONDS = 0.6

# 배분 수량 빠른 추가 버튼 값 (누를 때마다 누적, 창고 재고보다 큰 값은 버튼 생략)
QUICK_ALLOCATION_VALUES = [50, 100]

# 대표색: 버건디 (#6d2944 기준, 50은 흰색 쪽·950은 검은색 쪽으로 단계별 혼합)
# - 대표색 사용 위치: 500 주요 버튼, 600 버튼 마우스 올림, 50·200·300 선택 강조 배경·테두리
# - 보조색 사용 위치: 300 입력란 선택 시 테두리, 500~700 링크 글자
BURGUNDY = gr.themes.Color(
    c50="#f8f4f6", c100="#f0eaec", c200="#dacad0", c300="#bd9fab", c400="#99697c",
    c500="#6d2944", c600="#5d233a", c700="#4c1d30", c800="#3c1725", c900="#2c101b",
    c950="#1b0a11", name="burgundy",
)
# 앱 테마 (launch()에서 적용): 기본 테마의 대표색·보조색을 버건디로 교체
APP_THEME = gr.themes.Default(primary_hue=BURGUNDY, secondary_hue=BURGUNDY)

# 힌트 팝업: 기온별 옷차림 이미지 경로
TEMPERATURE_GUIDE_IMAGE = "images/temperature_guide.png"
# 화면 공통 CSS (launch()에서 적용)
# - 바깥 영역: 화면 전체를 어둡게 덮는 배경, 가운데 정렬
# - 안쪽 상자: 테마 배경색 사용 (다크 모드 대응), 화면보다 길면 상자 안에서 스크롤
# - Day별 결과 보기의 이전 날·다음 날 버튼 줄은 가운데 정렬
# - 홈 화면: 지표 카드, 상세 패널, 매출 그래프와 전략 분석, CSV 다운로드
# - 힌트 버튼: 다른 버튼과 구분되도록 연노랑 표시 (다크 모드에서는 어두운 황토 배경)
APP_CSS = """
.screen-title, .hint-row, .allocation-bar { align-items: center; }
.product-grid, .product-overview, .daily-layout {
    display: grid !important;
    align-items: stretch !important;
}
.product-overview { grid-template-columns: 40% minmax(0, 1fr); gap: 6px !important; }
.daily-layout { grid-template-columns: minmax(0, 1.25fr) minmax(0, 1fr); }
.product-grid {
    grid-template-columns: repeat(3, minmax(0, 1fr));
}
.product-card {
    border: 1px solid var(--block-border-color);
    border-radius: 12px !important;
    background: var(--block-background-fill) !important;
    padding: 14px !important;
    justify-content: space-between;
    height: 100%;
}
.product-info, .stock-list, .capacity, .sales-summary, .performance {
    color: var(--body-text-color);
    font-variant-numeric: tabular-nums;
    font-size: 14px;
}
.product-info {
    display: flex;
    flex-direction: column;
    gap: 5px;
    min-height: 144px;
}
.product-info b, .stock-list b { color: #873858; }
.dark .product-info b, .dark .stock-list b { color: #e0a2bc; }
.product-info span { margin-top: auto; font-size: 18px; font-weight: 600; }
.product-info small, .stock-list > div:first-child span { font-size: 13px; }
.allocation-controls { align-items: end; gap: 8px !important; }
.allocation-controls button { margin-bottom: 12px; }
.allocation-bar {
    position: sticky !important;
    bottom: 0;
    z-index: 5;
    padding: 12px 16px;
    background: var(--block-background-fill);
    border: 1px solid var(--block-border-color);
    border-radius: 12px;
    box-shadow: 0 -4px 16px #3010200a;
}
.capacity > div, .stock-list > div:first-child {
    display: flex;
    justify-content: space-between;
    gap: 6px;
    flex-wrap: wrap;
}
.capacity.over-limit { color: #ae233c; }
.dark .capacity.over-limit { color: #ffb4bc; }
.capacity progress, .stock-list progress, .day-progress {
    display: block;
    appearance: none;
    border: none;
    border-radius: 6px;
    overflow: hidden;
    background: var(--border-color-primary);
    --fill: #873858;
    width: 100%;
    height: 7px;
    margin-top: 6px;
}
.over-limit progress { --fill: #ce2038; }
progress.day-progress::-webkit-progress-bar, :is(.capacity, .stock-list) progress::-webkit-progress-bar {
    background: transparent;
}
progress.day-progress::-webkit-progress-value, :is(.capacity, .stock-list) progress::-webkit-progress-value {
    background: var(--fill);
}
progress.day-progress::-moz-progress-bar, :is(.capacity, .stock-list) progress::-moz-progress-bar {
    background: var(--fill);
}
.stock-list {
    display: grid;
    height: 100%;
    align-items: center;
    border-radius: 12px;
    border: 1px solid var(--block-border-color);
    padding: 0 16px;
}
.stock-list > div { padding: 10px 0; }
.stock-list > div + div {
    display: grid;
    align-items: center;
    grid-template-columns: 48px 1fr 84px;
    gap: 12px;
    border-top: 1px solid var(--block-border-color);
}
.stock-list img { width: 48px; height: 44px; object-fit: contain; border-radius: 6px; }
.stock-list span:last-child { text-align: right; }
.day-viewer:not(:has(.sales-summary)) { display: none !important; }
.sales-summary { display: flex; align-items: center; gap: 12px 32px; flex-wrap: wrap; }
.sales-summary > div { display: grid; gap: 4px; }
.sales-summary > div:first-child { margin-right: auto; }
.sales-summary strong { font-size: 18px; }
.performance {
    margin: 14px 0;
    padding: 16px;
    background: #f8f5f6;
    border-radius: 12px;
    line-height: 1.6;
}
.dark .performance { background: var(--panel-background-fill); }
@media (max-width: 1060px) {
    .product-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
}
@media (max-width: 700px) {
    .product-grid { grid-template-columns: 1fr; }
    .allocation-bar { gap: 8px !important; padding: 10px; }
    .allocation-bar > :first-child { flex-basis: 100%; }
    .allocation-bar button { flex-grow: 1 !important; min-width: 90px !important; }
    .sales-summary { gap: 10px; justify-content: space-between; }
    .sales-summary > div:first-child { width: 100%; }
    .sales-summary strong { font-size: 16px; }
    .stock-list { padding: 0 10px; font-size: 12px; }
    .stock-list > div + div { grid-template-columns: 38px 1fr 70px; gap: 8px; }
    .day-nav-row { gap: 6px !important; }
}

.day-nav-row { justify-content: center; }
.day-nav-row button { font-size: 14px; padding-inline: 6px; }
.home-actions { align-items: center; }
.home-metrics, .insights {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 14px;
    font-variant-numeric: tabular-nums;
    color: var(--body-text-color);
}
.home-metrics > div {
    display: grid;
    gap: 6px;
    padding: 18px 20px;
    border: 1px solid var(--block-border-color);
    border-radius: 12px;
    background: var(--block-background-fill);
    font-size: 14px;
    font-weight: 500;
}
.home-metrics > div:nth-child(2) { background: #6d2944; color: white; border-color: #6d2944; }
.home-metrics > div:nth-child(2) > * { color: white; }
.home-metrics strong { font-size: clamp(19px, 2.3vw, 28px); line-height: 1.2; }
.home-note { margin-top: 12px; color: var(--body-text-color); }
.history-detail-panel { padding: 18px !important; }
.history-total-text { overflow-x: auto; }
.history-total-text table {
    width: 100%;
    white-space: nowrap;
    font-variant-numeric: tabular-nums;
    background: var(--block-background-fill);
}
.insights { grid-template-columns: 1.2fr 1fr; }
.strategy { display: grid; align-content: start; gap: 10px; }
.strategy-name { font-weight: 600; margin-top: 4px; }
.strategy-metric {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: 4px;
    border-bottom: 1px solid var(--block-border-color);
    padding-bottom: 8px;
    font-size: 14px;
}
.strategy small { display: block; font-size: 13px; color: #625b65; }
.dark .strategy small { color: #cfc6d0; }
.strategy-metric b { font-size: 17px; }
.csv-links { display: flex; align-items: center; flex-wrap: wrap; gap: 10px; margin-top: 12px; font-size: 14px; }
.csv-links a {
    background: var(--block-background-fill);
    border: 1px solid var(--block-border-color);
    border-radius: 8px;
    padding: 8px 12px;
    font-weight: 600;
    text-decoration: none;
}
.csv-links a:hover { border-color: currentColor; }
@media (max-width: 800px) {
    .daily-layout, .insights, .home-metrics { grid-template-columns: 1fr; gap: 8px; }
    .home-metrics > div {
        display: flex;
        flex-wrap: wrap;
        align-items: center;
        justify-content: space-between;
        padding: 12px;
    }
    .history-detail-panel { padding: 8px !important; }
    .history-total-text table :is(th, td) { padding: 7px 4px; font-size: 12px; }
    .csv-links > span { width: 100%; }
    .csv-links a { font-size: 13px; padding: 8px; }
    .home-actions h2 { font-size: 18px; white-space: nowrap; }
    .home-actions button { flex-grow: 1 !important; min-width: 140px !important; }
}
.history-total-text table :is(th, td) { border-color: var(--block-border-color); text-align: right; }
.history-total-text table :is(th, td):first-child { text-align: left; }
.history-total-text th { background: var(--background-fill-secondary); }
.history-delete-row { justify-content: flex-end; }
.history-delete-row button { color: #982533; }
.dark .history-delete-row button { color: #ffb4bc; }
.history-detail-panel { background: #f8f5f6; }
.dark .history-detail-panel { background: var(--panel-background-fill); }
.history-total-text:has(span.md:empty) { display: none; }
.revenue-chart { display: grid; align-items: center; }
.revenue-chart, .strategy {
    padding: 14px;
    background: var(--block-background-fill);
    border: 1px solid var(--block-border-color);
    border-radius: var(--block-radius);
    color: var(--body-text-color);
    font-variant-numeric: tabular-nums;
}
.revenue-row {
    display: grid;
    grid-template-columns: 5.5em minmax(0, 1fr) 7em;
    gap: 8px;
    align-items: center;
    font-size: clamp(12px, 2vw, 14px);
    padding: 4px 0;
}
.revenue-row.is-selected { font-weight: bold; background: var(--background-fill-secondary); }
.revenue-row span:last-child { text-align: right; }
.revenue-track { background: var(--border-color-primary); border-radius: 4px; }
.revenue-bar { height: 10px; border-radius: 4px; background: #873858; }
.dark .revenue-bar { background: #e0a2bc; }
.revenue-bar.series-1 { background: #287e7b; }
.dark .revenue-bar.series-1 { background: #72c9bf; }
.hint-row button.hint-button {
    background: #fef3c7;
    border-color: #fcd34d;
    color: #78350f;
}
.hint-row button.hint-button:hover { background: #fde68a; }
.dark .hint-row button.hint-button {
    background: #78350f;
    border-color: #b45309;
    color: #fef3c7;
}
.dark .hint-row button.hint-button:hover { background: #92400e; }
.hint-popup {
    position: fixed !important;
    inset: 0;
    z-index: 1000;
    background: rgba(0, 0, 0, 0.5);
    justify-content: center;
    align-items: center;
}
.hint-popup-box {
    flex: 0 0 auto !important;
    width: min(460px, 90vw);
    min-width: 0 !important;
    max-height: 90vh;
    overflow-y: auto;
    padding: 16px;
    border-radius: var(--radius-lg);
    background: var(--background-fill-primary);
    box-shadow: var(--shadow-drop-lg);
}
"""

# 홈 화면: 도전 기록이 없을 때 안내 문구
NO_HISTORY_TEXT = "No challenges yet. Press New Challenge to start."

# 홈 화면 이어하기 버튼 HTML id (새 도전 확인창에서 진행 중인 도전 여부 확인에 사용)
CONTINUE_BUTTON_ID = "continue-challenge-button"
# 새 도전 버튼 확인창 (브라우저 confirm, 버튼 클릭 시 Python 처리 전에 실행)
# - 이어하기 버튼이 보이면(진행 중인 도전 있음) 확인창 표시, 없으면 확인 없이 진행
# - 확인 여부를 숨김 체크박스 값으로 전달 (취소: False)
NEW_CHALLENGE_CONFIRM_JS = f"""
(simulation, confirmed) => {{
    const button = document.getElementById("{CONTINUE_BUTTON_ID}");
    const inProgress = button !== null && button.offsetParent !== null;
    const ok = !inProgress || window.confirm("Start a new challenge? Your challenge in progress will be discarded.");
    return [simulation, ok];
}}
"""


# 기록 삭제는 새 도전 시작과 마찬가지로 브라우저에서 먼저 확인한다.
DELETE_SELECTED_JS = """
(simulation, history, progress, number) => {
    const ok = number != null && window.confirm(
        "Delete Challenge " + number + " and all 7 daily results? This cannot be undone."
    );
    return [simulation, history, progress, number, ok];
}
"""

DELETE_ALL_JS = """
(simulation, history, progress) => {
    const ok = window.confirm(
        "Delete all completed challenges (" + history.length + ") from this browser? " +
        "Your current challenge will be kept. This cannot be undone."
    );
    return [simulation, history, progress, ok];
}
"""


def _formatWon(amount):
    """금액 문자열 반환 (예: 62000 → "62,000원")"""
    return f"₩{amount:,}"


def _units(quantity):
    """수량에 맞춰 단수·복수 단위를 붙인다."""
    return f"{quantity:,} unit" if quantity == 1 else f"{quantity:,} units"


def _allocationSummary(total, capacity, warnings=()):
    """배분 합계와 수용량, 상품별 창고 재고 초과 안내를 함께 표시한다."""
    remaining = capacity - total
    status = f"{remaining:,} left" if remaining >= 0 else f"Over by {-remaining:,}"
    invalid = " over-limit" if remaining < 0 or warnings else ""
    note = f'<small>{escape(" · ".join(warnings))}</small>' if warnings else ""
    return (
        f'<div class="capacity{invalid}" role="status">'
        f'<div><strong>Allocated {total:,} / {capacity:,}</strong><b>{status}</b></div>'
        f'<progress aria-label="Allocated units" value="{min(total, capacity)}" max="{capacity}"></progress>'
        f'{note}</div>'
    )


def _addQuickAllocation(current, quantity, stock):
    """빠른 추가 버튼 클릭 시 새 배분 수량 반환

    - 현재 입력값에 버튼 수량 누적 (빈 칸은 0으로 간주)
    - 창고 재고 초과 시 창고 재고에서 멈춤
    """
    return min(int(current or 0) + quantity, stock)


def _screenUpdates(screen):
    """화면 번호에 해당하는 화면 영역만 표시하는 4개 화면의 표시 여부 반환"""
    return tuple(
        gr.Column(visible=(screen == number))
        for number in (HOME_SCREEN, ALLOCATION_SCREEN, DAILY_SCREEN, RESULT_SCREEN)
    )


def _metrics(cards):
    """홈·일별 운영·최종 결과에서 사용하는 세 가지 지표 카드."""
    items = "".join(
        f'<div><span>{escape(label)}</span><strong>{escape(value)}</strong></div>'
        for label, value in cards
    )
    return f'<div class="home-metrics">{items}</div>'


def _dayInfo(simulation, temperature_band_labels):
    """현재 영업일의 날씨·기온과 영업 시작 전 누적 실적을 표시한다."""
    info = simulation.getDayInfo()
    day = info["day"]
    band = info["temperature_band"]
    results = simulation.getDailyResults()
    revenue = sum(r["total_revenue"] for r in results)
    stock = sum(simulation.getStock(p.getProductId()) for p in simulation.getProducts())
    cards = _metrics([
        (f"Day {day} · {info['weekday']} · {temperature_band_labels[band]} ({band})",
         f"{info['weather']} · {info['temperature']}°C"),
        ("Revenue Before Opening", _formatWon(revenue)),
        ("Opening Stock", _units(stock)),
    ])
    notice = "" if stock else '<div class="home-note">No stock left. Run Day with all ranks empty.</div>'
    return f'{cards}<progress class="day-progress" aria-label="Current day" value="{day}" max="7"></progress>{notice}'


def _stockList(simulation):
    """당일 시작 재고와 최초 배분량을 비교한다. 배분하지 않은 상품은 품절과 구분한다."""
    results = simulation.getDailyResults()
    rows = ['<div class="stock-list"><div><strong>Current Stock</strong><span>Left / Initial</span></div>']
    for product in simulation.getProducts():
        pid = product.getProductId()
        stock = simulation.getStock(pid)
        initial = stock + sum(r["sold"][pid] for r in results)
        status = f"{stock:,} / {initial:,}" if stock else ("Sold out" if initial else "Not stocked")
        image = product.getImagePath()
        photo = (f'<img src="/gradio_api/file={escape(os.path.abspath(image))}" alt="">'
                 if os.path.exists(image) else "<span></span>")
        rows.append(
            f'<div>{photo}<span><b>{escape(pid)}</b> · {escape(product.getName())}</span>'
            f'<span>{status}<progress aria-label="{escape(pid)} stock" '
            f'value="{stock}" max="{initial or 1}"></progress></span></div>'
        )
    return "".join(rows) + "</div>"


def _rankDropdownUpdates(simulation):
    """1·2·3순위 상품 선택란 갱신값 3개 반환

    - 선택지: 재고 있는 상품만 ("ID · 상품명" 표시, 상품 ID 전달)
    - 선택 해제 (value=None)
    - 재고 있는 상품 수만큼 앞 순위부터 활성화, 나머지 순위 비활성화
    """
    in_stock_ids = simulation.getInStockProductIds()
    choices = [
        (f"{product.getProductId()} · {product.getName()}", product.getProductId())
        for product in simulation.getProducts()
        if product.getProductId() in in_stock_ids
    ]
    return [
        gr.Dropdown(choices=choices, value=None, interactive=(index < len(in_stock_ids)))
        for index in range(3)
    ]


def _dayResultText(results, day, temperature_band_labels):
    """해당 영업일의 요일·날씨·기온, 당일 매출, 그날까지의 누적 매출 문구 반환

    - results: 일별 결과 리스트, day: 표시할 영업일 (1부터)
    - temperature_band_labels: 기온 구간별 체감 라벨
    """
    result = results[day - 1]
    total = sum(daily["total_revenue"] for daily in results[:day])
    return (
        f"### Day {result['day']} ({result['weekday']}) Results\n"
        f"Weather: {result['weather']} · Temp: {result['temperature']}°C "
        f"({temperature_band_labels[result['temperature_band']]}, {result['temperature_band']})  \n"
        f"Daily Revenue: {_formatWon(result['total_revenue'])} · Total Revenue: {_formatWon(total)}"
    )


def _dayResultRows(simulation, result, sort_demand=None):
    """해당 영업일의 상품별 운영 결과 표 데이터 반환

    - 행 순서: 수요 높은 순, 수요가 같으면 상품 ID 순
    - sort_demand: 정렬 기준 수요 {상품 ID: 수요}, 생략 시 result의 수요 사용
      (판매 연출 중에는 그날 최종 수요를 넘겨 행 순서 고정)
    - 진열 순위: 1~3순위 상품은 "n순위", 나머지 상품은 "-"
    - 잔여 재고: 0이면 "품절"
    """
    if sort_demand is None:
        sort_demand = result["demand"]
    products = sorted(
        simulation.getProducts(),
        key=lambda product: (-sort_demand[product.getProductId()], product.getProductId()),
    )
    rows = []
    for product in products:
        product_id = product.getProductId()
        if product_id in result["order"]:
            rank = f"Rank {result['order'].index(product_id) + 1}"
        else:
            rank = "-"
        rows.append([
            product_id,
            product.getName(),
            rank,
            result["demand"][product_id],
            result["sold"][product_id],
            result["lost"][product_id],
            _formatWon(result["revenue"][product_id]),
            result["remaining"][product_id] if result["remaining"][product_id] > 0 else "Sold Out",
        ])
    return rows


def _hourlySteps(simulation, result):
    """하루 결과를 시간대별 누적 값으로 나눈 연출 단계 목록 반환

    - 각 단계: result와 같은 구성의 dict + hour(시간대 시작 시각), sold_out(그때까지 품절된 (시각, 상품 ID) 목록)
    - 누적 수요: 하루 수요 × 누적 비율 (소수점 버림, 마지막 단계는 하루 수요와 같음)
    - 누적 판매량: min(누적 수요, 그날 시작 재고), 놓친 판매량: 누적 수요 − 누적 판매량
    - 마지막 단계의 수요·판매량·매출·잔여 재고는 result와 동일
    """
    prices = {product.getProductId(): product.getPrice() for product in simulation.getProducts()}
    start_stock = {product_id: result["sold"][product_id] + result["remaining"][product_id]
                   for product_id in prices}
    steps = []
    sold_out = []
    cumulative_ratio = 0
    previous_remaining = dict(start_stock)
    for hour, ratio in zip(SALES_HOURS, HOURLY_DEMAND_RATIOS):
        cumulative_ratio += ratio
        demand = {product_id: result["demand"][product_id] * cumulative_ratio // 100
                  for product_id in prices}
        sold = {product_id: min(demand[product_id], start_stock[product_id]) for product_id in prices}
        remaining = {product_id: start_stock[product_id] - sold[product_id] for product_id in prices}
        for product_id in prices:
            if previous_remaining[product_id] > 0 and remaining[product_id] == 0:
                sold_out.append((hour, product_id))
        revenue = {product_id: sold[product_id] * prices[product_id] for product_id in prices}
        steps.append({
            **result,
            "hour": hour,
            "demand": demand,
            "sold": sold,
            "lost": {product_id: demand[product_id] - sold[product_id] for product_id in prices},
            "revenue": revenue,
            "remaining": remaining,
            "total_revenue": sum(revenue.values()),
            "sold_out": list(sold_out),
        })
        previous_remaining = remaining
    return steps


def _salesSummary(results, result, temperature_band_labels):
    """시간대별 영업과 마감 결과를 같은 형식으로 표시한다."""
    day = result["day"]
    total = sum(daily["total_revenue"] for daily in results[:day - 1]) + result["total_revenue"]
    hour = result.get("hour")
    title = f"Open · {hour}:00–{hour + 1}:00" if hour is not None else "Results"
    band = result["temperature_band"]
    weather = f"{result['weather']} · {result['temperature']}°C ({temperature_band_labels[band]}, {band})"
    sold_out = " · ".join(f"{pid} at {time}:00" for time, pid in result.get("sold_out", []))
    note = f'<div class="home-note">Sold out · {escape(sold_out)}</div>' if sold_out else ""
    return (
        f'<div class="sales-summary"><div><strong>Day {day} ({escape(result["weekday"])}) {title}</strong>'
        f'<span>{escape(weather)}</span></div>'
        f'<div><span>Daily Revenue</span><strong>{_formatWon(result["total_revenue"])}</strong></div>'
        f'<div><span>Total Revenue</span><strong>{_formatWon(total)}</strong></div></div>{note}'
    )


def _dayViewUpdates(simulation, day, temperature_band_labels):
    """Day별 결과 보기 영역의 화면 값 반환

    - day: 표시할 영업일 (1부터), 0이면 결과 영역 숨김
    - temperature_band_labels: 기온 구간별 체감 라벨
    - 첫 날에서는 이전 버튼, 마지막으로 진행한 날에서는 다음 버튼 비활성
    - 반환 순서: 결과 요약, 결과 표, 이전 버튼, 다음 버튼
    """
    results = simulation.getDailyResults()
    if day == 0:
        return ("", [],
                gr.Button(interactive=False), gr.Button(interactive=False))
    return (
        _salesSummary(results, results[day - 1], temperature_band_labels),
        _dayResultRows(simulation, results[day - 1]),
        gr.Button(interactive=(day > 1)),
        gr.Button(interactive=(day < len(results))),
    )


def _finalResultText(final_results):
    """7일간 총매출 안내 문구 반환"""
    return f"## 7-Day Total Revenue: {_formatWon(final_results['total_revenue'])}"


def _finalResultRows(simulation, final_results):
    """상품별 초기 배분량, 누적 판매량, 품절로 놓친 판매량, 창고 반환 전 잔여 재고 표 데이터 반환

    - 운영 중 재입고가 없으므로 초기 배분량은 누적 판매량과 반환 전 잔여 재고의 합

    - 행 순서: 누적 판매량 높은 순, 판매량이 같으면 상품 ID 순
    """
    products = sorted(
        simulation.getProducts(),
        key=lambda product: (-final_results["sold"][product.getProductId()], product.getProductId()),
    )
    return [
        [
            product.getProductId(),
            product.getName(),
            final_results["sold"][product.getProductId()] + final_results["remaining"][product.getProductId()],
            final_results["sold"][product.getProductId()],
            final_results["lost"][product.getProductId()],
            final_results["remaining"][product.getProductId()],
        ]
        for product in products
    ]


def _challengeName(number):
    """도전 이름 반환 (예: 1 → "Challenge 1")"""
    return f"Challenge {number}"


def _numberedHistory(history):
    """기존 저장 번호와 관계없이 남은 기록에 완료 순서대로 1부터 번호를 매긴다."""
    return dict(enumerate(history, start=1))


def _dashboard(history, message):
    """현재 남은 완료 기록의 도전 수, 최고 매출, 평균 매출을 표시한다."""
    revenues = [record["total_revenue"] for record in history]
    best = _formatWon(max(revenues)) if revenues else "—"
    average = _formatWon(round(sum(revenues) / len(revenues))) if revenues else "—"
    cards = (
        ("Completed Challenges", f"{len(history):,}"),
        ("Highest Revenue", best),
        ("Average Revenue", average),
    )
    note = f'<div class="home-note">{escape(message)}</div>' if message else ""
    return _metrics(cards) + note


def _historyRows(records):
    """도전 기록 목록 표 데이터 반환 (도전, 총매출, 총판매량, 품절로 놓친 판매량)

    - 도전 순서대로 표시하고 최고 매출은 동점까지 모두 표시한다.
    """
    best = max((record["total_revenue"] for record in records.values()), default=None)
    return [
        [
            _challengeName(number) + (" 🏆" if final_results["total_revenue"] == best else ""),
            _formatWon(final_results["total_revenue"]),
            sum(final_results["sold"].values()),
            sum(final_results["lost"].values()),
        ]
        for number, final_results in records.items()
    ]


def _revenueChart(challenges, day):
    """선택한 도전들의 일별 매출을 같은 척도로 표시. 전체 매출이 0원일 때도 처리."""
    peak = max(r["total_revenue"] for _, c in challenges for r in c["daily_results"]) or 1
    chart = ['<div class="revenue-chart"><strong>Daily Revenue</strong>']
    days = zip(*(record["daily_results"] for _, record in challenges), strict=True)
    for index, results in enumerate(days, start=1):
        selected = " is-selected" if index == day else ""
        for series, result in enumerate(results):
            amount = result["total_revenue"]
            label = f"Day {index}"
            if len(challenges) > 1:
                label += f" · C{challenges[series][0]}"
            chart.append(
                f'<div class="revenue-row{selected}"><span>{label}</span>'
                f'<div class="revenue-track"><div class="revenue-bar series-{series}" '
                f'style="width:{100 * amount / peak:.2f}%"></div></div>'
                f'<span>{_formatWon(amount)}</span></div>'
            )
    return "".join(chart) + "</div>"


def _comparisonText(challenges, day):
    """같은 기간의 매출, 판매량, 품절 손실과 두 도전 간 차이를 표시."""
    (first, a), (second, b) = challenges
    if day:
        a, b = a["daily_results"][day - 1], b["daily_results"][day - 1]
    title = f"Day {day} ({a['weekday']})" if day else "All 7 Days"
    lines = [
        f"### {title} · {_challengeName(first)} vs {_challengeName(second)}",
        f"| Metric | C{first} | C{second} | C{first} − C{second} |",
        "|:--|--:|--:|--:|",
    ]
    for name, x, y, unit in (
        ("Revenue", a["total_revenue"], b["total_revenue"], "₩"),
        ("Sold", sum(a["sold"].values()), sum(b["sold"].values()), ""),
        ("Lost Sales", sum(a["lost"].values()), sum(b["lost"].values()), ""),
    ):
        sign = "+" if x > y else "−" if x < y else ""
        lines.append(f"| {name} | {unit}{x:,} | {unit}{y:,} | {sign}{unit}{abs(x - y):,} |")
    return "\n".join(lines)


def _rate(sold, total):
    """판매율과 소진율은 분모가 0이면 계산하지 않는다."""
    return f"{sold / total:.1%}" if total else "—"


def _strategyAnalysis(products, challenges, day):
    """선택 기간의 수요 충족률, 기초 재고 소진율, 품절 손실 추정액을 도전별로 계산한다.

    - 재입고가 없어 기초 재고는 해당 기간 판매량과 기말 재고의 합이다.
    - 품절 손실은 상품별로 놓친 수량에 판매가를 곱한 금액의 합이다.
    """
    period = f"Day {day}" if day else "All 7 Days"
    html = [f'<div class="strategy"><strong>Sales Strategy · {period}</strong>']
    for number, record in challenges:
        result = record["daily_results"][day - 1] if day else record
        sold = sum(result["sold"].values())
        lost = sum(result["lost"].values())
        stock = sold + sum(result["remaining"].values())
        losses = {p.getProductId(): result["lost"][p.getProductId()] * p.getPrice() for p in products}
        missed = sum(losses.values())
        if len(challenges) > 1:
            html.append(f'<div class="strategy-name">{_challengeName(number)}</div>')
        for label, value, note in (
            ("Demand Fulfilled", _rate(sold, sold + lost), f"{sold:,} of {sold + lost:,} requested units"),
            ("Sell-through", _rate(sold, stock), f"{sold:,} of {stock:,} opening units"),
            ("Est. Lost Revenue", _formatWon(missed), f"{lost:,} unfilled units at listed prices"),
        ):
            html.append(f'<div class="strategy-metric"><div>{label}<small>{note}</small></div><b>{value}</b></div>')
        if missed:
            top = max(losses, key=losses.get)
            html.append(f'<small>Largest shortfall · {escape(top)} · {_formatWon(losses[top])}</small>')
    return "".join(html) + "</div>"


def _challengeCsv(products, record, number):
    """한 도전의 전체 영업일을 상품별로 내보낸다. 원화·수량은 스프레드시트용 숫자로 유지."""
    buffer = io.StringIO(newline="")
    writer = csv.writer(buffer)
    writer.writerow([
        "Challenge", "Day", "Weekday", "Weather", "Temperature (°C)", "Product ID", "Product",
        "Unit Price (KRW)", "Initial Stock", "Opening Stock", "Display Rank", "Demand", "Sold",
        "Lost Sales", "Revenue (KRW)", "Est. Lost Revenue (KRW)", "Remaining",
    ])
    for day, result in enumerate(record["daily_results"], start=1):
        for product in products:
            pid = product.getProductId()
            price = product.getPrice()
            order = result["order"]
            sold = result["sold"][pid]
            remaining = result["remaining"][pid]
            lost = result["lost"][pid]
            row = [
                number, day, result["weekday"], result["weather"], result["temperature"], pid,
                product.getName(), price, record["sold"][pid] + record["remaining"][pid],
                sold + remaining, order.index(pid) + 1 if pid in order else "",
                result["demand"][pid], sold, lost, result["revenue"][pid], lost * price, remaining,
            ]
            # 브라우저 저장소에서 읽은 문자열이 스프레드시트 수식으로 실행되지 않도록 처리
            writer.writerow(
                "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v
                for v in row
            )
    return buffer.getvalue().encode("utf-8-sig")


def _historyInsights(simulation, challenges, day):
    """서버에 사용자 파일을 남기지 않고 각 도전의 7일 CSV를 다운로드 링크로 제공한다."""
    products = simulation.getProducts()
    links = []
    for number, record in challenges:
        content = base64.b64encode(_challengeCsv(products, record, number)).decode("ascii")
        links.append(
            f'<a download="challenge-{number}-7-days.csv" href="data:text/csv;base64,{content}">'
            f'↓ {_challengeName(number)} CSV</a>'
        )
    return (
        f'<div class="insights">{_revenueChart(challenges, day)}'
        f'{_strategyAnalysis(products, challenges, day)}</div>'
        f'<div class="csv-links"><span>Download all 7 days</span>{"".join(links)}</div>'
    )


def _nextAllocationTip(simulation, record):
    """동일한 진열·수요를 가정해 창고 재고와 팝업 공간 안에서 가능한 배분 변경을 제안한다."""
    remaining = record["remaining"]
    unused = simulation.getCapacity() - sum(record["sold"].values()) - sum(remaining.values())
    donor = max(remaining, key=remaining.get)
    candidates = []
    for product in simulation.getProducts():
        pid = product.getProductId()
        # 행사 종료 시 반환된 재고는 이미 최초 배분량에 포함된다.
        extra = simulation.getWarehouseStock(pid) - remaining[pid]
        quantity = min(record["lost"][pid], extra, unused + remaining[donor])
        if quantity > 0:
            candidates.append((quantity * product.getPrice(), quantity, pid))
    if not candidates:
        if not any(record["lost"].values()):
            return "All demand was met. Try a different display order to increase sales."
        return "Try ranking higher-priced products earlier to make the most of limited stock."
    _, quantity, target = max(candidates)
    tip = f"Try adding {_units(quantity)} of {target}."
    if quantity > unused:
        tip += f" Reduce {donor} by {_units(quantity - unused)} to make room."
    return tip + " This assumes the same demand as this week."


def _finalReport(simulation, record, history):
    """7일 성과, 종전 최고 매출 대비 차이, 배분 제안과 전체 기록 다운로드."""
    revenue = record["total_revenue"]
    cards = _metrics([
        ("Total Sold", _units(sum(record["sold"].values()))),
        ("7-Day Total Revenue", _formatWon(revenue)),
        ("Returned to Warehouse", _units(sum(record["remaining"].values()))),
    ])
    number = len(history) + 1
    performance = "First challenge completed"
    if history:
        difference = revenue - max(item["total_revenue"] for item in history)
        if difference > 0:
            performance = f"New personal best · {_formatWon(difference)} above your previous best"
        elif difference < 0:
            performance = f"{_formatWon(-difference)} below your personal best"
        else:
            performance = "Matched your personal best"
    return (
        f'{cards}<div class="performance"><strong>Challenge {number} · {performance}</strong>'
        f'<div>Next challenge · {escape(_nextAllocationTip(simulation, record))}</div></div>'
        f'{_historyInsights(simulation, [(number, record)], 0)}'
    )


def _historyDetailUpdates(simulation, records, number, day, compare, temperature_band_labels):
    """도전·기간 선택에 따라 요약, 상품별 표, 분석과 CSV 링크 갱신. 비교 시 상품별로 행을 묶어 표시."""
    if number not in records or day is None:
        return "", [], ""
    challenge = records[number]
    challenges = [(number, challenge)]
    if compare in records and compare != number:
        challenges.append((compare, records[compare]))

    headers = DAY_RESULT_HEADERS if day else FINAL_HEADERS
    rows = []
    for n, record in challenges:
        if day:
            products = _dayResultRows(simulation, record["daily_results"][day - 1])
        else:
            products = _finalResultRows(simulation, record)
        if len(challenges) == 2:
            for row in products:
                row.insert(2, _challengeName(n))
        rows.extend(products)

    if len(challenges) == 2:
        text = _comparisonText(challenges, day)
        headers = [*headers[:2], "Challenge", *headers[2:]]
        rows.sort(key=lambda row: row[0])
    elif day:
        text = _dayResultText(challenge["daily_results"], day, temperature_band_labels)
    else:
        text = _finalResultText(challenge)
    return text, {"headers": headers, "data": rows}, _historyInsights(simulation, challenges, day)


def _compareDropdown(records, number, compare=0):
    """기준 도전은 비교 대상에서 제외한다."""
    choices = [("No comparison", 0)] + [
        (_challengeName(n), n) for n in records if n != number
    ]
    return gr.Dropdown(choices=choices, value=compare if compare in records and compare != number else 0,
                       visible=len(records) > 1, interactive=bool(number))


def _progressText(simulation, history, progress):
    """진행 중인 도전 안내 문구 반환

    - 도전 번호: 남은 완료 기록 수 + 1
    - 진행 단계: 재고 배분 화면이면 "Allocation", 일별 운영 화면이면 다음에 진행할 영업일
    - 예: "Challenge 3 in progress · Day 4"
    """
    if progress == ALLOCATION_SCREEN:
        stage = "Allocation"
    else:
        stage = f"Day {len(simulation.getDailyResults()) + 1}"
    return f"{_challengeName(len(history) + 1)} in progress · {stage}"


def _homeUpdates(simulation, history, progress, temperature_band_labels):
    """홈 화면 값 반환

    - progress: 진행 중인 도전의 화면 번호 (None: 없음)
    - 기록 없음: 시작 또는 진행 중 안내와 지표 카드만 표시하고 기존 상세 정보 비움
    - 기록 있음: 가장 최근 도전의 7일 종합 결과 표시
    - 반환 순서: 지표, 이어하기·새 도전 버튼, 기록 영역, 목록, 선택란 3개, 요약, 상품 표, 분석
    """
    in_progress = progress is not None
    message = _progressText(simulation, history, progress) if in_progress else ""
    if not history and not in_progress:
        message = NO_HISTORY_TEXT
    overview = (
        _dashboard(history, message),
        gr.Button(visible=in_progress),
        gr.Button(variant="secondary" if in_progress else "primary"),
        gr.Column(visible=bool(history)),
    )

    if not history:
        return (
            *overview, [],
            gr.Dropdown(choices=[], value=None, interactive=False),
            gr.Dropdown(choices=[], value=None, interactive=False),
            _compareDropdown({}, None), "", [], "",
        )
    records = _numberedHistory(history)
    latest = len(history)
    choices = [(_challengeName(number), number) for number in records]
    # 모든 도전은 같은 7일 일정을 사용하므로 도전을 바꿔도 선택한 일차를 유지한다.
    periods = [("All 7 Days", 0)] + [
        (f"Day {result['day']} ({result['weekday']})", result["day"])
        for result in history[-1]["daily_results"]
    ]
    return (
        *overview,
        _historyRows(records),
        gr.Dropdown(choices=choices, value=latest, interactive=True),
        gr.Dropdown(choices=periods, value=0, interactive=True),
        _compareDropdown(records, latest),
        *_historyDetailUpdates(simulation, records, latest, 0, 0, temperature_band_labels),
    )


class ApplicationGUI:
    def __init__(self, simulation, temperature_band_labels):
        # main.py에서 생성한 Simulation 객체. launch()에서 gr.State의 초기값으로 사용하며,
        # gr.State가 세션마다 복사하여 세션별로 재고·진행 일차·판매 결과 유지
        self._simulation = simulation
        # main.py에서 전달한 기온 구간별 체감 라벨 (화면 표시용)
        self._temperature_band_labels = temperature_band_labels
        # 현재 표시할 화면 번호 (0: 홈, 1: 초기 재고 배분, 2: 일별 운영, 3: 최종 결과).
        # launch()에서 gr.State의 초기값으로 사용하며, 화면 영역의 표시 여부 결정
        self._current_screen = HOME_SCREEN

        # 화면 메서드에서 만든 Gradio 컴포넌트 (launch()에서 이벤트 연결에 사용)
        self._simulation_state = None   # 세션별 Simulation 객체 gr.State
        self._screen_state = None       # 세션별 화면 번호 gr.State
        self._view_day_state = None     # 세션별 Day별 결과 보기에서 보고 있는 영업일 gr.State (0: 없음)
        self._history_state = None      # 브라우저에 저장한 완료 도전의 최종 결과와 일별 결과
        self._progress_state = None     # 세션별 진행 중인 도전의 화면 번호 gr.State (None: 없음)
        self._confirm_checkbox = None   # 새 도전·기록 삭제 확인창 결과 전달용 숨김 체크박스
        self._home_screen = None        # 홈 화면 영역
        self._home_text = None          # 지표 카드와 진행 중인 도전 안내
        self._continue_button = None    # 이어하기 버튼 (진행 중인 도전이 있을 때만 표시)
        self._new_challenge_button = None
        self._history_table = None      # 도전 기록 목록 표
        self._history_section = None    # 완료 기록이 있을 때만 표시
        self._delete_selected = None
        self._delete_all = None
        self._history_dropdown = None   # 상세 결과를 볼 도전 선택란
        self._history_period = None     # 7일 종합 또는 영업일 선택란
        self._history_result_text = None  # 선택한 기간의 결과 요약
        self._history_compare = None    # 비교 대상 도전 선택란
        self._history_insights = None  # 매출 그래프, 전략 분석과 CSV 다운로드
        self._history_result_table = None # 선택한 도전의 상품별 결과 표
        self._allocation_screen = None  # 초기 재고 배분 화면 영역
        self._allocation_inputs = []    # 상품별 배분 수량 입력란 6개 (상품 순서)
        self._quick_buttons = []        # 빠른 추가 버튼 (버튼, 대상 입력란, 수량, 창고 재고) 목록
        self._allocation_summary = None # 배분 합계·남은 수량 문구
        self._start_button = None
        self._allocation_home_button = None
        self._daily_screen = None       # 일별 운영 화면 영역
        self._day_info = None           # 당일 일차·요일·날씨·기온
        self._hint_button = None        # 기온별 옷차림 힌트 버튼 (판매 연출 중 잠금)
        self._hint_popup = None         # 기온별 옷차림 힌트 팝업 영역 (처음에는 숨김)
        self._hint_close_button = None
        self._stock_list = None        # 상품별 현재 재고 목록
        self._rank_dropdowns = []       # 1·2·3순위 상품 선택란 3개
        self._next_day_button = None
        self._daily_viewer = ()         # 일별 운영 화면의 Day별 결과 보기 (요약, 표, 이전 버튼, 다음 버튼)
        self._daily_home_button = None
        self._result_screen = None      # 최종 결과 화면 영역
        self._final_result_text = None  # 7일 성과와 다음 도전 제안
        self._final_result_table = None # 상품별 최종 결과 표
        self._final_viewer = ()         # 최종 결과 화면의 Day별 결과 보기 (요약, 표, 이전 버튼, 다음 버튼)
        self._result_home_button = None

    def showHomeScreen(self):
        """홈 화면에 지표 카드, 완료 기록 목록, 도전별 상세·비교 영역을 표시한다."""
        with gr.Column(visible=(self._current_screen == HOME_SCREEN)) as screen:
            with gr.Row(equal_height=True, elem_classes=["home-actions"]):
                gr.Markdown("## My Challenges")
                self._continue_button = gr.Button(
                    "Continue Challenge", variant="primary", visible=False, elem_id=CONTINUE_BUTTON_ID,
                    scale=0, min_width=180
                )
                self._new_challenge_button = gr.Button("New Challenge", variant="primary", scale=0, min_width=160)
            self._home_text = gr.HTML(_dashboard([], NO_HISTORY_TEXT), apply_default_css=False)
            with gr.Column(visible=False) as self._history_section:
                self._history_table = gr.Dataframe(
                    headers=HISTORY_HEADERS, label="Challenge History", interactive=False,
                    max_height=250
                )
                with gr.Column(variant="panel", elem_classes=["history-detail-panel"]):
                    gr.Markdown("### Results & Comparison")
                    with gr.Row():
                        self._history_dropdown = gr.Dropdown(
                            choices=[], value=None, label="Challenge Details", interactive=False, min_width=190
                        )
                        self._history_period = gr.Dropdown(
                            choices=[], value=None, label="View Results", interactive=False, min_width=190
                        )
                        self._history_compare = gr.Dropdown(
                            choices=[], value=None, label="Compare with", visible=False, min_width=190
                        )
                    self._history_result_text = gr.Markdown(elem_classes=["history-total-text"])
                    self._history_insights = gr.HTML(apply_default_css=False)
                    self._history_result_table = gr.Dataframe(
                        headers=FINAL_HEADERS, label="Results by Product", interactive=False
                    )
                    with gr.Row(elem_classes=["history-delete-row"]):
                        self._delete_selected = gr.Button("Delete Selected", size="sm", scale=0, min_width=140)
                        self._delete_all = gr.Button("Delete All History", size="sm", scale=0, min_width=140)
            gr.Markdown("Completed challenges are saved in this browser. Unfinished challenges reset on reload.")
        self._home_screen = screen

    def showAllocationScreen(self):
        """상품별 배분 카드와 수용량 표시, 시작·홈 버튼을 구성한다."""
        with gr.Column(visible=(self._current_screen == ALLOCATION_SCREEN)) as screen:
            gr.Markdown("## Initial Stock Allocation\nChoose stock for all 7 days. You cannot restock once sales begin.")
            with gr.Row(elem_classes=["product-grid"]):
                for product in self._simulation.getProducts():
                    pid = product.getProductId()
                    stock = self._simulation.getWarehouseStock(pid)
                    image = product.getImagePath()
                    with gr.Column(variant="panel", min_width=0, elem_classes=["product-card"]):
                        with gr.Row(elem_classes=["product-overview"]):
                            gr.Image(
                                value=image if os.path.exists(image) else None, alt_text=product.getName(),
                                show_label=False, interactive=False, height=144, min_width=0,
                            )
                            gr.HTML(
                                f'<div class="product-info"><b>{escape(pid)}</b>'
                                f'<strong>{escape(product.getName())}</strong>'
                                f'<span>{_formatWon(product.getPrice())}</span>'
                                f'<small>Warehouse stock · {stock:,}</small></div>',
                                apply_default_css=False,
                            )
                        with gr.Row(elem_classes=["allocation-controls"]):
                            allocation = gr.Number(label=f"{pid} Allocation", value=0, precision=0, min_width=85)
                            self._allocation_inputs.append(allocation)
                            for quantity in QUICK_ALLOCATION_VALUES:
                                if quantity <= stock:
                                    button = gr.Button(f"+{quantity}", scale=0, min_width=56)
                                    self._quick_buttons.append((button, allocation, quantity, stock))
            with gr.Row(elem_classes=["allocation-bar"]):
                self._allocation_summary = gr.HTML(
                    _allocationSummary(0, self._simulation.getCapacity()), apply_default_css=False,
                    scale=1, min_width=220,
                )
                self._allocation_home_button = gr.Button("Home", scale=0, min_width=100)
                self._start_button = gr.Button("Start", variant="primary", scale=0, min_width=160)
        self._allocation_screen = screen

    def showDailyScreen(self):
        """당일 조건, 재고 현황과 진열 순위, 기온별 옷차림 힌트, 영업일별 실적을 표시한다."""
        with gr.Column(visible=(self._current_screen == DAILY_SCREEN)) as screen:
            with gr.Row(equal_height=True, elem_classes=["screen-title"]):
                gr.Markdown("## Daily Operation")
                self._daily_home_button = gr.Button("Home", scale=0, min_width=100)
            self._day_info = gr.HTML(apply_default_css=False)
            with gr.Row(elem_classes=["daily-layout"]):
                self._stock_list = gr.HTML(apply_default_css=False)
                with gr.Column(variant="panel", min_width=0, elem_classes=["history-detail-panel"]):
                    with gr.Row(equal_height=True, elem_classes=["hint-row"]):
                        gr.Markdown("### Display Order")
                        self._hint_button = gr.Button(
                            "Hint", size="sm", scale=0, min_width=80, elem_classes=["hint-button"]
                        )
                    gr.Markdown("Choose a different product for each available rank. Rank 1 gets the most exposure.")
                    self._rank_dropdowns = [
                        gr.Dropdown(choices=[], value=None, label=f"Rank {rank} Product", min_width=0)
                        for rank in (1, 2, 3)
                    ]
                    self._next_day_button = gr.Button("Run Day", variant="primary")
            with gr.Column(visible=False, elem_classes=["hint-popup"]) as popup:
                with gr.Column(elem_classes=["hint-popup-box"]):
                    gr.Markdown("### Dress by Temperature")
                    gr.Image(value=TEMPERATURE_GUIDE_IMAGE, show_label=False, interactive=False, buttons=[])
                    self._hint_close_button = gr.Button("Close")
            self._hint_popup = popup
            self._daily_viewer = self.showDayViewer()
        self._daily_screen = screen

    def showResultScreen(self):
        """최종 성과와 다음 도전 제안, 상품별·영업일별 결과를 표시한다."""
        with gr.Column(visible=(self._current_screen == RESULT_SCREEN)) as screen:
            with gr.Row(equal_height=True, elem_classes=["screen-title"]):
                gr.Markdown("## Final Results")
                self._result_home_button = gr.Button("Home", variant="primary", scale=0, min_width=100)
            self._final_result_text = gr.HTML(apply_default_css=False)
            self._final_result_table = gr.Dataframe(
                headers=FINAL_HEADERS, label="Results by Product", interactive=False, pinned_columns=1
            )
            self._final_viewer = self.showDayViewer()
        self._result_screen = screen

    def showDayViewer(self):
        """시간대별 실적과 영업일별 결과를 표시한다. 영업 시작 전에는 숨긴다."""
        with gr.Column(variant="panel", elem_classes=["history-detail-panel", "day-viewer"]):
            text = gr.HTML(apply_default_css=False)
            table = gr.Dataframe(
                headers=DAY_RESULT_HEADERS, label="Daily Results", interactive=False, pinned_columns=1
            )
            with gr.Row(elem_classes=["day-nav-row"]):
                previous_button = gr.Button("◀ Previous Day", interactive=False, scale=0, min_width=130)
                next_button = gr.Button("Next Day ▶", interactive=False, scale=0, min_width=130)
        return text, table, previous_button, next_button

    def handleAllocationChange(self, simulation, *allocation_values):
        """배분 수량 입력 변경 이벤트 처리

        - 음수 입력란은 0으로 변경, gr.Warning 안내
        - 빈 입력란은 0개로 계산
        - 반환 순서: 배분 수량 6개 (음수만 0, 나머지는 갱신 생략), 배분 합계·남은 수량 문구
        """
        product_ids = [product.getProductId() for product in simulation.getProducts()]
        input_updates = []
        warnings = []
        total = 0
        for product_id, value in zip(product_ids, allocation_values):
            if value is not None and value < 0:
                gr.Warning(f"{product_id}: Allocation must be 0 or more (reset to 0)")
                input_updates.append(0)
            else:
                input_updates.append(gr.skip())
                total += value or 0
                stock = simulation.getWarehouseStock(product_id)
                if (value or 0) > stock:
                    warnings.append(f"{product_id} exceeds warehouse stock by {value - stock:,}")
        return (*input_updates, _allocationSummary(total, simulation.getCapacity(), warnings))

    def handleStart(self, simulation, *allocation_values):
        """시작 버튼 클릭 이벤트 처리

        - 배분 수량을 {상품 ID: 수량}으로 묶어 start(allocation) 호출
        - 성공: 갱신된 객체, 일별 운영 화면 번호, 화면 표시 여부, 1일차 정보·재고 목록, 빈 Day별 결과,
          진열 선택란 갱신값 (재고 있는 상품만 선택지, 필요 없는 순위 비활성화),
          진행 중인 도전의 화면 번호 (일별 운영) 반환
        - 입력 오류: gr.Warning 안내 후 기존 상태 유지 (화면 값 갱신 생략)
        - 반환 순서: simulation, 화면 번호, 보고 있는 영업일, 화면 4개, 당일 정보, 재고 목록,
          Day별 결과 보기 4개 (요약, 표, 이전 버튼, 다음 버튼), 진열 선택 3개, 진행 중인 도전
        """
        product_ids = [product.getProductId() for product in simulation.getProducts()]
        allocation = {pid: 0 if value is None else value for pid, value in zip(product_ids, allocation_values)}
        try:
            simulation.start(allocation)
        except ValueError as error:
            gr.Warning(str(error))
            return (simulation, ALLOCATION_SCREEN, gr.skip(), *_screenUpdates(ALLOCATION_SCREEN),
                    *([gr.skip()] * 10))

        return (
            simulation,
            DAILY_SCREEN,
            0,
            *_screenUpdates(DAILY_SCREEN),
            _dayInfo(simulation, self._temperature_band_labels),
            _stockList(simulation),
            *_dayViewUpdates(simulation, 0, self._temperature_band_labels),
            *_rankDropdownUpdates(simulation),
            DAILY_SCREEN,
        )

    def handleNextDay(self, simulation, history, rank1, rank2, rank3):
        """하루 진행 버튼 클릭 이벤트 처리

        - 1·2·3순위 상품 ID로 simulateDay(order) 호출
        - 판매 연출: 일별 운영 화면의 Day별 결과에 시간대별 판매 상황을 ANIMATION_STEP_SECONDS 간격으로 yield
          (연출 중 하루 진행·이전·다음·홈·힌트 버튼 잠금, 연출 후 해제, 표 행 순서는 그날 최종 수요 순으로 고정)
        - Day별 결과 보기는 방금 진행한 영업일로 이동
        - 운영 중: 일별 운영 화면 유지, 다음 일차 정보·재고 목록·일별 운영 화면의 Day별 결과 갱신
        - 1·2·3순위 상품 선택란: 다음 일차로 넘어갈 때 선택 해제, 재고 있는 상품만 선택지로 갱신,
          필요 없는 순위 비활성화 (연출 중·잘못된 진열 선택·운영 종료 시 유지)
        - 운영 종료: 최종 결과 화면 표시, 총매출·상품별 최종 결과 표·최종 결과 화면의 Day별 결과 갱신,
          도전 기록에 최종 결과와 일별 결과 추가, 진행 중인 도전 없음으로 변경 (운영 종료 시에만 갱신)
        - 잘못된 진열 선택: gr.Warning 안내 후 일차 유지 (화면 값 갱신 생략)
        - 반환 순서: simulation, 화면 번호, 보고 있는 영업일, 화면 4개, 당일 정보, 재고 목록,
          일별 운영 화면의 Day별 결과 보기 4개, 총매출, 최종 결과 표, 최종 결과 화면의 Day별 결과 보기 4개,
          하루 진행 버튼, 진열 선택 3개, 도전 기록, 일별 운영 화면의 홈 버튼, 힌트 버튼, 진행 중인 도전
        """
        try:
            result = simulation.simulateDay([rank1, rank2, rank3])
        except ValueError as error:
            gr.Warning(str(error))
            yield (simulation, DAILY_SCREEN, gr.skip(), *_screenUpdates(DAILY_SCREEN),
                   *([gr.skip()] * 20))
            return

        view_day = result["day"]
        results = simulation.getDailyResults()
        for step in _hourlySteps(simulation, result):
            yield (
                simulation,
                DAILY_SCREEN,
                view_day,
                *_screenUpdates(DAILY_SCREEN),
                gr.skip(),
                gr.skip(),
                _salesSummary(results, step, self._temperature_band_labels),
                _dayResultRows(simulation, step, result["demand"]),
                gr.Button(interactive=False),
                gr.Button(interactive=False),
                *([gr.skip()] * 6),
                gr.Button(interactive=False),
                *([gr.skip()] * 4),
                gr.Button(interactive=False),
                gr.Button(interactive=False),
                gr.skip(),
            )
            time.sleep(ANIMATION_STEP_SECONDS)

        if simulation.isFinished():
            final_results = simulation.getFinalResults()
            record = {**final_results, "daily_results": results}
            yield (
                simulation,
                RESULT_SCREEN,
                view_day,
                *_screenUpdates(RESULT_SCREEN),
                *([gr.skip()] * 6),
                _finalReport(simulation, record, history),
                _finalResultRows(simulation, final_results),
                *_dayViewUpdates(simulation, view_day, self._temperature_band_labels),
                gr.Button(interactive=True),
                *([gr.skip()] * 3),
                [*history, record],
                gr.Button(interactive=True),
                gr.Button(interactive=True),
                None,
            )
            return

        yield (
            simulation,
            DAILY_SCREEN,
            view_day,
            *_screenUpdates(DAILY_SCREEN),
            _dayInfo(simulation, self._temperature_band_labels),
            _stockList(simulation),
            *_dayViewUpdates(simulation, view_day, self._temperature_band_labels),
            *([gr.skip()] * 6),
            gr.Button(interactive=True),
            *_rankDropdownUpdates(simulation),
            gr.skip(),
            gr.Button(interactive=True),
            gr.Button(interactive=True),
            gr.skip(),
        )

    def handlePreviousResult(self, simulation, view_day):
        """이전 날 버튼 클릭 이벤트 처리

        - Day별 결과 보기를 하루 앞 영업일로 이동 (Day 1에서는 유지)
        - 반환 순서: 보고 있는 영업일, Day별 결과 보기 4개 (요약, 표, 이전 버튼, 다음 버튼)
        """
        day = min(max(view_day - 1, 1), len(simulation.getDailyResults()))
        return (day, *_dayViewUpdates(simulation, day, self._temperature_band_labels))

    def handleNextResult(self, simulation, view_day):
        """다음 날 버튼 클릭 이벤트 처리

        - Day별 결과 보기를 하루 뒤 영업일로 이동 (마지막으로 진행한 날에서는 유지)
        - 반환 순서: 보고 있는 영업일, Day별 결과 보기 4개 (요약, 표, 이전 버튼, 다음 버튼)
        """
        day = min(view_day + 1, len(simulation.getDailyResults()))
        return (day, *_dayViewUpdates(simulation, day, self._temperature_band_labels))

    def handleHintOpen(self):
        """힌트 버튼 클릭 이벤트 처리

        - 기온별 옷차림 힌트 팝업 영역 표시
        """
        return gr.Column(visible=True)

    def handleHintClose(self):
        """힌트 팝업 닫기 버튼 클릭 이벤트 처리

        - 기온별 옷차림 힌트 팝업 영역 숨김
        """
        return gr.Column(visible=False)

    def handleHome(self, simulation, history, progress):
        """홈 버튼 클릭 이벤트 처리 (재고 배분·일별 운영·최종 결과 화면 공용)

        - 홈 화면 표시, 진행 중인 도전은 그대로 유지 (이어하기 버튼으로 복귀)
        - 가장 최근 도전의 7일 종합 결과로 초기화
        - 반환 순서: 화면 번호, 화면 4개, _homeUpdates의 홈 화면 값
        """
        return (HOME_SCREEN, *_screenUpdates(HOME_SCREEN),
                *_homeUpdates(simulation, history, progress, self._temperature_band_labels))

    def handleContinue(self, progress):
        """이어하기 버튼 클릭 이벤트 처리 (홈 화면)

        - 진행 중인 도전의 화면(재고 배분 또는 일별 운영) 표시
        - 입력값·재고 목록·진열 선택·Day별 결과는 숨김 중에도 유지되므로 화면 표시만 변경
        - 반환 순서: 화면 번호, 화면 4개
        """
        return (progress, *_screenUpdates(progress))

    def handleHistorySelect(self, simulation, history, number, day, compare):
        """홈 화면의 도전·기간·비교 선택에 따라 비교 선택란과 상세 결과 갱신"""
        records = _numberedHistory(history)
        return (
            _compareDropdown(records, number, compare),
            *_historyDetailUpdates(simulation, records, number, day, compare, self._temperature_band_labels),
        )

    def handleDeleteSelected(self, simulation, history, progress, number, confirmed):
        """비교 대상은 유지하고 Challenge Details에서 선택한 도전만 삭제"""
        records = _numberedHistory(history)
        if not confirmed or number not in records:
            return gr.skip()
        remaining = [record for n, record in records.items() if n != number]
        return (remaining, *_homeUpdates(simulation, remaining, progress, self._temperature_band_labels))

    def handleDeleteAll(self, simulation, history, progress, confirmed):
        """완료 기록만 비우고 진행 중인 도전은 유지"""
        if not confirmed or not history:
            return gr.skip()
        return ([], *_homeUpdates(simulation, [], progress, self._temperature_band_labels))

    def handleNewChallenge(self, simulation, confirmed):
        """새 도전 버튼 클릭 이벤트 처리 (홈 화면)

        - confirmed: 확인창 결과 (진행 중인 도전이 없으면 확인창 없이 True)
        - 확인창 취소: 모든 화면 값 유지 (진행 중인 도전 유지)
        - restart() 호출 후 초기 재고 배분 화면 표시, 진행 중인 도전을 새 도전(재고 배분)으로 변경
        - 배분 수량 0, 배분 합계·남은 수량 초기화, 진열 선택 해제, 일별·최종 결과 표시 비움
        - Day별 결과 보기: 보고 있는 영업일 0, 결과 영역 숨김, 이전·다음 버튼 비활성
        - 반환 순서: simulation, 화면 번호, 보고 있는 영업일, 화면 4개, 배분 수량 6개, 배분 합계·남은 수량,
          진열 선택 3개, 당일 정보, 재고 목록, 일별 운영 화면의 Day별 결과 보기 4개,
          총매출, 최종 결과 표, 최종 결과 화면의 Day별 결과 보기 4개, 진행 중인 도전
        """
        product_count = len(simulation.getProducts())
        # 반환값은 영업일 0 기준 고정값이라 restart() 전에 만들어도 같음 (취소 시 개수만 사용)
        updates = (
            simulation,
            ALLOCATION_SCREEN,
            0,
            *_screenUpdates(ALLOCATION_SCREEN),
            *([0] * product_count),
            _allocationSummary(0, simulation.getCapacity()),
            None, None, None,
            "",
            "",
            *_dayViewUpdates(simulation, 0, self._temperature_band_labels),
            "",
            [],
            *_dayViewUpdates(simulation, 0, self._temperature_band_labels),
            ALLOCATION_SCREEN,
        )
        if not confirmed:
            return tuple(gr.skip() for _ in updates)
        simulation.restart()
        return updates

    def launch(self):
        """gr.Blocks 안에 4개 화면 구성, 버튼 이벤트 연결 후 Gradio 앱 실행

        - 현재 재고 목록의 사진 표시를 위해 images 폴더를 gr.set_static_paths로 허용
        - 화면 공통 CSS(APP_CSS)와 버건디 테마(APP_THEME) 적용
        """
        gr.set_static_paths(paths=["images"])
        with gr.Blocks(title="7-Day Pop-Up Store Sales Strategy Simulator") as demo:
            gr.Markdown("# 7-Day Pop-Up Store Sales Strategy Simulator")
            self._simulation_state = gr.State(self._simulation)
            self._screen_state = gr.State(self._current_screen)
            self._view_day_state = gr.State(0)  # 0: 진행한 영업일 없음
            # 서버를 재시작해도 같은 브라우저에서 기록을 읽도록 키를 고정한다.
            # 두 값 모두 브라우저로 전달되므로 민감한 정보는 저장하지 않는다.
            self._history_state = gr.BrowserState(
                default_value=[], storage_key="popup-inventory.history.v1", secret="popup-inventory-history-v1"
            )
            self._progress_state = gr.State(None)  # 진행 중인 도전 없음에서 시작
            self._confirm_checkbox = gr.Checkbox(value=False, visible=False)

            self.showHomeScreen()
            self.showAllocationScreen()
            self.showDailyScreen()
            self.showResultScreen()

            screens = [self._home_screen, self._allocation_screen, self._daily_screen, self._result_screen]
            states = [self._simulation_state, self._screen_state, self._view_day_state]
            daily_outputs = [self._day_info, self._stock_list, *self._daily_viewer]
            final_outputs = [self._final_result_text, self._final_result_table, *self._final_viewer]
            history_inputs = [self._simulation_state, self._history_state, self._history_dropdown,
                              self._history_period, self._history_compare]
            detail_outputs = [self._history_compare, self._history_result_text,
                              self._history_result_table, self._history_insights]
            home_outputs = [self._home_text, self._continue_button, self._new_challenge_button,
                            self._history_section, self._history_table, self._history_dropdown,
                            self._history_period, *detail_outputs]

            demo.load(
                self.handleHome,
                inputs=[self._simulation_state, self._history_state, self._progress_state],
                outputs=[self._screen_state, *screens, *home_outputs],
                show_progress="hidden",
            )
            for allocation_input in self._allocation_inputs:
                allocation_input.change(
                    self.handleAllocationChange,
                    inputs=[self._simulation_state, *self._allocation_inputs],
                    outputs=[*self._allocation_inputs, self._allocation_summary],
                    show_progress="hidden",
                )
            # 빠른 추가 버튼: 입력란 값에 버튼 수량 누적 (합계 문구는 입력란 change 이벤트로 갱신)
            for button, allocation_input, quantity, stock in self._quick_buttons:
                button.click(
                    lambda current, quantity=quantity, stock=stock: _addQuickAllocation(current, quantity, stock),
                    inputs=allocation_input,
                    outputs=allocation_input,
                    show_progress="hidden",
                )
            self._start_button.click(
                self.handleStart,
                inputs=[self._simulation_state, *self._allocation_inputs],
                outputs=[*states, *screens, *daily_outputs, *self._rank_dropdowns, self._progress_state],
            )
            self._next_day_button.click(
                self.handleNextDay,
                inputs=[self._simulation_state, self._history_state, *self._rank_dropdowns],
                outputs=[*states, *screens, *daily_outputs, *final_outputs, self._next_day_button,
                         *self._rank_dropdowns, self._history_state, self._daily_home_button,
                         self._hint_button, self._progress_state],
                show_progress="hidden",  # 연출 중 로딩 표시가 표를 가리지 않도록 숨김
            )
            self._hint_button.click(self.handleHintOpen, outputs=self._hint_popup, show_progress="hidden")
            self._hint_close_button.click(self.handleHintClose, outputs=self._hint_popup, show_progress="hidden")
            for viewer in (self._daily_viewer, self._final_viewer):
                previous_button, next_button = viewer[2], viewer[3]
                previous_button.click(
                    self.handlePreviousResult,
                    inputs=[self._simulation_state, self._view_day_state],
                    outputs=[self._view_day_state, *viewer],
                    show_progress="hidden",
                )
                next_button.click(
                    self.handleNextResult,
                    inputs=[self._simulation_state, self._view_day_state],
                    outputs=[self._view_day_state, *viewer],
                    show_progress="hidden",
                )
            for home_button in (self._allocation_home_button, self._daily_home_button, self._result_home_button):
                home_button.click(
                    self.handleHome,
                    inputs=[self._simulation_state, self._history_state, self._progress_state],
                    outputs=[self._screen_state, *screens, *home_outputs],
                )
            self._continue_button.click(
                self.handleContinue,
                inputs=[self._progress_state],
                outputs=[self._screen_state, *screens],
            )
            # 사용자가 직접 고를 때만 처리 (홈 버튼이 선택값을 바꿀 때는 handleHome이 상세까지 갱신)
            gr.on(
                triggers=[self._history_dropdown.input, self._history_period.input, self._history_compare.input],
                fn=self.handleHistorySelect,
                inputs=history_inputs,
                trigger_mode="always_last",
                outputs=detail_outputs,
                show_progress="hidden",
            )
            delete_inputs = [self._simulation_state, self._history_state, self._progress_state]
            self._delete_selected.click(
                self.handleDeleteSelected,
                inputs=[*delete_inputs, self._history_dropdown, self._confirm_checkbox],
                outputs=[self._history_state, *home_outputs],
                js=DELETE_SELECTED_JS,
                show_progress="hidden",
            )
            self._delete_all.click(
                self.handleDeleteAll,
                inputs=[*delete_inputs, self._confirm_checkbox],
                outputs=[self._history_state, *home_outputs],
                js=DELETE_ALL_JS,
                show_progress="hidden",
            )
            self._new_challenge_button.click(
                self.handleNewChallenge,
                inputs=[self._simulation_state, self._confirm_checkbox],
                outputs=[*states, *screens, *self._allocation_inputs, self._allocation_summary,
                         *self._rank_dropdowns,
                         *daily_outputs, *final_outputs, self._progress_state],
                js=NEW_CHALLENGE_CONFIRM_JS,  # 진행 중인 도전이 있으면 확인창 표시
            )

        demo.launch(css=APP_CSS, theme=APP_THEME)
