"""Product 클래스.

상품 ID, 상품명, 판매 가격, 기본 일일 수요량, 날씨별·기온별 수요 가중치와 상품 이미지 경로를 관리한다.
상품 6개를 각각 하나의 Product 객체로 생성하며, 사이즈는 모두 Free로 고정한다.
"""


class Product:
    def __init__(self, product_id, name, size, price, base_demand, weather_factors,
                 temperature_factors, image_path):
        self.product_id = product_id            # 상품 고유 ID (P01 ~ P06)
        self.name = name                        # 상품명
        self.size = size                        # 고정 사이즈 Free
        self.price = price                      # 1개당 고정 판매 가격(원)
        self.base_demand = base_demand          # 모든 가중치가 1.00일 때의 일일 수요량
        self.weather_factors = weather_factors  # 날씨별 수요 가중치
        self.temperature_factors = temperature_factors  # 기온 구간별 수요 가중치
        self.image_path = image_path            # 초기 배분 화면에 표시할 상품 이미지 경로

    def getPrice(self):
        """상품의 판매 가격을 반환한다."""
        # TODO: 구현
        pass

    def getBaseDemand(self):
        """상품의 기준 일일 수요량을 반환한다."""
        # TODO: 구현
        pass

    def getWeatherFactor(self, weather):
        """전달받은 날씨에 해당하는 상품의 수요 가중치를 반환한다."""
        # TODO: 구현
        pass

    def getTemperatureFactor(self, temperature_band):
        """전달받은 기온 구간에 해당하는 상품의 수요 가중치를 반환한다."""
        # TODO: 구현
        pass
