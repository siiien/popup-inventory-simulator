"""시뮬레이션 계산 및 재고 검증. 프로젝트 폴더에서 python -m unittest -v 로 실행."""

import csv
import io
import unittest
from decimal import Decimal

from app.inventory import Inventory
from main import createSimulation
from app.product import Product
from app.reporting import challengeCsv, hourlySteps, suggestAllocation
from app.simulation import Simulation


ALLOCATION = {"P01": 200, "P02": 100, "P03": 200, "P04": 100, "P05": 100, "P06": 300}
ORDER = ["P01", "P02", "P03"]
EMPTY_ORDER = [None, None, None]


def playWeek(simulation):
    """재고가 남은 상품 중 ID가 앞선 세 개를 매일 순서대로 진열한다."""
    simulation.start(ALLOCATION)
    for _ in range(7):
        order = simulation.getInStockProductIds()[:3]
        simulation.simulateDay(order + [None] * (3 - len(order)))
    return simulation.getDailyResults()


class SimulationTests(unittest.TestCase):
    def setUp(self):
        self.sim = createSimulation()

    def test_invalid_allocation_leaves_stock_unchanged(self):
        initial = {pid: self.sim.getWarehouseStock(pid) for pid in ALLOCATION}
        invalid = [
            {"P01": 1}, dict(ALLOCATION, unknown=0),
            dict(ALLOCATION, P01=-1), dict(ALLOCATION, P01=1.5),
            dict(ALLOCATION, P01=True), dict(ALLOCATION, P01=None),
            dict(ALLOCATION, P01=301, P06=0),  # 수용량 이내지만 상품 재고 초과
            dict(ALLOCATION, P01=201),          # 상품별 재고 이내지만 총 1,001개
        ]
        for allocation in invalid:
            with self.subTest(allocation=allocation):
                with self.assertRaises(ValueError):
                    self.sim.start(allocation)
                self.assertEqual(self.sim.getInStockProductIds(), [])
                self.assertEqual({pid: self.sim.getWarehouseStock(pid) for pid in initial}, initial)

    def test_full_capacity_before_first_sale(self):
        self.sim.start(ALLOCATION)
        self.assertEqual(self.sim.getFinalResults()["remaining"], ALLOCATION)
        self.assertEqual(self.sim.getFinalResults()["total_revenue"], 0)
        self.assertEqual(self.sim.getWarehouseStock("P01"), 100)
        self.assertEqual(self.sim.getWarehouseStock("P05"), 0)

    def test_invalid_display_does_not_advance_day(self):
        self.sim.start(dict(ALLOCATION, P06=0))
        for order in (None, ORDER[:2], ORDER + [None], ["P01", None, "P03"],
                      ["P01", "P01", "P02"], ["P01", "P02", "P99"], ["P01", "P02", "P06"]):
            with self.subTest(order=order):
                with self.assertRaises(ValueError):
                    self.sim.simulateDay(order)
                self.assertEqual(self.sim.getDayInfo()["day"], 1)
                self.assertEqual(self.sim.getDailyResults(), [])
                self.assertEqual(self.sim.getStock("P01"), 200)

    def test_only_in_stock_ranks_are_required(self):
        for count in range(3):
            with self.subTest(count=count):
                self.sim.restart()
                self.sim.start({pid: int(pid in ORDER[:count]) for pid in ALLOCATION})
                valid = ORDER[:count] + [None] * (3 - count)
                with self.assertRaises(ValueError):
                    self.sim.generateDemand(ORDER)
                if count:
                    with self.assertRaises(ValueError):
                        self.sim.generateDemand(EMPTY_ORDER)
                result = self.sim.simulateDay(valid)
                self.assertEqual(sum(result["sold"].values()), count)
                self.assertEqual(self.sim.getInStockProductIds(), [])

    def test_demand_applies_all_weights_without_selling(self):
        self.sim.start(ALLOCATION)
        # 금요일 흐림, 16°C. P01 1순위는 98 × 0.83 × 1 × 0.67 × 1 = 54.4978
        self.assertEqual(self.sim.generateDemand(ORDER),
                         {"P01": 54, "P02": 19, "P03": 27, "P04": 14, "P05": 3, "P06": 23})
        self.assertEqual(self.sim.generateDemand(["P06", "P02", "P03"])["P01"], 22)
        self.assertEqual(self.sim.getStock("P01"), 200)
        self.assertEqual(self.sim.getDailyResults(), [])

    def test_round_half_up_only_after_all_factors(self):
        # 5 × 0.50 = 2.5 → 3. 같은 값에 0.80을 더 곱하면 2.0 → 2.
        # 5 × 0.50 × 0.90 = 2.25 → 2 (중간에 반올림하면 3이 됨).
        products = [
            Product(pid, pid, "Free", 100, 5, {"Cloudy": Decimal("0.50")},
                    {"Cool": Decimal("1")}, "") for pid in ("A", "B", "C")
        ]
        sim = Simulation(products, Inventory({"A": 5, "B": 5, "C": 5}), ["Cloudy"],
                         [(16, "Cool")], ["Fri"], {"Fri": Decimal("1")},
                         [Decimal(value) for value in ("1", "0.90", "0.80", "0.40")])
        sim.start({"A": 5, "B": 5, "C": 5})
        self.assertEqual(sim.generateDemand(["A", "B", "C"]), {"A": 3, "B": 2, "C": 2})

    def test_stockout_and_lost_sales(self):
        self.sim.start(ALLOCATION)
        first = self.sim.simulateDay(ORDER)
        second = self.sim.simulateDay(ORDER)
        self.assertEqual(first["remaining"]["P02"], 81)
        self.assertEqual(second["demand"]["P02"], 112)
        self.assertEqual(second["sold"]["P02"], 81)
        self.assertEqual(second["lost"]["P02"], 31)
        self.assertEqual(second["revenue"]["P02"], 81 * 42_000)
        self.assertNotIn("P02", self.sim.getInStockProductIds())
        with self.assertRaises(ValueError):
            self.sim.simulateDay(ORDER)
        self.assertEqual(self.sim.getDayInfo()["day"], 3)

    def test_zero_stock_still_records_demand(self):
        self.sim.start(dict.fromkeys(ALLOCATION, 0))
        for _ in range(7):
            result = self.sim.simulateDay(EMPTY_ORDER)
            self.assertEqual(result["lost"], result["demand"])
            self.assertGreater(sum(result["lost"].values()), 0)
        self.assertEqual(self.sim.getFinalResults()["total_revenue"], 0)

    def test_weekly_totals_and_warehouse_return(self):
        initial = {pid: self.sim.getWarehouseStock(pid) for pid in ALLOCATION}
        days = playWeek(self.sim)
        self.assertEqual([r["day"] for r in days], list(range(1, 8)))
        self.assertEqual([r["total_revenue"] for r in days],
                         [11_162_000, 14_900_000, 14_686_000, 10_530_000, 9_850_000, 8_812_000, 2_708_000])
        final = self.sim.getFinalResults()
        self.assertEqual(final, {
            "total_revenue": 72_648_000,
            "sold": {"P01": 200, "P02": 100, "P03": 200, "P04": 100, "P05": 26, "P06": 230},
            "lost": {"P01": 65, "P02": 80, "P03": 74, "P04": 16, "P05": 0, "P06": 0},
            "remaining": {"P01": 0, "P02": 0, "P03": 0, "P04": 0, "P05": 74, "P06": 70},
        })
        self.assertEqual(final["remaining"], days[-1]["remaining"])
        for pid, quantity in initial.items():
            self.assertEqual(self.sim.getStock(pid), 0)
            self.assertEqual(self.sim.getWarehouseStock(pid) + final["sold"][pid], quantity)
        self.assertTrue(self.sim.isFinished())
        with self.assertRaises(ValueError):
            self.sim.simulateDay(EMPTY_ORDER)
        self.assertEqual(self.sim.getFinalResults(), final)

    def test_restart_reproduces_same_week(self):
        days = playWeek(self.sim)
        self.sim.restart()
        self.assertEqual(self.sim.getDayInfo()["day"], 1)
        self.assertEqual(self.sim.getDailyResults(), [])
        self.assertEqual(self.sim.getInStockProductIds(), [])
        self.assertEqual(playWeek(self.sim), days)


