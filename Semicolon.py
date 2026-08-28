import json
import os
import sys
from datetime import datetime

from PySide6.QtCore import QSignalBlocker, Qt, QUrl, QUrlQuery
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QApplication,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)
from PySide6.QtWebEngineCore import (
    QWebEnginePage,
    QWebEngineProfile,
    QWebEngineSettings,
)
from PySide6.QtWebEngineWidgets import QWebEngineView

from native_window import aplicar_tema_barra_titulo
from semicolon_ui import (
    NEW_TAB_HTML,
    NavigationBar,
    SEMICOLON_STYLESHEET,
    SVG_ESTRELA_CHEIA,
    SVG_ESTRELA_VAZIA,
    SVG_HISTORICO,
    SVG_PLACEHOLDER,
    SidebarPanel,
    criar_icone_svg,
)


class FavoritosWidget(QWidget):
    """Página interna que lista os favoritos salvos."""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setObjectName("LibraryPage")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(48, 40, 48, 40)
        layout.setSpacing(14)

        eyebrow = QLabel("BIBLIOTECA")
        eyebrow.setObjectName("PageEyebrow")
        layout.addWidget(eyebrow)

        title = QLabel("Favoritos")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        info_label = QLabel(
            "Abra uma página com duplo clique ou marque os itens que deseja remover."
        )
        info_label.setObjectName("PageDescription")
        layout.addWidget(info_label)

        self.lista = QListWidget()
        self.lista.setObjectName("LibraryList")
        self.lista.setAlternatingRowColors(True)
        layout.addWidget(self.lista, 1)

        botoes_layout = QHBoxLayout()
        botoes_layout.addStretch()
        self.btn_apagar_item = QPushButton("Remover selecionados")
        self.btn_apagar_item.setObjectName("DangerButton")
        self.btn_apagar_item.clicked.connect(self.apagar_itens_marcados)
        botoes_layout.addWidget(self.btn_apagar_item)
        layout.addLayout(botoes_layout)

        self.carregar_lista()
        self.lista.itemDoubleClicked.connect(self.abrir_item)

    def carregar_lista(self):
        self.lista.clear()
        for item_data in self.main_window.favoritos:
            texto = (
                f"{item_data.get('title', 'Sem título')}\n"
                f"{item_data.get('url', '')}"
            )
            list_item = QListWidgetItem(texto)
            list_item.setFlags(list_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            list_item.setCheckState(Qt.CheckState.Unchecked)
            list_item.setData(Qt.ItemDataRole.UserRole, item_data.get("url"))
            self.lista.addItem(list_item)

    def abrir_item(self, item):
        url = item.data(Qt.ItemDataRole.UserRole)
        if url:
            self.main_window.adicionar_aba(QUrl(url))

    def apagar_itens_marcados(self):
        indices_para_remover = []
        for index in range(self.lista.count()):
            item = self.lista.item(index)
            if item.checkState() == Qt.CheckState.Checked:
                indices_para_remover.append(index)

        for row in reversed(indices_para_remover):
            self.lista.takeItem(row)
            self.main_window.favoritos.pop(row)

        if indices_para_remover:
            self.main_window.salvar_favoritos()
            self.main_window.atualizar_estado_favorito_atual()


class HistoricoWidget(QWidget):
    """Página interna que lista o histórico local."""

    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setObjectName("LibraryPage")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(48, 40, 48, 40)
        layout.setSpacing(14)

        eyebrow = QLabel("BIBLIOTECA")
        eyebrow.setObjectName("PageEyebrow")
        layout.addWidget(eyebrow)

        title = QLabel("Histórico")
        title.setObjectName("PageTitle")
        layout.addWidget(title)

        info_label = QLabel(
            "Abra uma página com duplo clique ou marque os itens que deseja apagar."
        )
        info_label.setObjectName("PageDescription")
        layout.addWidget(info_label)

        self.lista = QListWidget()
        self.lista.setObjectName("LibraryList")
        self.lista.setAlternatingRowColors(True)
        layout.addWidget(self.lista, 1)

        botoes_layout = QHBoxLayout()
        botoes_layout.addStretch()

        self.btn_apagar_item = QPushButton("Apagar selecionados")
        self.btn_apagar_item.clicked.connect(self.apagar_itens_marcados)
        botoes_layout.addWidget(self.btn_apagar_item)

        self.btn_limpar_tudo = QPushButton("Limpar histórico")
        self.btn_limpar_tudo.setObjectName("DangerButton")
        self.btn_limpar_tudo.clicked.connect(self.limpar_todo_historico)
        botoes_layout.addWidget(self.btn_limpar_tudo)

        layout.addLayout(botoes_layout)

        self.carregar_lista()
        self.lista.itemDoubleClicked.connect(self.abrir_item)

    def carregar_lista(self):
        self.lista.clear()
        for item_data in self.main_window.historico:
            texto = (
                f"{item_data.get('title', 'Sem título')}\n"
                f"{item_data.get('url', '')}  ·  {item_data.get('data', '')}"
            )
            list_item = QListWidgetItem(texto)
            list_item.setFlags(list_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            list_item.setCheckState(Qt.CheckState.Unchecked)
            list_item.setData(Qt.ItemDataRole.UserRole, item_data.get("url"))
            self.lista.addItem(list_item)

    def abrir_item(self, item):
        url = item.data(Qt.ItemDataRole.UserRole)
        if url:
            self.main_window.adicionar_aba(QUrl(url))

    def apagar_itens_marcados(self):
        indices_para_remover = []
        for index in range(self.lista.count()):
            item = self.lista.item(index)
            if item.checkState() == Qt.CheckState.Checked:
                indices_para_remover.append(index)

        for row in reversed(indices_para_remover):
            self.lista.takeItem(row)
            self.main_window.historico.pop(row)

        if indices_para_remover:
            self.main_window.salvar_historico()

    def limpar_todo_historico(self):
        if not self.main_window.historico:
            return

        resposta = QMessageBox.question(
            self,
            "Limpar histórico",
            "Tem certeza de que deseja apagar todo o histórico?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if resposta == QMessageBox.StandardButton.Yes:
            self.main_window.historico.clear()
            self.lista.clear()
            self.main_window.salvar_historico()


class CustomPage(QWebEnginePage):
    def __init__(self, profile, window, parent=None):
        super().__init__(profile, parent)
        self.window = window
        self.permissionRequested.connect(self.gerenciar_permissao)
        self.fullScreenRequested.connect(self.gerenciar_fullscreen)

    def gerenciar_permissao(self, permission):
        permission.grant()

    def gerenciar_fullscreen(self, request):
        self.window.alternar_tela_cheia(request)

    def createWindow(self, _type):
        new_browser = self.window.adicionar_aba()
        return new_browser.page()


class Semicolon(QMainWindow):
    def __init__(self, storage_path=None, show_on_start=True):
        super().__init__()

        self.setWindowTitle("Semicolon")
        self.setWindowIcon(criar_icone_svg(SVG_PLACEHOLDER, 32, 32))
        self.resize(1360, 820)
        self.setMinimumSize(900, 620)
        self.setStyleSheet(SEMICOLON_STYLESHEET)
        self._next_tab_id = 1
        self._sincronizando_abas = False
        self._was_maximized_before_fullscreen = False

        if storage_path is None:
            storage_path = os.path.join(os.path.expanduser("~"), ".semicolon_browser")
        self.historico_file = os.path.join(storage_path, "historico.json")
        self.favoritos_file = os.path.join(storage_path, "favoritos.json")

        self.profile = QWebEngineProfile("SemicolonProfile", self)
        self.profile.setPersistentStoragePath(storage_path)
        self.profile.setCachePath(storage_path)

        settings = self.profile.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, True
        )
        settings.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, True)
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.Accelerated2dCanvasEnabled, True
        )
        settings.setAttribute(
            QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True
        )

        self.historico = self.carregar_historico()
        self.favoritos = self.carregar_favoritos()

        self.tabs = QTabWidget()
        self.tabs.setObjectName("BrowserStack")
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(False)
        self.tabs.setMovable(True)
        self.tabs.tabBar().hide()
        self.tabs.currentChanged.connect(self.aba_mudou)

        self.sidebar = SidebarPanel(self)
        self.navbar = NavigationBar(self)
        self.barra_url = self.navbar.barra_url
        self.btn_add_favorito = self.navbar.btn_add_favorito

        self.sidebar.tabActivated.connect(self._selecionar_aba_lateral)
        self.sidebar.tabCloseRequested.connect(self._fechar_aba_por_id)
        self.sidebar.tabOrderChanged.connect(self._reordenar_abas)
        self.sidebar.newTabRequested.connect(self.adicionar_aba)
        self.sidebar.favoritesRequested.connect(self.exibir_favoritos)
        self.sidebar.historyRequested.connect(self.exibir_historico)

        self.navbar.btn_voltar.clicked.connect(self.voltar_pagina)
        self.navbar.btn_avancar.clicked.connect(self.avancar_pagina)
        self.navbar.btn_recarregar.clicked.connect(self.recarregar_pagina)
        self.navbar.btn_historico.clicked.connect(self.exibir_historico)
        self.navbar.btn_add_favorito.clicked.connect(self.alternar_favorito_atual)
        self.barra_url.returnPressed.connect(self.navegar_para_url)

        central = QWidget()
        central.setObjectName("AppShell")
        shell = QHBoxLayout(central)
        shell.setContentsMargins(0, 0, 0, 0)
        shell.setSpacing(0)
        shell.addWidget(self.sidebar)

        browser_column = QWidget()
        browser_column.setObjectName("BrowserColumn")
        browser_layout = QVBoxLayout(browser_column)
        browser_layout.setContentsMargins(0, 0, 0, 0)
        browser_layout.setSpacing(0)
        browser_layout.addWidget(self.navbar)
        browser_layout.addWidget(self.tabs, 1)
        shell.addWidget(browser_column, 1)
        self.setCentralWidget(central)

        self.adicionar_aba()
        if show_on_start:
            self.showMaximized()
        aplicar_tema_barra_titulo(self)

    def _novo_tab_id(self):
        tab_id = self._next_tab_id
        self._next_tab_id += 1
        return tab_id

    @staticmethod
    def _tab_id(widget):
        return widget.property("semicolon_tab_id") if widget else None

    def _indice_por_tab_id(self, tab_id):
        for index in range(self.tabs.count()):
            if self._tab_id(self.tabs.widget(index)) == tab_id:
                return index
        return -1

    def _adicionar_widget_aba(self, widget, label, icon=None):
        widget.setProperty("semicolon_tab_id", self._novo_tab_id())
        if isinstance(icon, QIcon) and not icon.isNull():
            index = self.tabs.addTab(widget, icon, label)
        else:
            index = self.tabs.addTab(widget, label)
        self.tabs.setCurrentIndex(index)
        self._sincronizar_sidebar()
        return index

    def _descricao_aba(self, widget):
        if isinstance(widget, HistoricoWidget):
            return "Sites visitados"
        if isinstance(widget, FavoritosWidget):
            return "Páginas salvas"
        if isinstance(widget, QWebEngineView):
            url = widget.url()
            if url.scheme() == "semicolon" or not url.toString():
                return "Página inicial"
            return url.host() or url.toDisplayString()
        return ""

    def _sincronizar_sidebar(self):
        tabs = []
        for index in range(self.tabs.count()):
            widget = self.tabs.widget(index)
            tabs.append(
                {
                    "id": self._tab_id(widget),
                    "title": self.tabs.tabText(index) or "Nova aba",
                    "subtitle": self._descricao_aba(widget),
                    "icon": self.tabs.tabIcon(index),
                }
            )

        current_id = self._tab_id(self.tabs.currentWidget())
        blocker = QSignalBlocker(self.sidebar)
        self.sidebar.set_tabs(tabs, current_id)
        del blocker

    def _selecionar_aba_lateral(self, tab_id):
        if self._sincronizando_abas:
            return
        index = self._indice_por_tab_id(tab_id)
        if index != -1:
            self.tabs.setCurrentIndex(index)

    def _reordenar_abas(self, ordered_ids):
        if len(ordered_ids) != self.tabs.count():
            self._sincronizar_sidebar()
            return
        if set(ordered_ids) != {
            self._tab_id(self.tabs.widget(index))
            for index in range(self.tabs.count())
        }:
            self._sincronizar_sidebar()
            return

        current_id = self._tab_id(self.tabs.currentWidget())
        self._sincronizando_abas = True
        blocker = QSignalBlocker(self.tabs)
        try:
            for target_index, tab_id in enumerate(ordered_ids):
                source_index = self._indice_por_tab_id(tab_id)
                if source_index != target_index:
                    self.tabs.tabBar().moveTab(source_index, target_index)
            current_index = self._indice_por_tab_id(current_id)
            if current_index != -1:
                self.tabs.setCurrentIndex(current_index)
        finally:
            del blocker
            self._sincronizando_abas = False

        self._sincronizar_sidebar()
        self.aba_mudou(self.tabs.currentIndex())

    def _fechar_aba_por_id(self, tab_id):
        index = self._indice_por_tab_id(tab_id)
        if index != -1:
            self.fechar_aba(index)

    def alternar_tela_cheia(self, request):
        request.accept()
        if request.toggleOn():
            self._was_maximized_before_fullscreen = self.isMaximized()
            self.navbar.hide()
            self.sidebar.hide()
            self.showFullScreen()
        else:
            self.navbar.show()
            self.sidebar.show()
            self.tabs.tabBar().hide()
            if self._was_maximized_before_fullscreen:
                self.showMaximized()
            else:
                self.showNormal()

    def carregar_historico(self):
        if os.path.exists(self.historico_file):
            try:
                with open(self.historico_file, "r", encoding="utf-8") as file:
                    return json.load(file)
            except (OSError, json.JSONDecodeError):
                return []
        return []

    def salvar_historico(self):
        try:
            os.makedirs(os.path.dirname(self.historico_file), exist_ok=True)
            with open(self.historico_file, "w", encoding="utf-8") as file:
                json.dump(self.historico, file, ensure_ascii=False, indent=2)
        except OSError as error:
            print("Erro ao salvar histórico:", error)

    def carregar_favoritos(self):
        if os.path.exists(self.favoritos_file):
            try:
                with open(self.favoritos_file, "r", encoding="utf-8") as file:
                    return json.load(file)
            except (OSError, json.JSONDecodeError):
                return []
        return []

    def salvar_favoritos(self):
        try:
            os.makedirs(os.path.dirname(self.favoritos_file), exist_ok=True)
            with open(self.favoritos_file, "w", encoding="utf-8") as file:
                json.dump(self.favoritos, file, ensure_ascii=False, indent=2)
        except OSError as error:
            print("Erro ao salvar favoritos:", error)

    def alternar_favorito_atual(self):
        browser = self.browser_atual()
        if not isinstance(browser, QWebEngineView):
            return

        url_obj = browser.url()
        url = url_obj.toString()
        if not url or url_obj.scheme() in {"about", "semicolon"}:
            return

        title = browser.title().strip() or url
        index = next(
            (i for i, item in enumerate(self.favoritos) if item["url"] == url), -1
        )

        if index != -1:
            self.favoritos.pop(index)
        else:
            self.favoritos.append({"title": title, "url": url})

        self.salvar_favoritos()
        self.atualizar_estado_favorito_atual()

    def atualizar_estado_favorito_atual(self):
        browser = self.browser_atual()
        is_favorite = False
        if isinstance(browser, QWebEngineView):
            url = browser.url().toString()
            is_favorite = any(item["url"] == url for item in self.favoritos)

        if is_favorite:
            self.btn_add_favorito.setIcon(criar_icone_svg(SVG_ESTRELA_CHEIA))
            self.btn_add_favorito.setToolTip("Remover dos favoritos")
        else:
            self.btn_add_favorito.setIcon(criar_icone_svg(SVG_ESTRELA_VAZIA))
            self.btn_add_favorito.setToolTip("Favoritar esta página")

    def exibir_favoritos(self):
        for index in range(self.tabs.count()):
            widget = self.tabs.widget(index)
            if isinstance(widget, FavoritosWidget):
                widget.carregar_lista()
                self.tabs.setCurrentIndex(index)
                return

        favoritos_tab = FavoritosWidget(self)
        self._adicionar_widget_aba(
            favoritos_tab,
            "Favoritos",
            criar_icone_svg(SVG_ESTRELA_CHEIA),
        )

    def registrar_historico(self, browser):
        url_obj = browser.url()
        url = url_obj.toString()
        if not url or url_obj.scheme() in {"about", "semicolon"}:
            return

        title = browser.title().strip() or url
        if self.historico and self.historico[0]["url"] == url:
            self.historico[0]["title"] = title
        else:
            self.historico.insert(
                0,
                {
                    "title": title,
                    "url": url,
                    "data": datetime.now().strftime("%d/%m/%Y %H:%M"),
                },
            )
            self.historico = self.historico[:500]
        self.salvar_historico()

    def exibir_historico(self):
        for index in range(self.tabs.count()):
            widget = self.tabs.widget(index)
            if isinstance(widget, HistoricoWidget):
                widget.carregar_lista()
                self.tabs.setCurrentIndex(index)
                return

        historico_tab = HistoricoWidget(self)
        self._adicionar_widget_aba(
            historico_tab,
            "Histórico",
            criar_icone_svg(SVG_HISTORICO),
        )

    def browser_atual(self):
        return self.tabs.currentWidget()

    def voltar_pagina(self):
        browser = self.browser_atual()
        if isinstance(browser, QWebEngineView):
            browser.back()

    def avancar_pagina(self):
        browser = self.browser_atual()
        if isinstance(browser, QWebEngineView):
            browser.forward()

    def recarregar_pagina(self):
        browser = self.browser_atual()
        if isinstance(browser, QWebEngineView):
            browser.reload()
        elif isinstance(browser, (HistoricoWidget, FavoritosWidget)):
            browser.carregar_lista()

    def adicionar_aba(self, qurl=None, label="Nova aba"):
        browser = QWebEngineView()
        page = CustomPage(self.profile, self, browser)
        browser.setPage(page)

        browser.urlChanged.connect(
            lambda url, current_browser=browser: self.atualizar_url(
                url, current_browser
            )
        )
        browser.titleChanged.connect(
            lambda title, current_browser=browser: self.atualizar_titulo(
                title, current_browser
            )
        )
        browser.iconChanged.connect(
            lambda icon, current_browser=browser: self.atualizar_icone(
                icon, current_browser
            )
        )
        browser.loadFinished.connect(
            lambda _ok, current_browser=browser: self._atualizar_estado_navegacao(
                current_browser
            )
        )

        self._adicionar_widget_aba(browser, label)
        if qurl is None:
            browser.setHtml(NEW_TAB_HTML, QUrl("semicolon://newtab"))
        else:
            browser.setUrl(qurl)
        return browser

    def aba_mudou(self, index):
        if index == -1:
            return

        widget = self.tabs.widget(index)
        tab_id = self._tab_id(widget)
        self.sidebar.select_tab(tab_id)

        if isinstance(widget, QWebEngineView):
            url = widget.url()
            self.barra_url.setText(
                "" if url.scheme() == "semicolon" else url.toDisplayString()
            )
        elif isinstance(widget, HistoricoWidget):
            self.barra_url.setText("semicolon://historico")
        elif isinstance(widget, FavoritosWidget):
            self.barra_url.setText("semicolon://favoritos")

        self._atualizar_estado_navegacao(widget)
        self.atualizar_estado_favorito_atual()

    def fechar_aba(self, index):
        if index < 0 or index >= self.tabs.count():
            return
        if self.tabs.count() < 2:
            self.close()
            return

        widget = self.tabs.widget(index)
        self.tabs.removeTab(index)
        self._sincronizar_sidebar()
        if isinstance(widget, QWebEngineView):
            widget.stop()
        widget.deleteLater()

    def navegar_para_url(self):
        texto = self.barra_url.text().strip()
        if not texto:
            return

        if "." in texto and " " not in texto:
            if not texto.startswith(("https://", "http://")):
                target_url = "https://" + texto
            else:
                target_url = texto
        else:
            url_obj = QUrl("https://www.google.com/search")
            query = QUrlQuery()
            query.addQueryItem("q", texto)
            url_obj.setQuery(query)
            target_url = url_obj.toString()

        browser = self.browser_atual()
        if isinstance(browser, QWebEngineView):
            browser.setUrl(QUrl(target_url))
        else:
            self.adicionar_aba(QUrl(target_url))

    def atualizar_url(self, qurl, browser):
        if self.tabs.indexOf(browser) == -1:
            return
        if browser == self.browser_atual():
            self.barra_url.setText(
                "" if qurl.scheme() == "semicolon" else qurl.toDisplayString()
            )
            self.atualizar_estado_favorito_atual()
        self._sincronizar_sidebar()
        self.registrar_historico(browser)

    def atualizar_titulo(self, title, browser):
        index = self.tabs.indexOf(browser)
        if index == -1:
            return
        titulo_limpo = title.strip() or "Nova aba"
        if browser.url().scheme() == "semicolon":
            titulo_limpo = "Nova aba"
        self.tabs.setTabText(index, titulo_limpo)
        self._sincronizar_sidebar()
        self.registrar_historico(browser)

    def atualizar_icone(self, icon, browser):
        index = self.tabs.indexOf(browser)
        if index == -1:
            return
        self.tabs.setTabIcon(index, icon)
        self._sincronizar_sidebar()

    def _atualizar_estado_navegacao(self, browser):
        if browser is not self.browser_atual() or self.tabs.indexOf(browser) == -1:
            return

        is_web = isinstance(browser, QWebEngineView)
        self.navbar.btn_voltar.setEnabled(
            is_web
            and browser.page().action(QWebEnginePage.WebAction.Back).isEnabled()
        )
        self.navbar.btn_avancar.setEnabled(
            is_web
            and browser.page().action(QWebEnginePage.WebAction.Forward).isEnabled()
        )
        self.navbar.btn_recarregar.setEnabled(is_web)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    QApplication.setApplicationName("Semicolon")
    QApplication.setApplicationDisplayName("Semicolon")
    janela = Semicolon()
    sys.exit(app.exec())
