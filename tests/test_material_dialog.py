from PySide6.QtWidgets import QApplication

from app.dialogs.material_dialog import MaterialInputDialog
from app.models.material_model import MaterialCategory


def test_material_input_dialog_creates_model() -> None:
    app = QApplication.instance() or QApplication([])

    dialog = MaterialInputDialog()
    dialog.name_input.setText("EPS 035")
    dialog.lambda_input.setValue(0.035)

    category_index = dialog.category_input.findData(
        MaterialCategory.INSULATION
    )
    dialog.category_input.setCurrentIndex(category_index)

    material = dialog.get_material()

    assert material.name == "EPS 035"
    assert material.category == MaterialCategory.INSULATION
    assert material.thermal_conductivity_w_mk == 0.035

    dialog.close()
