"""Integrações opcionais com o chrome nativo da janela."""

from __future__ import annotations

import ctypes
import sys


def _hex_para_colorref(hex_color: str) -> int:
    """Converte ``#RRGGBB`` para o COLORREF BGR esperado pelo Windows."""

    value = hex_color.lstrip("#")
    if len(value) != 6:
        raise ValueError("A cor deve usar o formato #RRGGBB.")
    red, green, blue = (int(value[index : index + 2], 16) for index in (0, 2, 4))
    return red | (green << 8) | (blue << 16)


def aplicar_tema_barra_titulo(window, dwm_set_window_attribute=None) -> bool:
    """Aplica o tema Semicolon ao chrome nativo, mantendo os controles do SO."""

    if sys.platform != "win32":
        return False

    try:
        setter = dwm_set_window_attribute
        if setter is None:
            setter = ctypes.windll.dwmapi.DwmSetWindowAttribute

        hwnd = ctypes.c_void_p(int(window.winId()))

        def set_attribute(attribute: int, value) -> bool:
            return (
                setter(
                    hwnd,
                    attribute,
                    ctypes.byref(value),
                    ctypes.sizeof(value),
                )
                == 0
            )

        dark_mode = ctypes.c_int(1)
        dark_mode_applied = set_attribute(20, dark_mode)
        if not dark_mode_applied:
            dark_mode_applied = set_attribute(19, dark_mode)

        caption = ctypes.c_uint32(_hex_para_colorref("#0D0F12"))
        text = ctypes.c_uint32(_hex_para_colorref("#F3F5F7"))
        border = ctypes.c_uint32(_hex_para_colorref("#262B33"))

        return all(
            (
                dark_mode_applied,
                set_attribute(35, caption),
                set_attribute(36, text),
                set_attribute(34, border),
            )
        )
    except (AttributeError, OSError, TypeError, ValueError):
        return False
