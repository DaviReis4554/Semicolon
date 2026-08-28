"""Componentes visuais reutilizaveis para o navegador Semicolon.

Este modulo mantem a camada de apresentacao separada da janela principal. Ele
nao cria nem gerencia paginas web; apenas expoe a folha de estilos, a pagina de
nova aba e widgets que comunicam intencoes por sinais Qt.
"""

from __future__ import annotations

from typing import Any

from PySide6.QtCore import QByteArray, QModelIndex, QRect, QSize, Qt, Signal
from PySide6.QtGui import (
    QColor,
    QDropEvent,
    QFontMetrics,
    QIcon,
    QMouseEvent,
    QPainter,
    QPen,
    QPixmap,
)
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtWidgets import (
    QAbstractItemView,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QSizePolicy,
    QStyle,
    QStyledItemDelegate,
    QStyleOptionViewItem,
    QToolButton,
    QVBoxLayout,
    QWidget,
)


_ICON_COLOR = "#CDD2DA"
_ICON_MUTED = "#929AA7"
_ICON_ACCENT = "#9B8AFB"


def _svg_path(path: str, *, color: str = _ICON_COLOR, fill: str = "none") -> str:
    """Cria o invólucro SVG usado pelos ícones lineares da interface."""

    return f"""
    <svg xmlns="http://www.w3.org/2000/svg" width="24" height="24"
         viewBox="0 0 24 24" fill="{fill}" stroke="{color}"
         stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">
      {path}
    </svg>
    """


SVG_VOLTAR = _svg_path('<path d="m15 18-6-6 6-6"/><path d="M9 12h10"/>')
SVG_AVANCAR = _svg_path('<path d="m9 18 6-6-6-6"/><path d="M5 12h10"/>')
SVG_RECARREGAR = _svg_path(
    '<path d="M20 11a8 8 0 1 0-2.34 5.66"/>'
    '<path d="M20 4v7h-7"/>'
)
SVG_PLUS = _svg_path('<path d="M12 5v14M5 12h14"/>')
SVG_HISTORICO = _svg_path(
    '<path d="M3 12a9 9 0 1 0 3-6.71L3 8"/>'
    '<path d="M3 3v5h5M12 7v5l3 2"/>'
)
SVG_ESTRELA_VAZIA = _svg_path(
    '<path d="m12 3 2.75 5.57 6.15.9-4.45 4.33 1.05 6.12L12 17.03l-5.5 2.89 '
    '-1.05-6.12L1 9.47l6.15-.9L12 3Z"/>'
)
SVG_ESTRELA_CHEIA = _svg_path(
    '<path d="m12 3 2.75 5.57 6.15.9-4.45 4.33 1.05 6.12L12 17.03l-5.5 2.89 '
    '-1.05-6.12L1 9.47l6.15-.9L12 3Z"/>',
    color=_ICON_ACCENT,
    fill=_ICON_ACCENT,
)
SVG_RECOLHER = _svg_path('<path d="m14 6-6 6 6 6"/>', color=_ICON_MUTED)
SVG_EXPANDIR = _svg_path('<path d="m10 6 6 6-6 6"/>', color=_ICON_MUTED)
SVG_GLOBO = _svg_path(
    '<circle cx="12" cy="12" r="9"/>'
    '<path d="M3 12h18M12 3a14 14 0 0 1 0 18M12 3a14 14 0 0 0 0 18"/>',
    color=_ICON_MUTED,
)
SVG_PLACEHOLDER = """
<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
  <rect x="4" y="4" width="16" height="16" rx="4" fill="#14171C"
        stroke="#69717E" stroke-width="1.4"/>
</svg>
"""


def criar_icone_svg(svg_code: str, width: int = 24, height: int = 24) -> QIcon:
    """Renderiza um SVG em um ``QIcon`` transparente e independente de arquivo."""

    renderer = QSvgRenderer(QByteArray(svg_code.encode("utf-8")))
    pixmap = QPixmap(width, height)
    pixmap.fill(Qt.GlobalColor.transparent)

    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    return QIcon(pixmap)


