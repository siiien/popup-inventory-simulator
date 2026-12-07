"""ApplicationGUI 클래스 (Gradio)

- 브라우저에서 실행되는 화면과 사용자 입력 관리
- gr.Blocks 안에 초기 재고 배분, 일별 운영, 최종 결과의 3개 화면 영역 구성
- 진행 단계에 따라 해당 화면 영역만 표시
- Simulation 객체와 현재 화면 번호는 gr.State로 세션별 관리
- 입력 오류는 gr.Warning 팝업 알림으로 안내
"""

import os

import gradio as gr

# 화면 번호
ALLOCATION_SCREEN = 0  # 초기 재고 배분
DAILY_SCREEN = 1       # 일별 운영
RESULT_SCREEN = 2      # 최종 결과

# 표 열 이름
STOCK_HEADERS = ["사진", "상품 ID", "상품명", "현재 재고"]
STOCK_DATATYPES = ["html", "str", "str", "number"]  # 사진 열은 HTML <img>로 표시

# 표 안 사진 높이 (px)
THUMBNAIL_HEIGHT = 40
DAY_RESULT_HEADERS = ["상품 ID", "상품명", "진열 순위", "수요", "판매량", "놓친 판매량", "매출", "잔여 재고"]
FINAL_HEADERS = ["상품 ID", "상품명", "누적 판매량", "품절로 놓친 판매량", "잔여 재고 (반환 전)"]


def _formatWon(amount):
    """금액 문자열 반환 (예: 62000 → "62,000원")"""
    return f"{amount:,}원"


def _allocationSummaryText(total, capacity):
    """배분 합계와 남은 수량 문구 반환

    - 수용량 이하: "배분 합계: 300개 / 1,000개 · 남은 수량: 700개"
    - 수용량 초과: "배분 합계: 1,050개 / 1,000개 · 50개 초과"
    """
    if total <= capacity:
        return f"**배분 합계: {total:,}개 / {capacity:,}개 · 남은 수량: {capacity - total:,}개**"
    return f"**배분 합계: {total:,}개 / {capacity:,}개 · {total - capacity:,}개 초과**"


def _screenUpdates(screen):
    """화면 번호에 해당하는 화면 영역만 표시하는 3개 화면의 표시 여부 반환"""
    return tuple(
        gr.Column(visible=(screen == number))
        for number in (ALLOCATION_SCREEN, DAILY_SCREEN, RESULT_SCREEN)
    )


def _dayInfoText(simulation):
    """당일 일차·요일·날씨·기온 안내 문구 반환"""
    info = simulation.getDayInfo()
    return (
        f"### Day {info['day']} · {info['weekday']}요일\n"
        f"날씨: {info['weather']} · 기온: {info['temperature']}°C ({info['temperature_band']} 구간)"
    )


def _thumbnailHtml(image_path):
    """표 안에 넣을 작은 사진 HTML 반환

    - set_static_paths로 허용한 images 폴더 파일을 /gradio_api/file= 경로로 표시
    - 이미지 파일이 없으면 빈 칸
    """
    if not os.path.exists(image_path):
        return ""
    return (f'<img src="/gradio_api/file={os.path.abspath(image_path)}" '
            f'style="height:{THUMBNAIL_HEIGHT}px">')


def _stockRows(simulation):
    """상품별 현재 팝업스토어 재고 표 데이터 반환 (사진, 상품 ID, 상품명, 현재 재고)"""
    return [
        [_thumbnailHtml(product.getImagePath()), product.getProductId(), product.getName(),
         simulation.getStock(product.getProductId())]
        for product in simulation.getProducts()
    ]


def _dayResultText(simulation, result):
    """전날 영업일, 당일 매출, 누적 매출 안내 문구 반환"""
    total = simulation.getFinalResults()["total_revenue"]
    return (
        f"### Day {result['day']} ({result['weekday']}) 결과\n"
        f"당일 매출: {_formatWon(result['total_revenue'])} · 누적 매출: {_formatWon(total)}"
    )


def _dayResultRows(simulation, result):
    """상품별 전날 운영 결과 표 데이터 반환

    - 진열 순위: 1~3순위 상품은 "n순위", 나머지 상품은 "-"
    """
    rows = []
    for product in simulation.getProducts():
        product_id = product.getProductId()
        if product_id in result["order"]:
            rank = f"{result['order'].index(product_id) + 1}순위"
        else:
            rank = "-"
        rows.append([
            product_id,
            product.getName(),
            rank,
            result["demand"][product_id],
            result["sold"][product_id],
            result["lost"][product_id],
            _formatWon(result["revenue"][product_id]),
            result["remaining"][product_id],
        ])
    return rows


