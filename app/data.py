"""시뮬레이션에 사용하는 고정 데이터.

상품명과 판매 가격은 브랜드의 공개 정보를 기준으로 한다.
기준 일일 수요(base_demand)와 초기 창고 재고는 게임을 위한 가상 데이터이다.
가중치는 반올림 오차를 막기 위해 처음부터 Decimal 문자열로 정의한다.
"""

from decimal import Decimal
from pathlib import Path

ASSETS_DIR = Path(__file__).resolve().parent.parent / "assets"
IMAGES_DIR = ASSETS_DIR / "images"

# 팝업스토어 최대 수용량
POPUP_CAPACITY = 1000

# 모든 상품의 사이즈
SIZE = "Free"

# 날씨 수요 가중치: 일반 의류(P01·P02·P04·P05)
GENERAL_WEATHER_FACTORS = {
    "Sunny": Decimal("1.00"),
    "Cloudy": Decimal("0.83"),
    "Rainy": Decimal("0.58"),
}

# 날씨 수요 가중치: 캡 모자(P03)
CAP_WEATHER_FACTORS = {
    "Sunny": Decimal("1.00"),
    "Cloudy": Decimal("0.60"),
    "Rainy": Decimal("0.30"),
}

# 날씨 수요 가중치: UV 우산(P06). 맑은 날에는 양산 용도로도 수요가 발생한다고 가정
UMBRELLA_WEATHER_FACTORS = {
    "Sunny": Decimal("0.40"),
    "Cloudy": Decimal("0.50"),
    "Rainy": Decimal("1.00"),
}

# 기온 구간 (낮 최고기온 기준). 기온별 옷차림 가이드(월드크리닝 「기온별 옷차림」)의
# 구간 중 10월 말에 해당하는 다섯 구간을 사용한다.
TEMPERATURE_BANDS = ["20~22°C", "17~19°C", "12~16°C", "9~11°C", "5~8°C"]

# 기온 구간별 체감 라벨 (화면 표시용, 수요 계산에는 미사용)
TEMPERATURE_BAND_LABELS = {
    "20~22°C": "Warm",
    "17~19°C": "Mild",
    "12~16°C": "Cool",
    "9~11°C": "Chilly",
    "5~8°C": "Cold",
}


def _temperature_factors(*values):
    """TEMPERATURE_BANDS 순서대로 받은 가중치 문자열을 구간별 Decimal 딕셔너리로 만든다."""
    return {band: Decimal(value) for band, value in zip(TEMPERATURE_BANDS, values)}


# 기온 수요 가중치 (20~22°C, 17~19°C, 12~16°C, 9~11°C, 5~8°C)
HOODIE_TEMPERATURE_FACTORS = _temperature_factors("0.50", "1.00", "1.00", "0.70", "0.40")
TEE_TEMPERATURE_FACTORS = _temperature_factors("1.00", "0.60", "0.30", "0.15", "0.10")
CAP_TEMPERATURE_FACTORS = _temperature_factors("1.00", "1.00", "1.00", "0.70", "0.50")
HOOD_JACKET_TEMPERATURE_FACTORS = _temperature_factors("0.40", "0.80", "1.00", "1.00", "0.60")
FUR_JACKET_TEMPERATURE_FACTORS = _temperature_factors("0.10", "0.20", "0.50", "0.80", "1.00")
UMBRELLA_TEMPERATURE_FACTORS = _temperature_factors("1.00", "1.00", "1.00", "1.00", "1.00")

# (상품 ID, 상품명, 판매 가격, 기준 일일 수요, 초기 창고 재고, 날씨 가중치, 기온 가중치, 이미지 경로)
# 기준 일일 수요는 기온 가중치 추가에 맞춰 기존 값의 1.4배로 조정했다.
# 이미지는 브랜드 상품 페이지에서 직접 저장해 assets/images 폴더에 넣는다.
PRODUCT_DATA = [
    ("P01", "G COMFORT HOODIE (BLACK)", 62000, 98, 300,
     GENERAL_WEATHER_FACTORS, HOODIE_TEMPERATURE_FACTORS, str(IMAGES_DIR / "P01.png")),
    ("P02", "G BABY TEE (COTTON CANDY)", 42000, 140, 400,
     GENERAL_WEATHER_FACTORS, TEE_TEMPERATURE_FACTORS, str(IMAGES_DIR / "P02.png")),
    ("P03", "G PATCH CAP (WHITE NAVY)", 68000, 112, 300,
     CAP_WEATHER_FACTORS, CAP_TEMPERATURE_FACTORS, str(IMAGES_DIR / "P03.png")),
    ("P04", "G PACKABLE HOOD JACKET (IVORY)", 198000, 63, 200,
     GENERAL_WEATHER_FACTORS, HOOD_JACKET_TEMPERATURE_FACTORS, str(IMAGES_DIR / "P04.png")),
    ("P05", "G MIX FUR JACKET (BROWN)", 358000, 28, 100,
     GENERAL_WEATHER_FACTORS, FUR_JACKET_TEMPERATURE_FACTORS, str(IMAGES_DIR / "P05.png")),
    ("P06", "GLOWNY X MY MELODY MINI BOW UV UMBRELLA (NAVY)", 58000, 168, 400,
     UMBRELLA_WEATHER_FACTORS, UMBRELLA_TEMPERATURE_FACTORS, str(IMAGES_DIR / "P06.png")),
]

# 7일 일정 (금요일 ~ 목요일). 재시작해도 동일하게 유지한다.
WEEKDAY_SCHEDULE = ["Fri", "Sat", "Sun", "Mon", "Tue", "Wed", "Thu"]
WEATHER_SCHEDULE = ["Cloudy", "Sunny", "Rainy", "Sunny", "Cloudy", "Rainy", "Sunny"]

# 7일 기온 일정: (낮 최고기온 °C, 기온 구간)
TEMPERATURE_SCHEDULE = [
    (16, "12~16°C"),  # 금
    (21, "20~22°C"),  # 토
    (15, "12~16°C"),  # 일
    (8, "5~8°C"),     # 월
    (10, "9~11°C"),   # 화
    (13, "12~16°C"),  # 수
    (18, "17~19°C"),  # 목
]

# 요일 수요 가중치: 평일(월~금) 0.67, 주말(토·일) 1.00
WEEKDAY_FACTORS = {
    "Mon": Decimal("0.67"),
    "Tue": Decimal("0.67"),
    "Wed": Decimal("0.67"),
    "Thu": Decimal("0.67"),
    "Fri": Decimal("0.67"),
    "Sat": Decimal("1.00"),
    "Sun": Decimal("1.00"),
}

# 진열 순위 가중치: [1순위, 2순위, 3순위, 나머지 상품]
DISPLAY_FACTORS = [
    Decimal("1.00"),
    Decimal("0.80"),
    Decimal("0.60"),
    Decimal("0.40"),
]
