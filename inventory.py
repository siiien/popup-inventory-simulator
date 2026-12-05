"""Inventory 클래스.

상품 ID를 기준으로 온라인 창고와 팝업스토어의 재고를 관리한다.
초기 재고 배분, 판매에 따른 재고 차감, 행사 종료 후 잔여 재고 반환을 담당한다.
"""


class Inventory:
    def __init__(self, initial_stock, capacity=1000):
        self.initial_stock = initial_stock  # 재시작에 사용하는 상품별 최초 창고 재고량
        self.warehouse_stock = None         # 배분 후 온라인 창고에 남아 있는 상품별 재고량
        self.popup_stock = None             # 현재 팝업스토어에 남아 있는 상품별 재고량
        self.capacity = capacity            # 팝업스토어 총 수용량 (기본값 1,000개)
        # TODO: warehouse_stock, popup_stock 초기값 설정

    def validateAllocation(self, allocation):
        """배분 수량을 검증한다.

        - 0 이상의 정수인지
        - 상품 ID가 유효한지
        - 상품별 창고 재고를 초과하지 않는지
        - 총 수용량을 초과하지 않는지
        """
        # TODO: 구현
        pass

    def allocateStock(self, allocation):
        """검증된 상품별 수량을 창고 재고에서 차감하고 팝업스토어 재고에 추가한다."""
        # TODO: 구현
        pass

    def getStock(self, product_id):
        """해당 상품의 현재 팝업스토어 재고량을 반환한다."""
        # TODO: 구현
        pass

    def sell(self, product_id, demand):
        """수요와 남은 재고 중 작은 값을 실제 판매량으로 반환하고, 그만큼 재고를 차감한다."""
        # TODO: 구현
        pass

    def returnStock(self):
        """운영 종료 후 팝업스토어의 잔여 재고를 창고로 반환하고 팝업스토어 재고를 0으로 바꾼다."""
        # TODO: 구현
        pass

    def reset(self):
        """창고 재고를 최초 상태로 되돌리고 팝업스토어 재고를 0으로 초기화한다."""
        # TODO: 구현
        pass
