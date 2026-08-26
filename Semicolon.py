import sys
import os
import json
from datetime import datetime

from PySide6.QtCore import QUrl, QUrlQuery, QByteArray, Qt
from PySide6.QtGui import QAction, QIcon, QPixmap, QPainter
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (QApplication, QMainWindow, QToolBar, 
                               QLineEdit, QTabWidget, QWidget, QVBoxLayout,
                               QHBoxLayout, QListWidget, QListWidgetItem, 
                               QLabel, QPushButton, QMessageBox, QStyle,
                               QToolButton)
from PySide6.QtWebEngineCore import QWebEngineProfile, QWebEngineSettings, QWebEnginePage
from PySide6.QtWebEngineWidgets import QWebEngineView

# --- SVGs Oficiais do Google Chrome (Material Design) ---
SVG_VOLTAR = """
<svg xmlns="http://www.w3.org/2000/svg" height="24" viewBox="0 0 24 24" width="24" fill="#E8EAED">
    <path d="M0 0h24v24H0z" fill="none"/>
    <path d="M20 11H7.83l5.59-5.59L12 4l-8 8 8 8 1.41-1.41L7.83 13H20v-2z"/>
</svg>
"""

SVG_AVANCAR = """
<svg xmlns="http://www.w3.org/2000/svg" height="24" viewBox="0 0 24 24" width="24" fill="#E8EAED">
    <path d="M0 0h24v24H0z" fill="none"/>
    <path d="M12 4l-1.41 1.41L16.17 11H4v2h12.17l-5.58 5.59L12 20l8-8z"/>
</svg>
"""

SVG_RECARREGAR = """
<svg xmlns="http://www.w3.org/2000/svg" height="24" viewBox="0 0 24 24" width="24" fill="#E8EAED">
    <path d="M0 0h24v24H0z" fill="none"/>
    <path d="M17.65 6.35C16.2 4.9 14.21 4 12 4c-4.42 0-7.99 3.58-7.99 8s3.57 8 7.99 8c3.73 0 6.84-2.55 7.73-6h-2.08c-.82 2.33-3.04 4-5.65 4-3.31 0-6-2.69-6-6s2.69-6 6-6c1.66 0 3.14.69 4.22 1.78L13 11h7V4l-2.35 2.35z"/>
</svg>
"""

SVG_PLUS = """
<svg xmlns="http://www.w3.org/2000/svg" height="24" viewBox="0 0 24 24" width="24" fill="#E8EAED">
    <path d="M0 0h24v24H0z" fill="none"/>
    <path d="M19 13h-6v6h-2v-6H5v-2h6V5h2v6h6v2z"/>
</svg>
"""

SVG_HISTORICO = """
<svg xmlns="http://www.w3.org/2000/svg" height="24" viewBox="0 0 24 24" width="24" fill="#E8EAED">
    <path d="M0 0h24v24H0z" fill="none"/>
    <path d="M13 3a9 9 0 0 0-9 9H1l3.89 3.89.07.14L9 12H6c0-3.87 3.13-7 7-7s7 3.13 7 7-3.13 7-7 7c-1.93 0-3.68-.79-4.94-2.06l-1.42 1.42A8.954 8.954 0 0 0 13 21a9 9 0 0 0 0-18zm-1 5v5l4.28 2.54.72-1.21-3.5-2.08V8H12z"/>
</svg>
"""

SVG_ESTRELA_VAZIA = """
<svg xmlns="http://www.w3.org/2000/svg" height="24" viewBox="0 0 24 24" width="24" fill="#E8EAED">
    <path d="M0 0h24v24H0z" fill="none"/>
    <path d="M22 9.24l-7.19-.62L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21 12 17.27 18.18 21l-1.63-7.03L22 9.24zM12 15.4l-3.76 2.27 1-4.28-3.32-2.88 4.38-.38L12 6.1l1.71 4.04 4.38.38-3.32 2.88 1 4.28L12 15.4z"/>
</svg>
"""

SVG_ESTRELA_CHEIA = """
<svg xmlns="http://www.w3.org/2000/svg" height="24" viewBox="0 0 24 24" width="24" fill="#FFC107">
    <path d="M0 0h24v24H0z" fill="none"/>
    <path d="M12 17.27L18.18 21l-1.64-7.03L22 9.24l-7.19-.61L12 2 9.19 8.63 2 9.24l5.46 4.73L5.82 21z"/>
</svg>
"""