class ReportingTests(unittest.TestCase):
    def setUp(self):
        self.sim = createSimulation()
        days = playWeek(self.sim)
        self.record = {**self.sim.getFinalResults(), "daily_results": days}

    def test_hourly_sales_reach_daily_results(self):
        for day in self.record["daily_results"]:
            with self.subTest(day=day["day"]):
                steps = hourlySteps(self.sim.getProducts(), day)
                self.assertEqual([s["hour"] for s in steps], list(range(11, 20)))
                revenues = [s["total_revenue"] for s in steps]
                self.assertEqual(revenues, sorted(revenues))
                for field in ("demand", "sold", "lost", "remaining", "revenue", "total_revenue"):
                    self.assertEqual(steps[-1][field], day[field])
                sold_out = [pid for hour, pid in steps[-1]["sold_out"]]
                expected = [pid for pid in ALLOCATION if day["sold"][pid] and not day["remaining"][pid]]
                self.assertCountEqual(sold_out, expected)

    def test_allocation_suggestion_fits_next_week(self):
        change = suggestAllocation(self.sim, self.record)
        self.assertEqual((change.target, change.increase), ("P03", 74))
        self.assertEqual((change.donor, change.decrease), ("P05", 74))
        revised = ALLOCATION.copy()
        revised[change.target] += change.increase
        revised[change.donor] -= change.decrease
        self.sim.restart()
        self.sim.start(revised)
        self.assertEqual(self.sim.getStock("P03"), 274)
        self.assertEqual(self.sim.getStock("P05"), 26)

    def test_csv_matches_week_and_daily_stock(self):
        content = challengeCsv(self.sim.getProducts(), self.record, 2)
        rows = list(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))
        self.assertEqual(len(rows), 42)
        self.assertEqual(sum(int(row["Revenue (KRW)"]) for row in rows), self.record["total_revenue"])
        self.assertEqual(sum(int(row["Est. Lost Revenue (KRW)"]) for row in rows), 15_590_000)
        for row in rows:
            pid = row["Product ID"]
            day = int(row["Day"])
            previous = self.record["daily_results"][day - 2] if day > 1 else None
            opening = previous["remaining"][pid] if previous else ALLOCATION[pid]
            self.assertEqual(int(row["Opening Stock"]), opening)
            self.assertEqual(int(row["Initial Stock"]), ALLOCATION[pid])
            self.assertEqual(int(row["Sold"]) + int(row["Remaining"]), opening)
            self.assertEqual(row["Challenge"], "2")

    def test_csv_treats_formula_like_text_as_literal(self):
        self.record["daily_results"][0]["weekday"] = "=1+2"
        content = challengeCsv(self.sim.getProducts(), self.record, 1)
        first = next(csv.DictReader(io.StringIO(content.decode("utf-8-sig"))))
        self.assertEqual(first["Weekday"], "'=1+2")


if __name__ == "__main__":
    unittest.main()
