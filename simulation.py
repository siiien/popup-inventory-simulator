"""Simulation 클래스.

날씨, 기온, 요일과 진열 순위를 반영한 수요 계산과 7일간의 판매 진행을 담당한다.
사용자가 매일 선택한 상위 3개 상품의 진열 순위에 따라 수요를 계산하고,
재고를 반영한 실제 판매량과 매출을 기록해 최종 총매출을 집계한다.
"""


class Simulation:
    def __init__(self, products, inventory, weather_schedule, temperature_schedule,
                 weekday_schedule, weekday_factors, display_factors):
        self.products = products                  # 상품 6개의 Product 객체 리스트
        self.inventory = inventory                # Inventory 객체
        self.weather_schedule = weather_schedule  # 7일간 미리 정한 날씨 목록
        self.temperature_schedule = temperature_schedule  # 7일간 낮 최고기온(°C)과 기온 구간 목록
        self.weekday_schedule = weekday_schedule  # 금요일부터 목요일까지의 요일 목록
        self.weekday_factors = weekday_factors    # 요일 수요 가중치
        self.display_factors = display_factors    # 진열 순위 가중치
        self.current_day = 0                      # 0~6: 진행 일차, 7: 운영 종료
        self.daily_results = []                   # 일별 결과 기록

    def start(self, allocation):
        """초기 재고 배분을 검증하고 창고에서 팝업스토어로 재고를 이동한 뒤 운영을 시작한다."""
        # TODO: 구현
        pass

    def validateDisplayOrder(self, order):
        """상품 ID 3개를 선택했는지, 중복되거나 등록되지 않은 상품이 있는지 확인한다."""
        # TODO: 구현
        pass

    def generateDemand(self, order):
        """기본 일일 수요량 × 날씨 가중치 × 기온 가중치 × 요일 가중치 × 진열 순위 가중치를 계산해
        당일 상품별 수요를 반환한다.

        모든 값을 Decimal로 계산하고 마지막에 한 번만 ROUND_HALF_UP으로 반올림한다.
        """
        # TODO: 구현
        pass

    def simulateDay(self, order):
        """하루 영업을 진행한다.

        진열 순위를 검증한 뒤 당일 수요와 실제 판매량을 계산하고 재고를 차감한다.
        매출, 품절로 놓친 판매량과 잔여 재고를 기록한 뒤 다음 일차로 이동한다.
        마지막 날에는 기록을 마친 뒤 잔여 재고를 창고로 반환한다.
        """
        # TODO: 구현
        pass

    def isFinished(self):
        """7일간의 운영 종료 여부를 확인한다."""
        # TODO: 구현
        pass

    def getFinalResults(self):
        """7일간의 총매출, 상품별 누적 판매량, 품절로 놓친 판매량과
        창고 반환 전 잔여 재고를 집계한다."""
        # TODO: 구현
        pass

    def restart(self):
        """재고, 진행 일차와 일별 결과를 초기화한다.

        날씨, 기온, 요일과 기본 수요 조건은 유지하며,
        이후 선택하는 진열 순위에 따라 수요를 다시 계산한다.
        """
        # TODO: 구현
        pass
