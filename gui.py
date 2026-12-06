"""ApplicationGUI 클래스 (Gradio).

Gradio를 사용해 브라우저에서 실행되는 화면과 사용자 입력을 관리한다.
gr.Blocks 안에 초기 재고 배분, 일별 진열 선택 및 운영 결과, 최종 결과의
총 3개 화면 영역을 구성하고, 진행 단계에 따라 해당 영역을 표시한다.

Simulation 객체와 현재 화면 번호는 gr.State로 세션별로 관리하여
버튼을 클릭하는 동안 게임 상태를 유지한다. 버튼 이벤트에서 입력값을 전달하고,
반환된 결과로 화면을 갱신한다.
"""

import gradio as gr

# 화면 번호
ALLOCATION_SCREEN = 0  # 초기 재고 배분
DAILY_SCREEN = 1       # 일별 운영
RESULT_SCREEN = 2      # 최종 결과


class ApplicationGUI:
    def __init__(self):
        # 세션별 Simulation 객체. gr.State에 저장하여 버튼 이벤트의 입력과 출력으로 전달하며,
        # 재고·진행 일차·판매 결과를 유지한다.
        self.simulation = None
        # 현재 표시할 화면 번호 (0: 초기 재고 배분, 1: 일별 운영, 2: 최종 결과).
        # gr.State로 세션별 관리하고 화면 영역의 표시 여부를 결정한다.
        self.current_screen = None
        # TODO: gr.Blocks 안에서 gr.State 생성, 3개 화면 구성, 버튼 이벤트 연결

    def showAllocationScreen(self):
        """초기 재고 배분 화면을 구성한다.

        - 상품 카드 6개: 상품마다 이미지(gr.Image), 상품명·판매 가격·초기 창고 재고,
          배분 수량 입력란(gr.Number)을 한 카드에 묶어 표시
          gr.Number는 기본적으로 실수를 반환하므로 precision=0으로 정수를 받는다.
        - 팝업 수용량
        - 시작 버튼
        """
        # TODO: 구현
        pass

    def showDailyScreen(self):
        """일별 운영 화면을 구성한다.

        - 당일 날씨·기온·요일·현재 재고
        - 1·2·3순위 상품을 고르는 선택란 3개 (gr.Dropdown)
        - 하루 진행 버튼
        - 일별 운영 결과 표
        """
        # TODO: 구현
        pass

    def showResultScreen(self):
        """최종 결과 화면을 구성한다.

        - 7일간 총매출
        - 상품별 누적 판매량, 품절로 놓친 판매량, 창고 반환 전 잔여 재고를 보여 주는 결과 표
        - 다시 시작 버튼
        """
        # TODO: 구현
        pass

    def handleStart(self, simulation, *allocation_values):
        """시작 버튼의 클릭 이벤트를 처리한다.

        배분 수량과 현재 Simulation 객체를 전달받아 start(allocation)를 호출한다.
        - 성공: 갱신된 객체, 화면 번호와 일별 운영 화면 표시값을 반환한다.
        - 입력 오류: 안내를 표시하고 기존 상태를 유지한다.
        """
        # TODO: 구현
        pass

    def handleNextDay(self, simulation, rank1, rank2, rank3):
        """하루 진행 버튼의 클릭 이벤트를 처리한다.

        1·2·3순위 상품 ID와 현재 Simulation 객체를 전달받아 simulateDay(order)를 호출한다.
        - 갱신된 객체와 운영 결과를 반환한다.
        - 종료 여부에 따라 일별 운영 또는 최종 결과 화면을 표시한다.
        - 잘못된 진열 선택: 안내를 표시하고 일차를 유지한다.
        """
        # TODO: 구현
        pass

    def handleRestart(self, simulation):
        """다시 시작 버튼의 클릭 이벤트를 처리한다.

        현재 Simulation 객체를 전달받아 restart()를 호출한다.
        초기화된 객체와 초기 재고 배분 화면 표시값을 반환하고,
        이전 게임의 입력값·진열 선택·결과 표시를 초기화한다.
        """
        # TODO: 구현
        pass
