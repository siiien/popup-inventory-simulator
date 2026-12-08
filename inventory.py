"""Inventory 클래스

- 상품 ID 기준 온라인 창고와 팝업스토어 재고 관리
- 초기 재고 배분, 판매에 따른 재고 차감, 행사 종료 후 잔여 재고 반환 담당
- GUI의 재고 조회는 Simulation을 통해 처리
"""


class Inventory:
    def __init__(self, initial_stock, capacity=1000):
        self._initial_stock = dict(initial_stock)  # 재시작에 사용하는 상품별 최초 창고 재고량
        self._warehouse_stock = {}                 # 배분 후 온라인 창고에 남아 있는 상품별 재고량
        self._popup_stock = {}                     # 현재 팝업스토어에 남아 있는 상품별 재고량
        self._capacity = capacity                  # 팝업스토어 총 수용량 (기본값 1,000개)
        self.reset()

    def validateAllocation(self, allocation):
        """상품별 배분 수량 검증

        - 등록된 상품 ID 6개가 모두 있는지
        - 수량이 0 이상의 정수인지
        - 상품별 창고 재고를 초과하지 않는지
        - 총 수용량을 초과하지 않는지
        - 통과 시 True 반환, 실패 시 ValueError 발생
        """
        for product_id in allocation:
            if product_id not in self._initial_stock:
                raise ValueError(f"Unregistered product ID ({product_id})")

        for product_id in self._initial_stock:
            if product_id not in allocation:
                raise ValueError(f"{product_id}: allocation quantity missing")

            quantity = allocation[product_id]
            if isinstance(quantity, bool) or not isinstance(quantity, int):
                raise ValueError(f"{product_id}: allocation quantity must be an integer ({quantity})")
            if quantity < 0:
                raise ValueError(f"{product_id}: allocation quantity must be 0 or more ({quantity})")
            if quantity > self._warehouse_stock[product_id]:
                raise ValueError(
                    f"{product_id}: exceeds warehouse stock "
                    f"(allocated {quantity} / warehouse {self._warehouse_stock[product_id]})"
                )

        total = sum(allocation.values())
        if total > self._capacity:
            raise ValueError(f"Exceeds pop-up store capacity (allocated total {total} / capacity {self._capacity})")

        return True

    def allocateStock(self, allocation):
        """검증된 상품별 수량을 창고 재고에서 차감하고 팝업스토어 재고에 추가

        - 처리 전 validateAllocation으로 재검증
        """
        self.validateAllocation(allocation)
        for product_id, quantity in allocation.items():
            self._warehouse_stock[product_id] -= quantity
            self._popup_stock[product_id] += quantity

    def getStock(self, product_id):
        """해당 상품의 현재 팝업스토어 재고량 반환

        등록되지 않은 상품 ID: ValueError 발생
        """
        if product_id not in self._popup_stock:
            raise ValueError(f"Unregistered product ID ({product_id})")
        return self._popup_stock[product_id]

    def getWarehouseStock(self, product_id):
        """해당 상품의 창고 재고량 반환

        등록되지 않은 상품 ID: ValueError 발생
        """
        if product_id not in self._warehouse_stock:
            raise ValueError(f"Unregistered product ID ({product_id})")
        return self._warehouse_stock[product_id]

    def getCapacity(self):
        """팝업스토어 총 수용량 반환"""
        return self._capacity

    def sell(self, product_id, demand):
        """수요와 남은 재고 중 작은 값을 실제 판매량으로 반환하고, 그 수량만큼 팝업스토어 재고 차감

        등록되지 않은 상품 ID: ValueError 발생
        """
        if product_id not in self._popup_stock:
            raise ValueError(f"Unregistered product ID ({product_id})")
        sold = min(demand, self._popup_stock[product_id])
        self._popup_stock[product_id] -= sold
        return sold

    def returnStock(self):
        """운영 종료 후 팝업스토어의 잔여 재고를 창고로 반환하고 팝업스토어 재고를 0으로 변경"""
        for product_id in self._popup_stock:
            self._warehouse_stock[product_id] += self._popup_stock[product_id]
            self._popup_stock[product_id] = 0

    def reset(self):
        """창고 재고를 최초 상태로 되돌리고 팝업스토어 재고를 0으로 초기화"""
        self._warehouse_stock = dict(self._initial_stock)
        self._popup_stock = {product_id: 0 for product_id in self._initial_stock}
