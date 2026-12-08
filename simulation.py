"""Simulation 클래스

- 날씨, 기온, 요일과 진열 순위를 반영한 수요 계산과 7일간의 판매 진행 담당
- 사용자가 매일 선택한 상위 3개 상품의 진열 순위에 따라 수요 계산
- 재고를 반영한 실제 판매량과 매출을 기록해 최종 총매출 집계
- GUI에 상품 객체 목록, 당일 정보, 재고와 수용량을 전달하는 조회 메서드 제공
"""

from decimal import Decimal, ROUND_HALF_UP

# 채워야 할 진열 순위 수별 선택 안내 문구
REQUIRED_RANK_MESSAGES = {
    3: "Select products for ranks 1, 2, and 3",
    2: "Select products for ranks 1 and 2",
    1: "Select a product for rank 1",
}


class Simulation:
    def __init__(self, products, inventory, weather_schedule, temperature_schedule,
                 weekday_schedule, weekday_factors, display_factors):
        self._products = products                  # 상품 6개의 Product 객체 리스트
        self._inventory = inventory                # Inventory 객체
        self._weather_schedule = weather_schedule  # 7일간 미리 정한 날씨 목록
        self._temperature_schedule = temperature_schedule  # 7일간 낮 최고기온(°C)과 기온 구간 목록
        self._weekday_schedule = weekday_schedule  # 금요일부터 목요일까지의 요일 목록
        self._weekday_factors = weekday_factors    # 요일 수요 가중치
        self._display_factors = display_factors    # [1순위, 2순위, 3순위, 나머지 상품] 진열 순위 가중치
        self._current_day = 0                      # 0~6: 진행 일차, 7: 운영 종료
        self._daily_results = []                   # 일별 결과 기록

    def start(self, allocation):
        """초기 재고 배분 검증 후 창고에서 팝업스토어로 재고 이동, 운영 시작

        - 검증은 Inventory.allocateStock 내부의 validateAllocation에서 수행
        - 잘못된 배분: ValueError 발생
        """
        self._inventory.allocateStock(allocation)

    def validateDisplayOrder(self, order):
        """진열 순위 검증

        - 채워야 할 순위 수: min(3, 재고 있는 상품 수)
        - 앞 순위부터 그 수만큼 상품을 선택했는지, 나머지 순위는 비어 있는지 (빈 순위: None)
        - 중복된 상품이 없는지
        - 등록되지 않은 상품이 없는지
        - 품절 상품이 없는지
        - 재고 있는 상품이 없으면 3개 순위 모두 빈 상태로 통과
        - 통과 시 True 반환, 실패 시 ValueError 발생
        """
        in_stock_ids = self.getInStockProductIds()
        required = min(3, len(in_stock_ids))

        if order is None or len(order) != 3:
            raise ValueError(REQUIRED_RANK_MESSAGES[3])
        if any(product_id is None for product_id in order[:required]):
            raise ValueError(REQUIRED_RANK_MESSAGES[required])

        selected = [product_id for product_id in order if product_id is not None]
        if len(selected) > required:
            if required == 0:
                raise ValueError("Leave all ranks empty (no products in stock)")
            unit = "product" if required == 1 else "products"
            raise ValueError(f"Leave ranks after rank {required} empty (only {required} {unit} in stock)")
        if len(set(selected)) != len(selected):
            raise ValueError(f"Duplicate products in display ranks ({', '.join(selected)})")

        product_ids = [product.getProductId() for product in self._products]
        for product_id in selected:
            if product_id not in product_ids:
                raise ValueError(f"Unregistered product ID ({product_id})")

        sold_out = [product_id for product_id in selected if product_id not in in_stock_ids]
        if sold_out:
            raise ValueError(f"Sold-out products cannot be displayed ({', '.join(sold_out)})")

        return True

    def generateDemand(self, order):
        """당일 상품별 수요 반환

        - 기본 일일 수요량 × 날씨 가중치 × 기온 가중치 × 요일 가중치 × 진열 순위 가중치
        - 가중치는 Decimal 값으로 곱셈 후 ROUND_HALF_UP으로 한 번만 정수 반올림 (예: 2.5 → 3)
        - 계산 전 validateDisplayOrder로 진열 순위 재검증
        - 반환값: {상품 ID: 수요}
        """
        self.validateDisplayOrder(order)
        day_info = self.getDayInfo()
        weekday_factor = self._weekday_factors[day_info["weekday"]]

        demand = {}
        for product in self._products:
            product_id = product.getProductId()
            if product_id in order:
                display_factor = self._display_factors[order.index(product_id)]
            else:
                display_factor = self._display_factors[-1]

            value = (
                Decimal(product.getBaseDemand())
                * product.getWeatherFactor(day_info["weather"])
                * product.getTemperatureFactor(day_info["temperature_band"])
                * weekday_factor
                * display_factor
            )
            demand[product_id] = int(value.quantize(Decimal("1"), rounding=ROUND_HALF_UP))

        return demand

    def simulateDay(self, order):
        """하루 영업 진행

        - 진열 순위 검증 후 당일 수요와 실제 판매량 계산, 재고 차감
        - 매출, 품절로 놓친 판매량과 잔여 재고 기록 후 다음 일차로 이동
        - 마지막 날: 기록 후 잔여 재고를 창고로 반환
        - 운영 종료 후 호출: ValueError 발생
        - 반환값: 당일 결과 dict (_daily_results에 저장하는 기록과 동일)
        """
        if self.isFinished():
            raise ValueError("The 7-day operation has already ended")

        self.validateDisplayOrder(order)
        day_info = self.getDayInfo()
        demand = self.generateDemand(order)

        sold = {}
        lost = {}
        revenue = {}
        remaining = {}
        for product in self._products:
            product_id = product.getProductId()
            sold[product_id] = self._inventory.sell(product_id, demand[product_id])
            lost[product_id] = demand[product_id] - sold[product_id]
            revenue[product_id] = sold[product_id] * product.getPrice()
            remaining[product_id] = self._inventory.getStock(product_id)

        result = {
            **day_info,
            "order": list(order),
            "demand": demand,
            "sold": sold,
            "lost": lost,
            "revenue": revenue,
            "remaining": remaining,
            "total_revenue": sum(revenue.values()),
        }
        self._daily_results.append(result)
        self._current_day += 1

        if self.isFinished():
            self._inventory.returnStock()

        return result

    def isFinished(self):
        """7일간의 운영 종료 여부 반환"""
        return self._current_day >= len(self._weekday_schedule)

    def getFinalResults(self):
        """7일간의 운영 결과 집계

        - total_revenue: 총매출
        - sold: 상품별 누적 판매량
        - lost: 상품별 품절로 놓친 판매량
        - remaining: 상품별 창고 반환 전 잔여 재고 (마지막 영업일 종료 시점)
        """
        product_ids = [product.getProductId() for product in self._products]
        sold = {product_id: 0 for product_id in product_ids}
        lost = {product_id: 0 for product_id in product_ids}
        for result in self._daily_results:
            for product_id in product_ids:
                sold[product_id] += result["sold"][product_id]
                lost[product_id] += result["lost"][product_id]

        if self._daily_results:
            remaining = dict(self._daily_results[-1]["remaining"])
        else:
            remaining = {product_id: self._inventory.getStock(product_id) for product_id in product_ids}

        return {
            "total_revenue": sum(result["total_revenue"] for result in self._daily_results),
            "sold": sold,
            "lost": lost,
            "remaining": remaining,
        }

    def restart(self):
        """재고, 진행 일차와 일별 결과 초기화

        - 날씨, 기온, 요일과 기본 수요 조건 유지
        - 이후 선택하는 진열 순위에 따라 수요 재계산
        """
        self._inventory.reset()
        self._current_day = 0
        self._daily_results = []

    def getProducts(self):
        """Product 객체 리스트 반환"""
        return list(self._products)

    def getDailyResults(self):
        """진행한 영업일의 일별 결과 dict 리스트 반환

        - Day 1부터 순서대로 저장 (dict 구성은 simulateDay 반환값과 동일)
        - 진행한 영업일이 없으면 빈 리스트
        """
        return list(self._daily_results)

    def getDayInfo(self):
        """현재 일차 정보 반환

        - day(1~7), weekday, weather, temperature(°C), temperature_band
        - 운영 종료 후 호출: ValueError 발생
        """
        if self.isFinished():
            raise ValueError("The 7-day operation has already ended")

        temperature, temperature_band = self._temperature_schedule[self._current_day]
        return {
            "day": self._current_day + 1,
            "weekday": self._weekday_schedule[self._current_day],
            "weather": self._weather_schedule[self._current_day],
            "temperature": temperature,
            "temperature_band": temperature_band,
        }

    def getStock(self, product_id):
        """해당 상품의 팝업스토어 재고량 반환"""
        return self._inventory.getStock(product_id)

    def getInStockProductIds(self):
        """팝업스토어 재고가 1개 이상인 상품 ID 목록 반환 (상품 등록 순서)"""
        return [
            product.getProductId()
            for product in self._products
            if self._inventory.getStock(product.getProductId()) > 0
        ]

    def getWarehouseStock(self, product_id):
        """해당 상품의 창고 재고량 반환"""
        return self._inventory.getWarehouseStock(product_id)

    def getCapacity(self):
        """팝업스토어 총 수용량 반환"""
        return self._inventory.getCapacity()
