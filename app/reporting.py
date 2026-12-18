"""영업 기록을 시간대별 실적, 다음 배분 제안과 CSV로 변환한다. 재고는 변경하지 않는다."""

import csv
import io
from dataclasses import dataclass


# 11시부터 19시까지 시간대별 수요 비율(%). 점심과 저녁에 수요가 집중된다.
HOURLY_DEMAND_RATIOS = (6, 14, 14, 8, 8, 10, 14, 16, 10)


def openingStock(result, pid):
    """재입고가 없어 일별·주간 모두 판매량과 잔여 수량의 합이 시작 재고다."""
    return result["sold"][pid] + result["remaining"][pid]


def displayRank(result, pid):
    """진열하지 않은 상품은 순위가 없다."""
    order = result["order"]
    return order.index(pid) + 1 if pid in order else None


def hourlySteps(products, result):
    """하루 결과를 시간대별 누적 값으로 나눈 연출 단계 목록 반환

    - 각 단계: result와 같은 구성의 dict + hour(시간대 시작 시각), sold_out(그때까지 품절된 (시각, 상품 ID) 목록)
    - 누적 수요: 하루 수요 × 누적 비율 (소수점 버림, 마지막 단계는 하루 수요와 같음)
    - 누적 판매량: min(누적 수요, 그날 시작 재고), 놓친 판매량: 누적 수요 − 누적 판매량
    - 마지막 단계의 수요·판매량·매출·잔여 재고는 result와 동일
    """
    prices = {product.getProductId(): product.getPrice() for product in products}
    start_stock = {pid: openingStock(result, pid) for pid in prices}
    steps = []
    sold_out = []
    cumulative_ratio = 0
    previous_remaining = start_stock
    for hour, ratio in enumerate(HOURLY_DEMAND_RATIOS, start=11):
        cumulative_ratio += ratio
        demand = {pid: result["demand"][pid] * cumulative_ratio // 100
                  for pid in prices}
        sold = {pid: min(demand[pid], start_stock[pid]) for pid in prices}
        remaining = {pid: start_stock[pid] - sold[pid] for pid in prices}
        for pid in prices:
            if previous_remaining[pid] > 0 and remaining[pid] == 0:
                sold_out.append((hour, pid))
        revenue = {pid: sold[pid] * prices[pid] for pid in prices}
        steps.append({
            **result,
            "hour": hour,
            "demand": demand,
            "sold": sold,
            "lost": {pid: demand[pid] - sold[pid] for pid in prices},
            "revenue": revenue,
            "remaining": remaining,
            "total_revenue": sum(revenue.values()),
            "sold_out": list(sold_out),
        })
        previous_remaining = remaining
    return steps


@dataclass(frozen=True)
class AllocationChange:
    """다음 도전에서 늘릴 상품과 수량, 추가 공간 확보에 필요한 감축 수량."""

    target: str
    increase: int
    donor: str
    decrease: int


def suggestAllocation(simulation, record):
    """7일 영업 종료 직후, 같은 수요에서 회복 가능한 매출이 가장 큰 단일 변경을 찾는다."""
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
        return None
    _, quantity, target = max(candidates)
    return AllocationChange(target, quantity, donor, max(0, quantity - unused))


def challengeCsv(products, record, number):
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
            sold = result["sold"][pid]
            remaining = result["remaining"][pid]
            lost = result["lost"][pid]
            row = [
                number, day, result["weekday"], result["weather"], result["temperature"], pid,
                product.getName(), price, openingStock(record, pid),
                openingStock(result, pid), displayRank(result, pid),
                result["demand"][pid], sold, lost, result["revenue"][pid], lost * price, remaining,
            ]
            # 브라우저 저장소에서 읽은 문자열이 스프레드시트 수식으로 실행되지 않도록 처리
            writer.writerow(
                "'" + v if isinstance(v, str) and v.lstrip().startswith(("=", "+", "-", "@")) else v
                for v in row
            )
    return buffer.getvalue().encode("utf-8-sig")