SEMICOLON_STYLESHEET = """
QMainWindow,
QWidget {
    background-color: #0D0F12;
    color: #F3F5F7;
    font-family: "Segoe UI", "Inter", sans-serif;
    font-size: 13px;
}

QWidget#SidebarPanel {
    background-color: #14171C;
    border-right: 1px solid #262B33;
}

QWidget#SidebarHeader {
    background-color: transparent;
}

QFrame#BrandPlaceholder {
    background-color: transparent;
    border: 1px solid #69717E;
    border-radius: 6px;
}

QLabel#BrandLabel {
    background-color: transparent;
    color: #F7F8FA;
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 0.3px;
}

QLabel#SidebarSectionLabel {
    background-color: transparent;
    color: #7F8793;
    font-size: 10px;
    font-weight: 600;
    letter-spacing: 1.2px;
    padding: 4px 10px 2px 10px;
}

QToolButton#CollapseButton,
QToolButton#NavigationButton {
    background-color: transparent;
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 6px;
}

QToolButton#CollapseButton:hover,
QToolButton#NavigationButton:hover {
    background-color: #20242B;
    border-color: #2B3039;
}

QToolButton#CollapseButton:pressed,
QToolButton#NavigationButton:pressed {
    background-color: #292E37;
}

QToolButton#NavigationButton:disabled {
    background-color: transparent;
    border-color: transparent;
    color: #626A76;
}

QListWidget#TabList {
    background-color: transparent;
    border: none;
    outline: none;
    padding: 0;
}

QListWidget#TabList::item {
    background-color: transparent;
    border: none;
    padding: 0;
}

QListWidget#TabList::item:selected,
QListWidget#TabList::item:hover {
    background-color: transparent;
}

QListWidget#TabList QScrollBar:vertical {
    width: 7px;
    margin: 3px 1px;
    background: transparent;
}

QListWidget#TabList QScrollBar::handle:vertical {
    min-height: 28px;
    border-radius: 3px;
    background: #343A44;
}

QListWidget#TabList QScrollBar::add-line:vertical,
QListWidget#TabList QScrollBar::sub-line:vertical,
QListWidget#TabList QScrollBar::add-page:vertical,
QListWidget#TabList QScrollBar::sub-page:vertical {
    height: 0;
    background: transparent;
}

QToolButton#SidebarAction {
    min-height: 38px;
    background-color: transparent;
    color: #C9CED6;
    border: 1px solid transparent;
    border-radius: 9px;
    padding: 0 10px;
    text-align: left;
}

QToolButton#SidebarAction:hover {
    background-color: #20242B;
    color: #FFFFFF;
    border-color: #2B3039;
}

QToolButton#SidebarAction:pressed {
    background-color: #292E37;
}

QToolButton#NewTabButton {
    min-height: 40px;
    background-color: #242830;
    color: #F4F5F7;
    border: 1px solid #313742;
    border-radius: 10px;
    padding: 0 10px;
    text-align: left;
}

QToolButton#NewTabButton:hover {
    background-color: #2B3039;
    border-color: #4A5160;
}

QToolButton#NewTabButton:pressed {
    background-color: #323843;
}

QWidget#SidebarFooter {
    background-color: transparent;
    border-top: 1px solid #242931;
}

QWidget#NavigationBar {
    background-color: #101216;
    border-bottom: 1px solid #242931;
}

QLineEdit#AddressBar {
    min-height: 38px;
    background-color: #1A1E24;
    color: #F3F5F7;
    border: 1px solid #303640;
    border-radius: 11px;
    padding: 0 14px;
    selection-background-color: #6557C8;
    selection-color: #FFFFFF;
}

QLineEdit#AddressBar:hover {
    border-color: #444B57;
}

QLineEdit#AddressBar:focus {
    background-color: #1D2128;
    border: 2px solid #8D7DF1;
    padding: 0 13px;
}

QToolTip {
    background-color: #252A32;
    color: #F4F5F7;
    border: 1px solid #3A414C;
    border-radius: 5px;
    padding: 5px 7px;
}
"""


