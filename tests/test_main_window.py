from PySide6.QtWidgets import QApplication

from app.ui.main_window import MainWindow


def test_main_window_can_be_created() -> None:
    app = QApplication.instance() or QApplication([])
    window = MainWindow()

    assert window.windowTitle() == "Morlock PlanPro v0.5.0"
    assert "Dashboard" in window.page_map

    window.close()