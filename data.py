"""시뮬레이션에 사용하는 고정 데이터.

상품명과 판매 가격은 브랜드의 공개 정보를 기준으로 한다.
기준 일일 수요(base_demand)와 초기 창고 재고는 게임을 위한 가상 데이터이다.
가중치는 반올림 오차를 막기 위해 처음부터 Decimal 문자열로 정의한다.
"""

from decimal import Decimal

# 팝업스토어 최대 수용량
POPUP_CAPACITY = 1000

# 모든 상품의 사이즈
SIZE = "Free"

# 날씨 수요 가중치: 일반 상품(P01~P05)
GENERAL_WEATHER_FACTORS = {
    "맑음": Decimal("1.00"),
    "흐림": Decimal("0.83"),
    "비": Decimal("0.58"),
}

# 날씨 수요 가중치: 우산(P06)
UMBRELLA_WEATHER_FACTORS = {
    "맑음": Decimal("0.20"),
    "흐림": Decimal("0.50"),
    "비": Decimal("1.00"),
}

# (상품 ID, 상품명, 판매 가격, 기준 일일 수요, 초기 창고 재고, 날씨 가중치, 이미지 경로)
# 이미지는 브랜드 상품 페이지에서 직접 저장해 images 폴더에 넣는다.
PRODUCT_DATA = [
    ("P01", "G COMFORT HOODIE (BLACK)", 62000, 70, 300, GENERAL_WEATHER_FACTORS,
     "images/P01.jpg"),
    ("P02", "G BABY TEE (COTTON CANDY)", 42000, 100, 400, GENERAL_WEATHER_FACTORS,
     "images/P02.jpg"),
    ("P03", "G CLASSIC BEANIE (DEEP NAVY)", 72000, 80, 300, GENERAL_WEATHER_FACTORS,
     "images/P03.jpg"),
    ("P04", "G PACKABLE HOOD JACKET (IVORY)", 198000, 45, 200, GENERAL_WEATHER_FACTORS,
     "images/P04.jpg"),
    ("P05", "G MIX FUR JACKET (BROWN)", 358000, 20, 100, GENERAL_WEATHER_FACTORS,
     "images/P05.jpg"),
    ("P06", "GLOWNY X MY MELODY MINI BOW UV UMBRELLA (NAVY)", 58000, 120, 400,
     UMBRELLA_WEATHER_FACTORS, "images/P06.jpg"),
]

# 7일 일정 (금요일 ~ 목요일). 재시작해도 동일하게 유지한다.
WEEKDAY_SCHEDULE = ["금", "토", "일", "월", "화", "수", "목"]
WEATHER_SCHEDULE = ["흐림", "맑음", "비", "맑음", "흐림", "비", "맑음"]

# 요일 수요 가중치: 평일(월~금) 0.67, 주말(토·일) 1.00
WEEKDAY_FACTORS = {
    "월": Decimal("0.67"),
    "화": Decimal("0.67"),
    "수": Decimal("0.67"),
    "목": Decimal("0.67"),
    "금": Decimal("0.67"),
    "토": Decimal("1.00"),
    "일": Decimal("1.00"),
}

# 진열 순위 가중치: 1순위, 2순위, 3순위, 나머지 상품
DISPLAY_FACTORS = {
    1: Decimal("1.00"),
    2: Decimal("0.80"),
    3: Decimal("0.60"),
    "other": Decimal("0.40"),
}
