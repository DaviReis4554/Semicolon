import os
import tempfile
import unittest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
os.environ.setdefault("QTWEBENGINE_CHROMIUM_FLAGS", "--disable-gpu --no-sandbox")

from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QApplication
from PySide6.QtWebEngineWidgets import QWebEngineView

from Semicolon import CustomPage, FavoritosWidget, HistoricoWidget, Semicolon


class SemicolonTabIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        self.window = Semicolon(self.temp_dir.name, show_on_start=False)
        self.app.processEvents()

    def tearDown(self):
        self.window.close()
        self.window.deleteLater()
        self.app.processEvents()
        self.temp_dir.cleanup()

    def tab_ids(self):
        return [
            self.window._tab_id(self.window.tabs.widget(index))
            for index in range(self.window.tabs.count())
        ]

    def test_web_tabs_and_sidebar_stay_in_sync(self):
        self.assertEqual(self.window.tabs.count(), 1)
        self.assertEqual(self.window.sidebar.ordered_tab_ids(), self.tab_ids())
        self.assertTrue(self.window.tabs.tabBar().isHidden())

        second = self.window.adicionar_aba(QUrl("about:blank"), "Segunda")
        self.assertIsInstance(second, QWebEngineView)
        self.assertIsInstance(second.page(), CustomPage)
        self.assertEqual(self.window.sidebar.ordered_tab_ids(), self.tab_ids())

        first_id, second_id = self.tab_ids()
        self.window.sidebar.select_tab(first_id)
        self.window.sidebar.tab_list.setCurrentRow(1)
        self.assertEqual(self.window._tab_id(self.window.browser_atual()), second_id)

        third = self.window.adicionar_aba(QUrl("about:blank"), "Terceira")
        current_id = self.window._tab_id(third)
        reordered = list(reversed(self.tab_ids()))
        self.window._reordenar_abas(reordered)
        self.assertEqual(self.tab_ids(), reordered)
        self.assertEqual(self.window.sidebar.ordered_tab_ids(), reordered)
        self.assertEqual(self.window._tab_id(self.window.browser_atual()), current_id)

        second_index = self.window.tabs.indexOf(second)
        self.window.fechar_aba(second_index)
        self.assertEqual(self.window.tabs.indexOf(second), -1)
        self.assertEqual(self.window.sidebar.ordered_tab_ids(), self.tab_ids())

    def test_internal_pages_are_unique(self):
        self.window.exibir_historico()
        self.window.exibir_historico()
        self.window.exibir_favoritos()
        self.window.exibir_favoritos()

        history_pages = 0
        favorites_pages = 0
        for index in range(self.window.tabs.count()):
            widget = self.window.tabs.widget(index)
            history_pages += isinstance(widget, HistoricoWidget)
            favorites_pages += isinstance(widget, FavoritosWidget)

        self.assertEqual(history_pages, 1)
        self.assertEqual(favorites_pages, 1)
        self.assertEqual(self.window.sidebar.ordered_tab_ids(), self.tab_ids())


if __name__ == "__main__":
    unittest.main()
