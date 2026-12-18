"""Product 클래스

- 상품 ID, 상품명, 판매 가격, 기본 일일 수요량, 날씨별·기온별 수요 가중치, 상품 이미지 경로 관리
- 상품 6개를 각각 하나의 Product 객체로 생성
- 사이즈는 모두 Free로 고정
"""


class Product:
    def __init__(self, product_id, name, size, price, base_demand, weather_factors,
                 temperature_factors, image_path):
        self._product_id = product_id           # 상품 고유 ID (P01 ~ P06)
        self._name = name                       # 상품명
        self._size = size                       # 고정 사이즈 Free
        self._price = price                     # 1개당 고정 판매 가격(원)
        self._base_demand = base_demand         # 모든 가중치가 1.00일 때의 일일 수요량
        self._weather_factors = weather_factors  # 날씨별 수요 가중치
        self._temperature_factors = temperature_factors  # 기온 구간별 수요 가중치
        self._image_path = image_path           # 초기 배분 화면에 표시할 상품 이미지 경로

    def getPrice(self):
        """상품 1개의 판매 가격(원) 반환"""
        return self._price

    def getBaseDemand(self):
        """모든 가중치가 1.00일 때의 기준 일일 수요량 반환"""
        return self._base_demand

    def getWeatherFactor(self, weather):
        """전달받은 날씨에 해당하는 수요 가중치(Decimal) 반환

        등록되지 않은 날씨: ValueError 발생
        """
        if weather not in self._weather_factors:
            raise ValueError(f"{self._product_id}: unregistered weather ({weather})")
        return self._weather_factors[weather]

    def getTemperatureFactor(self, temperature_band):
        """전달받은 기온 구간에 해당하는 수요 가중치(Decimal) 반환

        등록되지 않은 기온 구간: ValueError 발생
        """
        if temperature_band not in self._temperature_factors:
            raise ValueError(f"{self._product_id}: unregistered temperature band ({temperature_band})")
        return self._temperature_factors[temperature_band]

    def getProductId(self):
        """상품 고유 ID 반환"""
        return self._product_id

    def getName(self):
        """상품명 반환"""
        return self._name

    def getImagePath(self):
        """상품 이미지 경로 반환"""
        return self._image_path