NEW_TAB_HTML = """<!doctype html>
<html lang="pt-BR">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Nova aba</title>
  <style>
    :root {
      color-scheme: dark;
      font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
      background: #0d0f12;
      color: #f3f5f7;
    }
    * { box-sizing: border-box; }
    body {
      min-height: 100vh;
      margin: 0;
      display: grid;
      place-items: center;
      background:
        radial-gradient(circle at 50% 38%, rgba(141, 125, 241, .10), transparent 34%),
        #0d0f12;
    }
    main {
      width: min(640px, calc(100vw - 48px));
      transform: translateY(-5vh);
    }
    .brand {
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 13px;
      margin-bottom: 32px;
      font-size: clamp(26px, 5vw, 38px);
      font-weight: 600;
      letter-spacing: -.02em;
    }
    .brand-placeholder {
      width: 34px;
      height: 34px;
      border: 1px solid #747c89;
      border-radius: 8px;
    }
    form {
      display: flex;
      align-items: center;
      min-height: 52px;
      padding: 0 18px;
      background: #191d23;
      border: 1px solid #303640;
      border-radius: 15px;
    }
    form:focus-within {
      border-color: #8d7df1;
      box-shadow: 0 0 0 3px rgba(141, 125, 241, .13);
    }
    .search-icon {
      width: 17px;
      height: 17px;
      margin-right: 12px;
      border: 1.7px solid #8e96a3;
      border-radius: 50%;
      position: relative;
      flex: 0 0 auto;
    }
    .search-icon::after {
      content: "";
      position: absolute;
      width: 7px;
      height: 1.7px;
      right: -5px;
      bottom: -3px;
      border-radius: 2px;
      background: #8e96a3;
      transform: rotate(45deg);
    }
    input {
      width: 100%;
      border: 0;
      outline: 0;
      background: transparent;
      color: #f3f5f7;
      font: inherit;
      font-size: 15px;
    }
    input::placeholder { color: #858d99; }
  </style>
</head>
<body>
  <main>
    <div class="brand" aria-label="Semicolon">
      <span class="brand-placeholder" aria-hidden="true"></span>
      <span>Semicolon</span>
    </div>
    <form action="https://www.google.com/search" method="get">
      <span class="search-icon" aria-hidden="true"></span>
      <input name="q" type="search" placeholder="Pesquisar na web" aria-label="Pesquisar na web" autofocus>
    </form>
  </main>
</body>
</html>
"""