def criar_icone_svg(svg_code, width=24, height=24):
    renderer = QSvgRenderer(QByteArray(svg_code.encode('utf-8')))
    pixmap = QPixmap(width, height)
    pixmap.fill(Qt.GlobalColor.transparent)
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


# --- Aba de Favoritos ---
class FavoritosWidget(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

        layout = QVBoxLayout(self)

        info_label = QLabel("Marque as caixas para remover ou dê um duplo clique para abrir:")
        layout.addWidget(info_label)

        self.lista = QListWidget()
        layout.addWidget(self.lista)

        botoes_layout = QHBoxLayout()

        self.btn_apagar_item = QPushButton("Remover Selecionados")
        self.btn_apagar_item.clicked.connect(self.apagar_itens_marcados)
        botoes_layout.addWidget(self.btn_apagar_item)

        layout.addLayout(botoes_layout)

        self.carregar_lista()
        self.lista.itemDoubleClicked.connect(self.abrir_item)

    def carregar_lista(self):
        self.lista.clear()
        for item_data in self.main_window.favoritos:
            texto = f"{item_data.get('title', 'Sem Título')}\n{item_data.get('url', '')}"
            list_item = QListWidgetItem(texto)
            list_item.setFlags(list_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            list_item.setCheckState(Qt.CheckState.Unchecked)
            list_item.setData(Qt.ItemDataRole.UserRole, item_data.get('url'))
            self.lista.addItem(list_item)

    def abrir_item(self, item):
        url = item.data(Qt.ItemDataRole.UserRole)
        if url:
            self.main_window.adicionar_aba(QUrl(url))

    def apagar_itens_marcados(self):
        indices_para_remover = []
        for i in range(self.lista.count()):
            item = self.lista.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                indices_para_remover.append(i)

        if indices_para_remover:
            for row in reversed(indices_para_remover):
                self.lista.takeItem(row)
                self.main_window.favoritos.pop(row)
            self.main_window.salvar_favoritos()
            self.main_window.atualizar_estado_favorito_atual()


# --- Aba de Histórico ---
class HistoricoWidget(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window

        layout = QVBoxLayout(self)

        info_label = QLabel("Marque as caixas dos sites para remover ou dê um duplo clique para abrir:")
        layout.addWidget(info_label)

        self.lista = QListWidget()
        layout.addWidget(self.lista)

        botoes_layout = QHBoxLayout()

        self.btn_apagar_item = QPushButton("Apagar Selecionados")
        self.btn_apagar_item.clicked.connect(self.apagar_itens_marcados)
        botoes_layout.addWidget(self.btn_apagar_item)

        self.btn_limpar_tudo = QPushButton("Limpar Todo o Histórico")
        self.btn_limpar_tudo.clicked.connect(self.limpar_todo_historico)
        botoes_layout.addWidget(self.btn_limpar_tudo)

        layout.addLayout(botoes_layout)

        self.carregar_lista()
        self.lista.itemDoubleClicked.connect(self.abrir_item)

    def carregar_lista(self):
        self.lista.clear()
        for item_data in self.main_window.historico:
            texto = f"[{item_data.get('data', '')}] {item_data.get('title', 'Sem Título')}\n{item_data.get('url', '')}"
            list_item = QListWidgetItem(texto)
            list_item.setFlags(list_item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            list_item.setCheckState(Qt.CheckState.Unchecked)
            list_item.setData(Qt.ItemDataRole.UserRole, item_data.get('url'))
            self.lista.addItem(list_item)

    def abrir_item(self, item):
        url = item.data(Qt.ItemDataRole.UserRole)
        if url:
            self.main_window.adicionar_aba(QUrl(url))

    def apagar_itens_marcados(self):
        indices_para_remover = []
        for i in range(self.lista.count()):
            item = self.lista.item(i)
            if item.checkState() == Qt.CheckState.Checked:
                indices_para_remover.append(i)

        if indices_para_remover:
            for row in reversed(indices_para_remover):
                self.lista.takeItem(row)
                self.main_window.historico.pop(row)
            self.main_window.salvar_historico()

    def limpar_todo_historico(self):
        if self.main_window.historico:
            resposta = QMessageBox.question(
                self, 
                "Confirmar Exclusão", 
                "Tem certeza de que deseja apagar todo o histórico?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )
            if resposta == QMessageBox.StandardButton.Yes:
                self.main_window.historico.clear()
                self.lista.clear()
                self.main_window.salvar_historico()


# --- Página Personalizada ---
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


# --- Janela Principal ---
class Semicolon(QMainWindow):
    def __init__(self):
        super().__init__()
        
        self.resize(1280, 720)
        self.setMinimumSize(800, 600)
        
        storage_path = os.path.join(os.path.expanduser("~"), ".semicolon_browser")
        self.historico_file = os.path.join(storage_path, "historico.json")
        self.favoritos_file = os.path.join(storage_path, "favoritos.json")
        
        self.profile = QWebEngineProfile("SemicolonProfile", self)
        self.profile.setPersistentStoragePath(storage_path)
        self.profile.setCachePath(storage_path)

        settings = self.profile.settings()
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.WebGLEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.Accelerated2dCanvasEnabled, True)
        settings.setAttribute(QWebEngineSettings.WebAttribute.FullScreenSupportEnabled, True)

        self.historico = self.carregar_historico()
        self.favoritos = self.carregar_favoritos()

        # Configuração das Abas
        self.tabs = QTabWidget()
        self.tabs.setDocumentMode(True)
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.tabCloseRequested.connect(self.fechar_aba)
        self.tabs.currentChanged.connect(self.aba_mudou)
        self.tabs.tabBarDoubleClicked.connect(self.tab_duplo_clique)

        # Container para botões do canto superior direito das abas
        corner_widget = QWidget()
        corner_layout = QHBoxLayout(corner_widget)
        corner_layout.setContentsMargins(0, 0, 0, 0)
        corner_layout.setSpacing(2)

        style_btn_aba = """
            QToolButton {
                background-color: transparent;
                border: none;
                border-radius: 14px;
                width: 28px;
                height: 28px;
                margin: 2px 2px;
            }
            QToolButton:hover {
                background-color: rgba(255, 255, 255, 0.15);
            }
            QToolButton:pressed {
                background-color: rgba(255, 255, 255, 0.25);
            }
        """

        btn_favoritos_corner = QToolButton(self)
        btn_favoritos_corner.setIcon(criar_icone_svg(SVG_ESTRELA_CHEIA))
        btn_favoritos_corner.setToolTip('Ver Favoritos')
        btn_favoritos_corner.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_favoritos_corner.clicked.connect(self.exibir_favoritos)
        btn_favoritos_corner.setStyleSheet(style_btn_aba)
        corner_layout.addWidget(btn_favoritos_corner)

        btn_nova_aba_corner = QToolButton(self)
        btn_nova_aba_corner.setIcon(criar_icone_svg(SVG_PLUS))
        btn_nova_aba_corner.setToolTip('Nova Aba')
        btn_nova_aba_corner.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_nova_aba_corner.clicked.connect(lambda: self.adicionar_aba())
        btn_nova_aba_corner.setStyleSheet(style_btn_aba)
        corner_layout.addWidget(btn_nova_aba_corner)

        self.tabs.setCornerWidget(corner_widget, Qt.Corner.TopRightCorner)
        self.setCentralWidget(self.tabs)

        # Barra de Navegação
        self.navbar = QToolBar()
        self.addToolBar(self.navbar)

        self.navbar.setStyleSheet("""
            QToolBar {
                background-color: #282828;
                border: none;
                padding: 4px 8px;
                spacing: 6px;
            }
            QToolButton {
                background-color: transparent;
                border-radius: 17px;
                width: 34px;
                height: 34px;
                padding: 3px;
            }
            QToolButton:hover {
                background-color: rgba(255, 255, 255, 0.12);
            }
            QToolButton:pressed {
                background-color: rgba(255, 255, 255, 0.20);
            }
            QLineEdit {
                background-color: #202124;
                color: #e8eaed;
                border: 1px solid #3c4043;
                border-radius: 16px;
                padding: 6px 16px;
                font-size: 13px;
                selection-background-color: #5f6368;
            }
            QLineEdit:focus {
                border: 1px solid #8ab4f8;
                background-color: #292a2d;
            }
        """)

        # Botões do Lado Esquerdo
        btn_voltar = QAction(criar_icone_svg(SVG_VOLTAR), '', self)
        btn_voltar.setToolTip('Voltar')
        btn_voltar.triggered.connect(self.voltar_pagina)
        self.navbar.addAction(btn_voltar)

        btn_avancar = QAction(criar_icone_svg(SVG_AVANCAR), '', self)
        btn_avancar.setToolTip('Avançar')
        btn_avancar.triggered.connect(self.avancar_pagina)
        self.navbar.addAction(btn_avancar)

        btn_recarregar = QAction(criar_icone_svg(SVG_RECARREGAR), '', self)
        btn_recarregar.setToolTip('Recarregar')
        btn_recarregar.triggered.connect(self.recarregar_pagina)
        self.navbar.addAction(btn_recarregar)

        # Barra de Endereços com Botão de Favoritar Interno
        self.barra_url = QLineEdit()
        self.barra_url.setPlaceholderText("Pesquise no Google ou digite uma URL...")
        self.barra_url.returnPressed.connect(self.navegar_para_url)

        self.btn_add_favorito = QAction(self)
        self.btn_add_favorito.triggered.connect(self.alternar_favorito_atual)
        self.barra_url.addAction(self.btn_add_favorito, QLineEdit.ActionPosition.TrailingPosition)

        self.navbar.addWidget(self.barra_url)

        # Botão do Lado Direito (Histórico)
        btn_historico = QAction(criar_icone_svg(SVG_HISTORICO), '', self)
        btn_historico.setToolTip('Histórico de Navegação')
        btn_historico.triggered.connect(self.exibir_historico)
        self.navbar.addAction(btn_historico)

        self.adicionar_aba(QUrl('https://www.google.com'), 'Página Inicial')
        self.showMaximized()

    # --- Suporte a Tela Cheia (HTML5 Video / WebEngine) ---
    def alternar_tela_cheia(self, request):
        request.accept()
        if request.toggleOn():
            self.navbar.hide()
            self.tabs.tabBar().hide()
            self.showFullScreen()
        else:
            self.navbar.show()
            self.tabs.tabBar().show()
            self.showMaximized()

    # --- Persistência de Dados ---
    def carregar_historico(self):
        if os.path.exists(self.historico_file):
            try:
                with open(self.historico_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def salvar_historico(self):
        try:
            with open(self.historico_file, "w", encoding="utf-8") as f:
                json.dump(self.historico, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("Erro ao salvar histórico:", e)

    def carregar_favoritos(self):
        if os.path.exists(self.favoritos_file):
            try:
                with open(self.favoritos_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def salvar_favoritos(self):
        try:
            with open(self.favoritos_file, "w", encoding="utf-8") as f:
                json.dump(self.favoritos, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("Erro ao salvar favoritos:", e)

    # --- Gestão de Favoritos ---
    def alternar_favorito_atual(self):
        browser = self.browser_atual()
        if not isinstance(browser, QWebEngineView):
            return

        url = browser.url().toString()
        title = browser.title().strip() or url

        if not url or url == "about:blank":
            return

        index = next((i for i, item in enumerate(self.favoritos) if item["url"] == url), -1)

        if index != -1:
            self.favoritos.pop(index)
        else:
            self.favoritos.append({"title": title, "url": url})

        self.salvar_favoritos()
        self.atualizar_estado_favorito_atual()

    def atualizar_estado_favorito_atual(self):
        browser = self.browser_atual()
        if isinstance(browser, QWebEngineView):
            url = browser.url().toString()
            is_fav = any(item["url"] == url for item in self.favoritos)
            if is_fav:
                self.btn_add_favorito.setIcon(criar_icone_svg(SVG_ESTRELA_CHEIA))
                self.btn_add_favorito.setToolTip("Remover dos Favoritos")
            else:
                self.btn_add_favorito.setIcon(criar_icone_svg(SVG_ESTRELA_VAZIA))
                self.btn_add_favorito.setToolTip("Favoritar esta página")

    def exibir_favoritos(self):
        for i in range(self.tabs.count()):
            widget = self.tabs.widget(i)
            if isinstance(widget, FavoritosWidget):
                widget.carregar_lista()
                self.tabs.setCurrentIndex(i)
                return

        favoritos_tab = FavoritosWidget(self)
        i = self.tabs.addTab(favoritos_tab, "Favoritos")
        self.tabs.setTabIcon(i, criar_icone_svg(SVG_ESTRELA_CHEIA))
        self.tabs.setCurrentIndex(i)

    def registrar_historico(self, browser):
        url = browser.url().toString()
        if not url or url == "about:blank":
            return

        title = browser.title().strip() or url

        if self.historico and self.historico[0]["url"] == url:
            self.historico[0]["title"] = title
        else:
            self.historico.insert(0, {
                "title": title,
                "url": url,
                "data": datetime.now().strftime("%d/%m/%Y %H:%M")
            })
            self.historico = self.historico[:500]

        self.salvar_historico()

    def exibir_historico(self):
        for i in range(self.tabs.count()):
            widget = self.tabs.widget(i)
            if isinstance(widget, HistoricoWidget):
                widget.carregar_lista()
                self.tabs.setCurrentIndex(i)
                return

        historico_tab = HistoricoWidget(self)
        i = self.tabs.addTab(historico_tab, "Histórico")
        self.tabs.setTabIcon(i, criar_icone_svg(SVG_HISTORICO))
        self.tabs.setCurrentIndex(i)

    # --- Navegação ---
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
        elif isinstance(browser, HistoricoWidget):
            browser.carregar_lista()
        elif isinstance(browser, FavoritosWidget):
            browser.carregar_lista()

    def adicionar_aba(self, qurl=None, label="Nova Aba"):
        if qurl is None:
            qurl = QUrl('https://www.google.com')

        browser = QWebEngineView()
        page = CustomPage(self.profile, self, browser)
        browser.setPage(page)
        browser.setUrl(qurl)

        i = self.tabs.addTab(browser, label)
        self.tabs.setCurrentIndex(i)

        browser.urlChanged.connect(lambda url, b=browser: self.atualizar_url(url, b))
        browser.titleChanged.connect(lambda title, b=browser: self.atualizar_titulo(title, b))
        browser.iconChanged.connect(lambda icon, b=browser: self.atualizar_icone(icon, b))
        
        return browser

    def tab_duplo_clique(self, index):
        if index == -1:
            self.adicionar_aba()

    def aba_mudou(self, index):
        if index != -1:
            widget = self.tabs.widget(index)
            if isinstance(widget, QWebEngineView):
                self.barra_url.setText(widget.url().toString())
            elif isinstance(widget, HistoricoWidget):
                self.barra_url.setText("semicolon://historico")
            elif isinstance(widget, FavoritosWidget):
                self.barra_url.setText("semicolon://favoritos")
            self.atualizar_estado_favorito_atual()

    def fechar_aba(self, index):
        if self.tabs.count() < 2:
            self.close()
            return
        self.tabs.removeTab(index)

    def navegar_para_url(self):
        texto = self.barra_url.text().strip()
        if not texto:
            return

        if "." in texto and " " not in texto:
            if not texto.startswith('https://') and not texto.startswith('http://'):
                target_url = 'https://' + texto
            else:
                target_url = texto
        else:
            url_obj = QUrl('https://www.google.com/search')
            query = QUrlQuery()
            query.addQueryItem('q', texto)
            url_obj.setQuery(query)
            target_url = url_obj.toString()

        browser = self.browser_atual()
        if isinstance(browser, QWebEngineView):
            browser.setUrl(QUrl(target_url))
        else:
            self.adicionar_aba(QUrl(target_url))

    def atualizar_url(self, q, browser):
        if browser == self.browser_atual():
            self.barra_url.setText(q.toString())
            self.atualizar_estado_favorito_atual()
        self.registrar_historico(browser)

    def atualizar_titulo(self, title, browser):
        i = self.tabs.indexOf(browser)
        if i != -1:
            titulo_limpo = title.strip()
            if len(titulo_limpo) > 15:
                titulo_limpo = titulo_limpo[:15] + "..."
            self.tabs.setTabText(i, titulo_limpo or "Nova Aba")
        self.registrar_historico(browser)

    def atualizar_icone(self, icon, browser):
        i = self.tabs.indexOf(browser)
        if i != -1:
            self.tabs.setTabIcon(i, icon)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    QApplication.setApplicationName('Semicolon')
    janela = Semicolon()
    app.exec()