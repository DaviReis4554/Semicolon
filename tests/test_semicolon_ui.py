import os
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QLabel

from native_window import _hex_para_colorref, aplicar_tema_barra_titulo
from semicolon_ui import NavigationBar, SidebarPanel


class SidebarPanelTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.sidebar = SidebarPanel()

    def tearDown(self):
        self.sidebar.close()
        self.sidebar.deleteLater()
        self.app.processEvents()

    def test_brand_area_is_an_empty_placeholder(self):
        self.assertEqual(self.sidebar.brand_placeholder.objectName(), "BrandPlaceholder")
        self.assertEqual(self.sidebar.brand_placeholder.findChildren(QLabel), [])
        self.assertEqual(self.sidebar.brand_placeholder.accessibleName(), "Placeholder da marca")

    def test_tabs_keep_stable_ids_and_emit_activation(self):
        activated = []
        self.sidebar.tabActivated.connect(activated.append)
        self.sidebar.set_tabs(
            [
                {"id": 10, "title": "Primeira", "subtitle": "Página inicial"},
                {"id": 20, "title": "Segunda", "subtitle": "example.com"},
            ],
            10,
        )

        self.assertEqual(self.sidebar.ordered_tab_ids(), [10, 20])
        self.assertEqual(self.sidebar.tab_list.currentItem().text(), "Primeira")

        self.sidebar.tab_list.setCurrentRow(1)
        self.assertEqual(activated, [20])
        self.assertTrue(self.sidebar.select_tab(10))
        self.assertEqual(activated, [20])

    def test_collapsed_mode_is_compact_and_reversible(self):
        changes = []
        self.sidebar.collapseChanged.connect(changes.append)

        self.sidebar.set_collapsed(True)
        self.assertTrue(self.sidebar.is_collapsed())
        self.assertEqual(self.sidebar.width(), SidebarPanel.COLLAPSED_WIDTH)
        self.assertTrue(self.sidebar.brand_label.isHidden())

        self.sidebar.set_collapsed(False)
        self.assertFalse(self.sidebar.is_collapsed())
        self.assertEqual(self.sidebar.width(), SidebarPanel.EXPANDED_WIDTH)
        self.assertFalse(self.sidebar.brand_label.isHidden())
        self.assertEqual(changes, [True, False])


class NativeTitleBarTests(unittest.TestCase):
    def test_converts_theme_hex_to_windows_colorref(self):
        self.assertEqual(_hex_para_colorref("#0D0F12"), 0x120F0D)
        self.assertEqual(_hex_para_colorref("#F3F5F7"), 0xF7F5F3)

    def test_applies_dark_caption_text_and_border_colors(self):
        attributes = []

        class FakeWindow:
            @staticmethod
            def winId():
                return 42

        def fake_dwm_set_window_attribute(_hwnd, attribute, _value, _size):
            attributes.append(attribute)
            return 0

        with patch("native_window.sys.platform", "win32"):
            applied = aplicar_tema_barra_titulo(
                FakeWindow(), dwm_set_window_attribute=fake_dwm_set_window_attribute
            )

        self.assertTrue(applied)
        self.assertEqual(attributes, [20, 35, 36, 34])


class NavigationBarTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_exposes_browser_controls(self):
        navbar = NavigationBar()
        try:
            self.assertEqual(navbar.barra_url.objectName(), "AddressBar")
            self.assertEqual(navbar.btn_voltar.toolTip(), "Voltar")
            self.assertEqual(navbar.btn_avancar.toolTip(), "Avançar")
            self.assertEqual(navbar.btn_recarregar.toolTip(), "Recarregar")
            self.assertEqual(navbar.btn_historico.toolTip(), "Abrir histórico")
        finally:
            navbar.deleteLater()
            self.app.processEvents()


if __name__ == "__main__":
    unittest.main()