def _finalResultText(final_results):
    """7일간 총매출 안내 문구 반환"""
    return f"## 7일간 총매출: {_formatWon(final_results['total_revenue'])}"


def _finalResultRows(simulation, final_results):
    """상품별 누적 판매량, 품절로 놓친 판매량, 창고 반환 전 잔여 재고 표 데이터 반환"""
    return [
        [
            product.getProductId(),
            product.getName(),
            final_results["sold"][product.getProductId()],
            final_results["lost"][product.getProductId()],
            final_results["remaining"][product.getProductId()],
        ]
        for product in simulation.getProducts()
    ]


class ApplicationGUI:
    def __init__(self, simulation):
        # main.py에서 생성한 Simulation 객체. launch()에서 gr.State의 초기값으로 사용하며,
        # gr.State가 세션마다 복사하여 세션별로 재고·진행 일차·판매 결과 유지
        self._simulation = simulation
        # 현재 표시할 화면 번호 (0: 초기 재고 배분, 1: 일별 운영, 2: 최종 결과).
        # launch()에서 gr.State의 초기값으로 사용하며, 화면 영역의 표시 여부 결정
        self._current_screen = ALLOCATION_SCREEN

        # 화면 메서드에서 만든 Gradio 컴포넌트 (launch()에서 이벤트 연결에 사용)
        self._simulation_state = None   # 세션별 Simulation 객체 gr.State
        self._screen_state = None       # 세션별 화면 번호 gr.State
        self._allocation_screen = None  # 초기 재고 배분 화면 영역
        self._allocation_inputs = []    # 상품별 배분 수량 입력란 6개 (상품 순서)
        self._allocation_summary = None # 배분 합계·남은 수량 문구
        self._start_button = None
        self._daily_screen = None       # 일별 운영 화면 영역
        self._day_info = None           # 당일 일차·요일·날씨·기온
        self._stock_table = None        # 상품별 현재 재고 표
        self._rank_dropdowns = []       # 1·2·3순위 상품 선택란 3개
        self._next_day_button = None
        self._day_result_text = None    # 전날 결과 요약 (당일 매출·누적 매출)
        self._day_result_table = None   # 상품별 전날 결과 표
        self._result_screen = None      # 최종 결과 화면 영역
        self._final_result_text = None  # 7일간 총매출
        self._final_result_table = None # 상품별 최종 결과 표
        self._restart_button = None

    def showAllocationScreen(self):
        """초기 재고 배분 화면 구성

        - 상품 카드 6개 (3개씩 2줄): 이미지, 상품명·판매 가격·초기 창고 재고, 배분 수량 입력란
        - 이미지 파일이 없으면 이미지 칸 비움
        - 배분 수량 입력란: gr.Number(precision=0)으로 정수 입력, 기본값 0
        - 배분 합계·남은 수량 문구 (입력할 때마다 갱신), 시작 버튼
        """
        products = self._simulation.getProducts()
        with gr.Column(visible=(self._current_screen == ALLOCATION_SCREEN)) as screen:
            gr.Markdown("## 초기 재고 배분\n창고 재고 중 팝업스토어로 가져갈 수량을 상품별로 입력")
            for row_start in range(0, len(products), 3):
                with gr.Row():
                    for product in products[row_start:row_start + 3]:
                        with gr.Column(variant="panel"):
                            image_path = product.getImagePath()
                            gr.Image(
                                value=image_path if os.path.exists(image_path) else None,
                                show_label=False,
                                interactive=False,
                                height=220,
                            )
                            gr.Markdown(
                                f"**{product.getProductId()} · {product.getName()}**\n\n"
                                f"판매 가격: {_formatWon(product.getPrice())}  \n"
                                f"초기 창고 재고: {self._simulation.getWarehouseStock(product.getProductId()):,}개"
                            )
                            self._allocation_inputs.append(
                                gr.Number(label="배분 수량", value=0, precision=0)
                            )
            self._allocation_summary = gr.Markdown(
                _allocationSummaryText(0, self._simulation.getCapacity())
            )
            self._start_button = gr.Button("시작", variant="primary")
        self._allocation_screen = screen

    def showDailyScreen(self):
        """일별 운영 화면 구성

        - 당일 일차·요일·날씨·기온, 상품별 현재 재고 표
        - 1·2·3순위 상품 선택란 3개 (gr.Dropdown): "ID · 상품명" 표시, 상품 ID 전달
        - 하루 진행 버튼
        - 전날 결과 요약(당일 매출·누적 매출)과 상품별 전날 결과 표
        """
        choices = [
            (f"{product.getProductId()} · {product.getName()}", product.getProductId())
            for product in self._simulation.getProducts()
        ]
        with gr.Column(visible=(self._current_screen == DAILY_SCREEN)) as screen:
            gr.Markdown("## 일별 운영")
            self._day_info = gr.Markdown()
            self._stock_table = gr.Dataframe(
                headers=STOCK_HEADERS, datatype=STOCK_DATATYPES, label="현재 재고", interactive=False
            )
            with gr.Row():
                self._rank_dropdowns = [
                    gr.Dropdown(choices=choices, value=None, label=f"{rank}순위 상품")
                    for rank in (1, 2, 3)
                ]
            self._next_day_button = gr.Button("하루 진행", variant="primary")
            self._day_result_text = gr.Markdown()
            self._day_result_table = gr.Dataframe(
                headers=DAY_RESULT_HEADERS, label="전날 결과", interactive=False
            )
        self._daily_screen = screen

    def showResultScreen(self):
        """최종 결과 화면 구성

        - 7일간 총매출
        - 상품별 누적 판매량, 품절로 놓친 판매량, 창고 반환 전 잔여 재고 표
        - 다시 시작 버튼
        """
        with gr.Column(visible=(self._current_screen == RESULT_SCREEN)) as screen:
            gr.Markdown("## 최종 결과")
            self._final_result_text = gr.Markdown()
            self._final_result_table = gr.Dataframe(
                headers=FINAL_HEADERS, label="상품별 결과", interactive=False
            )
            self._restart_button = gr.Button("다시 시작", variant="primary")
        self._result_screen = screen

    def handleAllocationChange(self, simulation, *allocation_values):
        """배분 수량 입력 변경 이벤트 처리

        - 음수 입력란은 0으로 변경, gr.Warning 안내
        - 빈 입력란은 0개로 계산
        - 반환 순서: 배분 수량 6개 (음수만 0, 나머지는 갱신 생략), 배분 합계·남은 수량 문구
        """
        product_ids = [product.getProductId() for product in simulation.getProducts()]
        input_updates = []
        total = 0
        for product_id, value in zip(product_ids, allocation_values):
            if value is not None and value < 0:
                gr.Warning(f"{product_id}: 배분 수량은 0 이상만 입력 가능 (0으로 변경)")
                input_updates.append(0)
            else:
                input_updates.append(gr.skip())
                total += value or 0
        return (*input_updates, _allocationSummaryText(total, simulation.getCapacity()))

    def handleStart(self, simulation, *allocation_values):
        """시작 버튼 클릭 이벤트 처리

        - 배분 수량을 {상품 ID: 수량}으로 묶어 start(allocation) 호출
        - 성공: 갱신된 객체, 일별 운영 화면 번호, 화면 표시 여부, 1일차 정보·재고 표, 빈 전날 결과 반환
        - 입력 오류: gr.Warning 안내 후 기존 상태 유지 (화면 값 갱신 생략)
        - 반환 순서: simulation, 화면 번호, 화면 3개, 당일 정보, 재고 표, 전날 결과 요약, 전날 결과 표
        """
        product_ids = [product.getProductId() for product in simulation.getProducts()]
        allocation = dict(zip(product_ids, allocation_values))
        try:
            simulation.start(allocation)
        except ValueError as error:
            gr.Warning(str(error))
            return (simulation, ALLOCATION_SCREEN, *_screenUpdates(ALLOCATION_SCREEN),
                    gr.skip(), gr.skip(), gr.skip(), gr.skip())

        return (
            simulation,
            DAILY_SCREEN,
            *_screenUpdates(DAILY_SCREEN),
            _dayInfoText(simulation),
            _stockRows(simulation),
            "### 전날 결과\n아직 진행한 영업일 없음",
            [],
        )

    def handleNextDay(self, simulation, rank1, rank2, rank3):
        """하루 진행 버튼 클릭 이벤트 처리

        - 1·2·3순위 상품 ID로 simulateDay(order) 호출
        - 운영 중: 일별 운영 화면 유지, 다음 일차 정보·재고 표·전날 결과 갱신
        - 운영 종료: 최종 결과 화면 표시, 총매출과 상품별 최종 결과 표 갱신
        - 잘못된 진열 선택: gr.Warning 안내 후 일차 유지 (화면 값 갱신 생략)
        - 반환 순서: simulation, 화면 번호, 화면 3개, 당일 정보, 재고 표,
          전날 결과 요약, 전날 결과 표, 총매출, 최종 결과 표
        """
        try:
            result = simulation.simulateDay([rank1, rank2, rank3])
        except ValueError as error:
            gr.Warning(str(error))
            return (simulation, DAILY_SCREEN, *_screenUpdates(DAILY_SCREEN),
                    gr.skip(), gr.skip(), gr.skip(), gr.skip(), gr.skip(), gr.skip())

        if simulation.isFinished():
            final_results = simulation.getFinalResults()
            return (
                simulation,
                RESULT_SCREEN,
                *_screenUpdates(RESULT_SCREEN),
                gr.skip(),
                gr.skip(),
                gr.skip(),
                gr.skip(),
                _finalResultText(final_results),
                _finalResultRows(simulation, final_results),
            )

        return (
            simulation,
            DAILY_SCREEN,
            *_screenUpdates(DAILY_SCREEN),
            _dayInfoText(simulation),
            _stockRows(simulation),
            _dayResultText(simulation, result),
            _dayResultRows(simulation, result),
            gr.skip(),
            gr.skip(),
        )

    def handleRestart(self, simulation):
        """다시 시작 버튼 클릭 이벤트 처리

        - restart() 호출 후 초기 재고 배분 화면 표시
        - 배분 수량 0, 배분 합계·남은 수량 초기화, 진열 선택 해제, 일별·최종 결과 표시 비움
        - 반환 순서: simulation, 화면 번호, 화면 3개, 배분 수량 6개, 배분 합계·남은 수량,
          진열 선택 3개, 당일 정보, 재고 표, 전날 결과 요약, 전날 결과 표, 총매출, 최종 결과 표
        """
        simulation.restart()
        product_count = len(simulation.getProducts())
        return (
            simulation,
            ALLOCATION_SCREEN,
            *_screenUpdates(ALLOCATION_SCREEN),
            *([0] * product_count),
            _allocationSummaryText(0, simulation.getCapacity()),
            None, None, None,
            "",
            [],
            "",
            [],
            "",
            [],
        )

    def launch(self):
        """gr.Blocks 안에 3개 화면 구성, 버튼 이벤트 연결 후 Gradio 앱 실행

        - 현재 재고 표의 사진 표시를 위해 images 폴더를 gr.set_static_paths로 허용
        """
        gr.set_static_paths(paths=["images"])
        with gr.Blocks(title="7일 팝업스토어 매출 전략 시뮬레이터") as demo:
            gr.Markdown("# 7일 팝업스토어 매출 전략 시뮬레이터")
            self._simulation_state = gr.State(self._simulation)
            self._screen_state = gr.State(self._current_screen)

            self.showAllocationScreen()
            self.showDailyScreen()
            self.showResultScreen()

            screens = [self._allocation_screen, self._daily_screen, self._result_screen]
            states = [self._simulation_state, self._screen_state]
            daily_outputs = [self._day_info, self._stock_table,
                             self._day_result_text, self._day_result_table]
            final_outputs = [self._final_result_text, self._final_result_table]

            for allocation_input in self._allocation_inputs:
                allocation_input.change(
                    self.handleAllocationChange,
                    inputs=[self._simulation_state, *self._allocation_inputs],
                    outputs=[*self._allocation_inputs, self._allocation_summary],
                    show_progress="hidden",
                )
            self._start_button.click(
                self.handleStart,
                inputs=[self._simulation_state, *self._allocation_inputs],
                outputs=[*states, *screens, *daily_outputs],
            )
            self._next_day_button.click(
                self.handleNextDay,
                inputs=[self._simulation_state, *self._rank_dropdowns],
                outputs=[*states, *screens, *daily_outputs, *final_outputs],
            )
            self._restart_button.click(
                self.handleRestart,
                inputs=[self._simulation_state],
                outputs=[*states, *screens, *self._allocation_inputs, self._allocation_summary,
                         *self._rank_dropdowns,
                         *daily_outputs, *final_outputs],
            )

        demo.launch()