class _TabItemDelegate(QStyledItemDelegate):
    """Desenha abas compactas sem criar um widget filho para cada linha."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.collapsed = False

    def sizeHint(self, option: QStyleOptionViewItem, index: QModelIndex) -> QSize:
        del option, index
        return QSize(52 if self.collapsed else 220, 42)

    def close_rect(self, item_rect: QRect) -> QRect:
        if self.collapsed:
            return QRect(item_rect.right() - 17, item_rect.top() + 2, 16, 16)
        return QRect(item_rect.right() - 31, item_rect.center().y() - 11, 22, 22)

    def paint(
        self,
        painter: QPainter,
        option: QStyleOptionViewItem,
        index: QModelIndex,
    ) -> None:
        painter.save()
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)

        row_rect = option.rect.adjusted(4, 1, -4, -1)
        selected = bool(option.state & QStyle.StateFlag.State_Selected)
        hovered = bool(option.state & QStyle.StateFlag.State_MouseOver)
        enabled = bool(option.state & QStyle.StateFlag.State_Enabled)

        if selected:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#272C35"))
            painter.drawRoundedRect(row_rect, 9, 9)
            accent_rect = QRect(row_rect.left() + 1, row_rect.center().y() - 11, 3, 22)
            painter.setBrush(QColor("#9B8AFB"))
            painter.drawRoundedRect(accent_rect, 1.5, 1.5)
        elif hovered:
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#1E2229"))
            painter.drawRoundedRect(row_rect, 9, 9)

        icon = index.data(Qt.ItemDataRole.DecorationRole)
        if not isinstance(icon, QIcon) or icon.isNull():
            icon = criar_icone_svg(SVG_GLOBO, 18, 18)

        icon_size = 20
        if self.collapsed:
            icon_rect = QRect(
                row_rect.center().x() - icon_size // 2,
                row_rect.center().y() - icon_size // 2,
                icon_size,
                icon_size,
            )
        else:
            icon_rect = QRect(
                row_rect.left() + 12,
                row_rect.center().y() - icon_size // 2,
                icon_size,
                icon_size,
            )

        icon_mode = QIcon.Mode.Normal if enabled else QIcon.Mode.Disabled
        icon.paint(painter, icon_rect, Qt.AlignmentFlag.AlignCenter, icon_mode)

        show_close = hovered or (selected and not self.collapsed)
        if not self.collapsed:
            close_rect = self.close_rect(row_rect)
            title_rect = QRect(
                icon_rect.right() + 10,
                row_rect.top(),
                max(0, close_rect.left() - icon_rect.right() - 14),
                row_rect.height(),
            )
            title = str(index.data(Qt.ItemDataRole.DisplayRole) or "Nova aba")
            metrics = QFontMetrics(option.font)
            title = metrics.elidedText(title, Qt.TextElideMode.ElideRight, title_rect.width())
            painter.setFont(option.font)
            painter.setPen(QPen(QColor("#F3F5F7" if selected else "#C8CDD5")))
            painter.drawText(
                title_rect,
                Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft,
                title,
            )

        if show_close:
            close_rect = self.close_rect(row_rect)
            if hovered:
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QColor("#343A44"))
                painter.drawRoundedRect(close_rect, 6, 6)

            inset = 6 if not self.collapsed else 4
            cross_rect = close_rect.adjusted(inset, inset, -inset, -inset)
            painter.setPen(QPen(QColor("#D4D8DE"), 1.4))
            painter.drawLine(cross_rect.topLeft(), cross_rect.bottomRight())
            painter.drawLine(cross_rect.topRight(), cross_rect.bottomLeft())

        if option.state & QStyle.StateFlag.State_HasFocus:
            focus_rect = row_rect.adjusted(1, 1, -1, -1)
            painter.setBrush(Qt.BrushStyle.NoBrush)
            painter.setPen(QPen(QColor("#A99BFF"), 1))
            painter.drawRoundedRect(focus_rect, 8, 8)

        painter.restore()


class _TabListWidget(QListWidget):
    closeRequested = Signal(int)
    orderChanged = Signal(list)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._pressed_close_id: int | None = None

    def ordered_ids(self) -> list[int]:
        return [
            int(self.item(row).data(Qt.ItemDataRole.UserRole))
            for row in range(self.count())
        ]

    def _close_target_at(self, position: Any) -> tuple[int, QRect] | None:
        index = self.indexAt(position)
        if not index.isValid():
            return None

        delegate = self.itemDelegate()
        if not isinstance(delegate, _TabItemDelegate):
            return None

        item_rect = self.visualRect(index).adjusted(4, 1, -4, -1)
        close_rect = delegate.close_rect(item_rect)
        if not close_rect.contains(position):
            return None

        tab_id = index.data(Qt.ItemDataRole.UserRole)
        if not isinstance(tab_id, int) or isinstance(tab_id, bool):
            return None
        return tab_id, close_rect

    def mousePressEvent(self, event: QMouseEvent) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            target = self._close_target_at(event.position().toPoint())
            if target is not None:
                self._pressed_close_id = target[0]
                event.accept()
                return
        self._pressed_close_id = None
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event: QMouseEvent) -> None:
        if self._pressed_close_id is not None:
            event.accept()
            return
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event: QMouseEvent) -> None:
        if self._pressed_close_id is not None:
            pressed_id = self._pressed_close_id
            self._pressed_close_id = None
            target = self._close_target_at(event.position().toPoint())
            if target is not None and target[0] == pressed_id:
                self.closeRequested.emit(pressed_id)
            event.accept()
            return
        super().mouseReleaseEvent(event)

    def dropEvent(self, event: QDropEvent) -> None:
        before = self.ordered_ids()
        super().dropEvent(event)
        after = self.ordered_ids()
        if after != before:
            self.orderChanged.emit(after)


class SidebarPanel(QWidget):
    """Sidebar vertical que representa abas sem assumir sua implementação web."""

    tabActivated = Signal(int)
    tabCloseRequested = Signal(int)
    tabOrderChanged = Signal(list)
    newTabRequested = Signal()
    favoritesRequested = Signal()
    historyRequested = Signal()
    collapseChanged = Signal(bool)

    EXPANDED_WIDTH = 248
    COLLAPSED_WIDTH = 64

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("SidebarPanel")
        self._collapsed = False

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(8, 10, 8, 10)
        root_layout.setSpacing(8)

        self.header = QWidget(self)
        self.header.setObjectName("SidebarHeader")
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(4, 0, 2, 0)
        header_layout.setSpacing(10)

        self.brand_placeholder = QFrame(self.header)
        self.brand_placeholder.setObjectName("BrandPlaceholder")
        self.brand_placeholder.setFixedSize(26, 26)
        self.brand_placeholder.setAccessibleName("Placeholder da marca")
        header_layout.addWidget(self.brand_placeholder)

        self.brand_label = QLabel("Semicolon", self.header)
        self.brand_label.setObjectName("BrandLabel")
        header_layout.addWidget(self.brand_label)
        header_layout.addStretch(1)

        self.btn_collapse = QToolButton(self.header)
        self.btn_collapse.setObjectName("CollapseButton")
        self.btn_collapse.setFixedSize(32, 32)
        self.btn_collapse.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_collapse.clicked.connect(self._toggle_collapsed)
        header_layout.addWidget(self.btn_collapse)
        root_layout.addWidget(self.header)

        self.btn_nova_aba = self._create_action_button(
            "Nova aba", SVG_PLUS, "NewTabButton", "Abrir nova aba"
        )
        self.btn_nova_aba.clicked.connect(lambda _checked=False: self.newTabRequested.emit())
        root_layout.addWidget(self.btn_nova_aba)

        self.section_label = QLabel("ABAS", self)
        self.section_label.setObjectName("SidebarSectionLabel")
        root_layout.addWidget(self.section_label)

        self.tab_list = _TabListWidget(self)
        self.tab_list.setObjectName("TabList")
        self.tab_list.setAccessibleName("Abas abertas")
        self.tab_list.setMouseTracking(True)
        self.tab_list.setSpacing(3)
        self.tab_list.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.tab_list.setDragDropMode(QAbstractItemView.DragDropMode.InternalMove)
        self.tab_list.setDefaultDropAction(Qt.DropAction.MoveAction)
        self.tab_list.setDragEnabled(True)
        self.tab_list.setAcceptDrops(True)
        self.tab_list.setDropIndicatorShown(True)
        self.tab_list.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        self._tab_delegate = _TabItemDelegate(self.tab_list)
        self.tab_list.setItemDelegate(self._tab_delegate)
        self.tab_list.currentItemChanged.connect(self._current_item_changed)
        self.tab_list.closeRequested.connect(self.tabCloseRequested)
        self.tab_list.orderChanged.connect(self.tabOrderChanged)
        root_layout.addWidget(self.tab_list, 1)

        self.footer = QWidget(self)
        self.footer.setObjectName("SidebarFooter")
        footer_layout = QVBoxLayout(self.footer)
        footer_layout.setContentsMargins(0, 8, 0, 0)
        footer_layout.setSpacing(3)

        self.btn_favoritos = self._create_action_button(
            "Favoritos", SVG_ESTRELA_CHEIA, "SidebarAction", "Abrir favoritos"
        )
        self.btn_favoritos.clicked.connect(lambda _checked=False: self.favoritesRequested.emit())
        footer_layout.addWidget(self.btn_favoritos)

        self.btn_historico = self._create_action_button(
            "Histórico", SVG_HISTORICO, "SidebarAction", "Abrir histórico"
        )
        self.btn_historico.clicked.connect(lambda _checked=False: self.historyRequested.emit())
        footer_layout.addWidget(self.btn_historico)
        root_layout.addWidget(self.footer)

        self._apply_collapsed_state()

    def _create_action_button(
        self,
        text: str,
        svg: str,
        object_name: str,
        tooltip: str,
    ) -> QToolButton:
        button = QToolButton(self)
        button.setObjectName(object_name)
        button.setText(text)
        button.setIcon(criar_icone_svg(svg, 20, 20))
        button.setIconSize(QSize(20, 20))
        button.setToolTip(tooltip)
        button.setAccessibleName(text)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        button.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        return button

    @staticmethod
    def _validate_tab_id(value: object) -> int:
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("Cada aba deve possuir um 'id' inteiro estável.")
        return value

    def set_tabs(self, tabs: list[dict[str, Any]], current_id: int | None) -> None:
        """Substitui a lista visual mantendo os IDs recebidos em ``Qt.UserRole``."""

        seen_ids: set[int] = set()
        signals_were_blocked = self.tab_list.blockSignals(True)
        try:
            self.tab_list.clear()
            current_item: QListWidgetItem | None = None

            for tab in tabs:
                if "id" not in tab:
                    raise KeyError("Cada aba deve informar a chave 'id'.")

                tab_id = self._validate_tab_id(tab["id"])
                if tab_id in seen_ids:
                    raise ValueError(f"ID de aba duplicado: {tab_id}")
                seen_ids.add(tab_id)

                title = str(tab.get("title") or "Nova aba")
                item = QListWidgetItem(title)
                item.setData(Qt.ItemDataRole.UserRole, tab_id)

                icon = tab.get("icon")
                if isinstance(icon, QIcon) and not icon.isNull():
                    item.setIcon(icon)
                else:
                    item.setIcon(criar_icone_svg(SVG_GLOBO, 18, 18))

                url = str(tab.get("subtitle") or tab.get("url") or "").strip()
                item.setToolTip(f"{title}\n{url}" if url else title)
                item.setFlags(
                    item.flags()
                    | Qt.ItemFlag.ItemIsDragEnabled
                    | Qt.ItemFlag.ItemIsDropEnabled
                )
                self.tab_list.addItem(item)

                if tab_id == current_id:
                    current_item = item

            self.tab_list.setCurrentItem(current_item)
        finally:
            self.tab_list.blockSignals(signals_were_blocked)

        self.tab_list.viewport().update()

    def select_tab(self, tab_id: int) -> bool:
        """Seleciona uma aba por ID sem reenviar ``tabActivated``."""

        tab_id = self._validate_tab_id(tab_id)
        for row in range(self.tab_list.count()):
            item = self.tab_list.item(row)
            if item.data(Qt.ItemDataRole.UserRole) == tab_id:
                signals_were_blocked = self.tab_list.blockSignals(True)
                try:
                    self.tab_list.setCurrentItem(item)
                    self.tab_list.scrollToItem(
                        item, QAbstractItemView.ScrollHint.EnsureVisible
                    )
                finally:
                    self.tab_list.blockSignals(signals_were_blocked)
                self.tab_list.viewport().update()
                return True
        return False

    def set_collapsed(self, collapsed: bool) -> None:
        """Alterna entre sidebar completa e trilho compacto de favicons."""

        collapsed = bool(collapsed)
        if collapsed == self._collapsed:
            return
        self._collapsed = collapsed
        self._apply_collapsed_state()
        self.collapseChanged.emit(collapsed)

    def is_collapsed(self) -> bool:
        return self._collapsed

    def ordered_tab_ids(self) -> list[int]:
        return self.tab_list.ordered_ids()

    def _toggle_collapsed(self) -> None:
        self.set_collapsed(not self._collapsed)

    def _apply_collapsed_state(self) -> None:
        width = self.COLLAPSED_WIDTH if self._collapsed else self.EXPANDED_WIDTH
        self.setFixedWidth(width)

        self.brand_label.setVisible(not self._collapsed)
        self.section_label.setVisible(not self._collapsed)
        self._tab_delegate.collapsed = self._collapsed

        button_style = (
            Qt.ToolButtonStyle.ToolButtonIconOnly
            if self._collapsed
            else Qt.ToolButtonStyle.ToolButtonTextBesideIcon
        )
        for button in (self.btn_nova_aba, self.btn_favoritos, self.btn_historico):
            button.setToolButtonStyle(button_style)

        collapse_svg = SVG_EXPANDIR if self._collapsed else SVG_RECOLHER
        self.btn_collapse.setIcon(criar_icone_svg(collapse_svg, 18, 18))
        self.btn_collapse.setToolTip(
            "Expandir barra lateral" if self._collapsed else "Recolher barra lateral"
        )
        self.btn_collapse.setAccessibleName(self.btn_collapse.toolTip())
        self.tab_list.viewport().update()

    def _current_item_changed(
        self,
        current: QListWidgetItem | None,
        previous: QListWidgetItem | None,
    ) -> None:
        del previous
        if current is None:
            return
        tab_id = current.data(Qt.ItemDataRole.UserRole)
        if isinstance(tab_id, int) and not isinstance(tab_id, bool):
            self.tabActivated.emit(tab_id)


class NavigationBar(QWidget):
    """Barra de navegação com controles públicos para ligação pela janela principal."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("NavigationBar")
        self.setFixedHeight(58)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(10, 8, 12, 8)
        layout.setSpacing(5)

        self.btn_voltar = self._create_nav_button(SVG_VOLTAR, "Voltar")
        self.btn_avancar = self._create_nav_button(SVG_AVANCAR, "Avançar")
        self.btn_recarregar = self._create_nav_button(SVG_RECARREGAR, "Recarregar")

        layout.addWidget(self.btn_voltar)
        layout.addWidget(self.btn_avancar)
        layout.addWidget(self.btn_recarregar)
        layout.addSpacing(4)

        self.barra_url = QLineEdit(self)
        self.barra_url.setObjectName("AddressBar")
        self.barra_url.setPlaceholderText("Pesquisar ou digitar um endereço")
        self.barra_url.setAccessibleName("Barra de endereço")
        self.barra_url.setClearButtonEnabled(True)
        self.barra_url.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        layout.addWidget(self.barra_url, 1)
        layout.addSpacing(4)

        self.btn_add_favorito = self._create_nav_button(
            SVG_ESTRELA_VAZIA, "Adicionar aos favoritos"
        )
        self.btn_historico = self._create_nav_button(SVG_HISTORICO, "Abrir histórico")
        layout.addWidget(self.btn_add_favorito)
        layout.addWidget(self.btn_historico)

    def _create_nav_button(self, svg: str, tooltip: str) -> QToolButton:
        button = QToolButton(self)
        button.setObjectName("NavigationButton")
        button.setIcon(criar_icone_svg(svg, 20, 20))
        button.setIconSize(QSize(20, 20))
        button.setFixedSize(38, 38)
        button.setToolTip(tooltip)
        button.setAccessibleName(tooltip)
        button.setCursor(Qt.CursorShape.PointingHandCursor)
        return button


__all__ = [
    "SEMICOLON_STYLESHEET",
    "NEW_TAB_HTML",
    "criar_icone_svg",
    "SVG_VOLTAR",
    "SVG_AVANCAR",
    "SVG_RECARREGAR",
    "SVG_PLUS",
    "SVG_HISTORICO",
    "SVG_ESTRELA_VAZIA",
    "SVG_ESTRELA_CHEIA",
    "SVG_RECOLHER",
    "SVG_EXPANDIR",
    "SVG_GLOBO",
    "SVG_PLACEHOLDER",
    "SidebarPanel",
    "NavigationBar",
]
