"""프로그램 실행 파일

- app/data.py의 고정 데이터로 Product, Inventory, Simulation 객체 생성
- Simulation 객체와 기온 구간 라벨을 ApplicationGUI에 전달한 뒤 Gradio 앱 실행
"""

from app.data import (
    DISPLAY_FACTORS,
    POPUP_CAPACITY,
    PRODUCT_DATA,
    SIZE,
    TEMPERATURE_BAND_LABELS,
    TEMPERATURE_SCHEDULE,
    WEATHER_SCHEDULE,
    WEEKDAY_FACTORS,
    WEEKDAY_SCHEDULE,
)
from app.inventory import Inventory
from app.product import Product
from app.simulation import Simulation


def createSimulation():
    """Simulation 객체 생성

    - PRODUCT_DATA로 상품 6개의 Product 객체 리스트 생성
    - 상품별 초기 창고 재고와 팝업 수용량으로 Inventory 객체 생성
    - 상품·재고·7일 일정·가중치로 Simulation 객체 생성 후 반환
    """
    products = []
    initial_stock = {}
    for (product_id, name, price, base_demand, stock,
         weather_factors, temperature_factors, image_path) in PRODUCT_DATA:
        products.append(Product(product_id, name, SIZE, price, base_demand,
                                weather_factors, temperature_factors, image_path))
        initial_stock[product_id] = stock

    inventory = Inventory(initial_stock, POPUP_CAPACITY)

    return Simulation(products, inventory, WEATHER_SCHEDULE, TEMPERATURE_SCHEDULE,
                      WEEKDAY_SCHEDULE, WEEKDAY_FACTORS, DISPLAY_FACTORS)


def main():
    """Simulation 객체 생성 후 기온 구간 라벨과 함께 ApplicationGUI에 전달, Gradio 앱 실행"""
    # 시뮬레이션 계산과 테스트에는 Gradio가 필요 없다.
    from app.gui import ApplicationGUI

    simulation = createSimulation()
    app = ApplicationGUI(simulation, TEMPERATURE_BAND_LABELS)
    app.launch()


if __name__ == "__main__":
    main()
