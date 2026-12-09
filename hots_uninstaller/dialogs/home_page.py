import os
import time
from datetime import datetime

from PySide6.QtCore import Qt, QEasingCurve, QPointF, QRect, QRectF, QTimer, QVariantAnimation
from PySide6.QtGui import (
    QColor, QFont, QFontDatabase, QFontMetricsF, QLinearGradient, QPainter, QPainterPath,
    QPen, QRadialGradient,
)
from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from .. import constants
from ..constants import DARK, IS_LIGHT_THEME, load_settings, save_settings
from ..i18n import T
from ..icons import FIF, make_qicon
from ..resource_utils import resource_path
from ..widgets_qt import HOTSRadio

_FALLBACK_FAMILY = "Segoe UI"
_fonts_cache: list = []


def _load_fonts():
    if _fonts_cache:
        return _fonts_cache[0]
    families = []
    for name in ("SpaceGrotesk-SemiBold.ttf", "SpaceGrotesk-Bold.ttf"):
        family = _FALLBACK_FAMILY
        path = resource_path(f"graphic/fonts/{name}")
        if os.path.exists(path):
            font_id = QFontDatabase.addApplicationFont(path)
            loaded = QFontDatabase.applicationFontFamilies(font_id) if font_id >= 0 else []
            if loaded:
                family = loaded[0]
        families.append(family)
    _fonts_cache.append(tuple(families))
    return _fonts_cache[0]


def _font(family: str, pixels: int) -> QFont:
    font = QFont(family)
    font.setPixelSize(pixels)
    return font


def _with_alpha(color: str, alpha: int) -> QColor:
    c = QColor(color)
    c.setAlpha(max(0, min(255, alpha)))
    return c


class _Tile(QWidget):
    HEIGHT = 224
    _SIDE = 14
    _TOP = 12
    _BOTTOM = 20
    _LIFT = 5
    _SHADOW_LAYERS = 8

    def __init__(self, icon, title: str, on_click, on_action=None, action_text: str = "", parent=None):
        super().__init__(parent)
        self._semibold, self._bold = _load_fonts()
        self._icon = make_qicon(icon, DARK["accent"], sizes=(22,))
        self._title = title
        self._on_click = on_click
        self._on_action = on_action
        self._action_text = action_text
        self._action_rect = QRectF()
        self._text = "…"
        self._number = 0.0
        self._target = None
        self._format = str
        self._caption = ""
        self._detail = ""
        self._detail_hot = False
        self._show_action = False
        self._hover = 0.0
        self._mouse = QPointF()
        self._over_action = False

        self.setFixedHeight(self.HEIGHT)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumWidth(300)
        self.setMouseTracking(True)
        self.setCursor(Qt.PointingHandCursor)

        self._hover_anim = QVariantAnimation(self)
        self._hover_anim.setDuration(170)
        self._hover_anim.setEasingCurve(QEasingCurve.OutCubic)
        self._hover_anim.valueChanged.connect(self._on_hover_value)

        self._count_anim = QVariantAnimation(self)
        self._count_anim.setDuration(750)
        self._count_anim.setEasingCurve(QEasingCurve.OutCubic)
        self._count_anim.valueChanged.connect(self._on_count_value)

    def set_loading(self):
        self._count_anim.stop()
        self._target = None
        self._text = "…"
        self._caption = ""
        self._detail = ""
        self._detail_hot = False
        self._show_action = False
        self.update()

    def set_text_state(self, text: str, caption: str, detail: str, show_action: bool = False):
        self._count_anim.stop()
        self._target = None
        self._text = text
        self._caption = caption
        self._detail = detail
        self._detail_hot = False
        self._show_action = show_action
        self.update()

    def set_number_state(self, value: int, formatter, caption: str, detail: str,
                         detail_hot: bool = False, show_action: bool = False):
        self._format = formatter
        self._caption = caption
        self._detail = detail
        self._detail_hot = detail_hot
        self._show_action = show_action
        start = self._number if self._target is not None else 0.0
        self._target = value
        self._count_anim.stop()
        if constants.EFFECTS and value != start:
            self._count_anim.setStartValue(float(start))
            self._count_anim.setEndValue(float(value))
            self._count_anim.start()
        else:
            self._number = float(value)
        self.update()

    def _on_count_value(self, value):
        self._number = float(value)
        self.update()

    def _on_hover_value(self, value):
        self._hover = float(value)
        self.update()

    def _animate_hover(self, end: float):
        self._hover_anim.stop()
        if constants.EFFECTS:
            self._hover_anim.setStartValue(self._hover)
            self._hover_anim.setEndValue(end)
            self._hover_anim.start()
        else:
            self._hover = end
            self.update()

    def enterEvent(self, event):
        self._animate_hover(1.0)
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._over_action = False
        self._animate_hover(0.0)
        super().leaveEvent(event)

    def mouseMoveEvent(self, event):
        self._mouse = event.position()
        self._over_action = self._show_action and self._action_rect.contains(self._mouse)
        self.update()
        super().mouseMoveEvent(event)

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self.rect().contains(event.position().toPoint()):
            if self._show_action and self._on_action and self._action_rect.contains(event.position()):
                self._on_action()
            elif self._on_click:
                self._on_click()
        super().mouseReleaseEvent(event)

    def _display_text(self) -> str:
        if self._target is None:
            return self._text
        return self._format(int(round(self._number)))

    def paintEvent(self, _event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setRenderHint(QPainter.TextAntialiasing)

        t = self._hover
        accent = DARK["accent"]
        lift = self._LIFT * t
        card = QRectF(
            self._SIDE, self._TOP - lift,
            self.width() - 2 * self._SIDE, self.height() - self._TOP - self._BOTTOM,
        )
        radius = 18.0

        p.setPen(Qt.NoPen)
        layers = self._SHADOW_LAYERS
        peak = (0.14 if IS_LIGHT_THEME else 0.26) * (1 + 0.3 * t)
        total = layers * (layers + 1) / 2
        for i in range(layers):
            spread = 2.5 * i - 4
            shadow = card.translated(0, 5 + 3 * t).adjusted(-spread, -spread, spread, spread)
            p.setBrush(QColor(0, 0, 0, round(255 * peak * (layers - i) / total)))
            p.drawRoundedRect(shadow, radius + spread, radius + spread)

        p.setBrush(QColor(255, 255, 255, 150) if IS_LIGHT_THEME else QColor(13, 14, 19, 120))
        p.drawRoundedRect(card, radius, radius)

        sheen = QLinearGradient(card.topLeft(), card.bottomRight())
        sheen.setColorAt(0.0, QColor(255, 255, 255, 110 if IS_LIGHT_THEME else 22))
        sheen.setColorAt(0.45, QColor(255, 255, 255, 0))
        p.setBrush(sheen)
        p.drawRoundedRect(card, radius, radius)

        if t > 0 and constants.EFFECTS:
            path = QPainterPath()
            path.addRoundedRect(card, radius, radius)
            p.save()
            p.setClipPath(path)
            spot = QRadialGradient(self._mouse, 230)
            spot.setColorAt(0.0, _with_alpha(accent, int(58 * t)))
            spot.setColorAt(1.0, _with_alpha(accent, 0))
            p.fillRect(card, spot)
            p.restore()

        p.setBrush(Qt.NoBrush)
        edge = QColor(0, 0, 0, 28) if IS_LIGHT_THEME else QColor(255, 255, 255, 28)
        p.setPen(QPen(edge, 1))
        p.drawRoundedRect(card, radius, radius)
        if t > 0:
            p.setPen(QPen(_with_alpha(accent, int(150 * t)), 1.2))
            p.drawRoundedRect(card, radius, radius)
        if not IS_LIGHT_THEME:
            p.setPen(QPen(QColor(255, 255, 255, 26), 1))
            p.drawLine(QPointF(card.left() + radius, card.top() + 1), QPointF(card.right() - radius, card.top() + 1))

        pad = 22.0
        box = QRectF(card.left() + pad, card.top() + 20, 40, 40)
        p.setPen(Qt.NoPen)
        p.setBrush(_with_alpha(accent, 46 if IS_LIGHT_THEME else 38))
        p.drawRoundedRect(box, 12, 12)
        self._icon.paint(p, QRect(int(box.left()) + 9, int(box.top()) + 9, 22, 22))

        p.setPen(QColor(DARK["fg"]))
        p.setFont(_font(self._semibold, 16))
        title_rect = QRectF(box.right() + 14, box.top(), card.right() - box.right() - 14 - pad, box.height())
        p.drawText(title_rect, Qt.AlignLeft | Qt.AlignVCenter, self._title)

        number_rect = QRectF(card.left() + pad, box.bottom() + 6, card.width() - 2 * pad, 52)
        p.setFont(_font(self._bold, 46))
        p.setPen(QColor(DARK["fg"]))
        p.drawText(number_rect, Qt.AlignLeft | Qt.AlignVCenter, self._display_text())

        if self._caption:
            cap_font = _font(_FALLBACK_FAMILY, 14)
            cap_rect = QRectF(number_rect.left(), number_rect.bottom() - 2, number_rect.width(), 22)
            p.setFont(cap_font)
            p.setPen(QColor(DARK["fg2"]))
            elided = QFontMetricsF(cap_font).elidedText(self._caption, Qt.ElideRight, cap_rect.width())
            p.drawText(cap_rect, Qt.AlignLeft | Qt.AlignVCenter, elided)

        base_y = card.bottom() - 22
        self._action_rect = QRectF()
        right_edge = card.right() - pad
        if self._show_action and self._action_text:
            action_font = _font(self._semibold, 13)
            width = QFontMetricsF(action_font).horizontalAdvance(self._action_text) + 30
            self._action_rect = QRectF(right_edge - width, base_y - 15, width, 30)
            hot = self._over_action
            p.setPen(QPen(_with_alpha(accent, 190 if hot else 120), 1))
            p.setBrush(_with_alpha(accent, 70 if hot else 36))
            p.drawRoundedRect(self._action_rect, 15, 15)
            p.setFont(action_font)
            p.setPen(QColor(accent))
            p.drawText(self._action_rect, Qt.AlignCenter, self._action_text)
            right_edge = self._action_rect.left() - 12
        else:
            cx = card.right() - pad - 6 + 4 * t
            p.setPen(QPen(_with_alpha(accent, int(110 + 120 * t)), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
            p.setBrush(Qt.NoBrush)
            chevron = QPainterPath()
            chevron.moveTo(cx - 4, base_y - 7)
            chevron.lineTo(cx + 3, base_y)
            chevron.lineTo(cx - 4, base_y + 7)
            p.drawPath(chevron)
            right_edge = cx - 18

        if self._detail:
            detail_font = _font(_FALLBACK_FAMILY, 14)
            p.setFont(detail_font)
            p.setPen(QColor(accent) if self._detail_hot else QColor(DARK["fg2"]))
            detail_rect = QRectF(card.left() + pad, base_y - 15, right_edge - card.left() - pad, 30)
            elided = QFontMetricsF(detail_font).elidedText(self._detail, Qt.ElideRight, detail_rect.width())
            p.drawText(detail_rect, Qt.AlignLeft | Qt.AlignVCenter, elided)


_REVEAL_STAGGER = 0.15
_REVEAL_TIMEOUT = 20.0


class HomePage(QWidget):
    def __init__(self, parent, programs, appx, startup, junk, on_open, on_scan_junk, on_start_changed):
        super().__init__(parent)
        self.setObjectName("homePage")
        self._programs = programs
        self._appx = appx
        self._startup = startup
        self._junk = junk

        root = QVBoxLayout(self)
        root.setContentsMargins(36, 28, 36, 28)
        root.setSpacing(0)

        subtitle = QLabel(T("home_subtitle"))
        subtitle.setFont(_font(_FALLBACK_FAMILY, 15))
        subtitle.setStyleSheet(f"color: {DARK['fg2']}; background: transparent;")
        self._start_radio = HOTSRadio(T("home_show_on_startup"), color=DARK["fg2"])
        self._start_radio.setAutoExclusive(False)
        self._start_radio.setChecked(bool(load_settings().get("start_on_home", True)))
        self._start_radio.toggled.connect(on_start_changed)
        header = QHBoxLayout()
        header.addWidget(subtitle)
        header.addStretch(1)
        header.addWidget(self._start_radio)
        root.addLayout(header)
        root.addStretch(1)

        self._tile_programs = _Tile(FIF.DESKTOP, T("nav_programs"), lambda: on_open("programs"))
        self._tile_appx = _Tile(FIF.STORE_MICROSOFT, T("nav_appx"), lambda: on_open("appx"))
        self._tile_startup = _Tile(FIF.SPEED_HIGH, T("nav_startup"), lambda: on_open("startup"))
        self._tile_junk = _Tile(FIF.BROOM, T("nav_junk"), lambda: on_open("junk"),
                                on_action=on_scan_junk, action_text=T("btn_scan"))

        grid_host = QWidget()
        grid_host.setStyleSheet("background: transparent;")
        grid_host.setMaximumWidth(1080)
        grid_host.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        grid = QGridLayout(grid_host)
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setHorizontalSpacing(10)
        grid.setVerticalSpacing(6)
        grid.addWidget(self._tile_programs, 0, 0)
        grid.addWidget(self._tile_appx, 0, 1)
        grid.addWidget(self._tile_startup, 1, 0)
        grid.addWidget(self._tile_junk, 1, 1)
        grid.setColumnStretch(0, 1)
        grid.setColumnStretch(1, 1)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(grid_host, 100)
        row.addStretch(1)
        root.addLayout(row)
        root.addStretch(2)

        self._stats_cache = self._load_stats_cache()
        self._created = time.monotonic()
        self._last_reveal = 0.0
        self._revealed: set = set()
        self._reveal_timer = QTimer(self)
        self._reveal_timer.setSingleShot(True)
        self._reveal_timer.timeout.connect(self.refresh_stats)
        for page in (programs, appx, startup, junk):
            page.stats_changed.connect(self.refresh_stats)
        self.refresh_stats()

    @staticmethod
    def _load_stats_cache() -> dict:
        raw = load_settings().get("home_stats_cache")
        cache = {}
        if isinstance(raw, dict):
            for key, fields in (("appx", ("total", "new")), ("startup", ("total", "active", "new"))):
                entry = raw.get(key)
                if isinstance(entry, dict) and all(isinstance(entry.get(f), int) and entry[f] >= 0 for f in fields):
                    cache[key] = {f: entry[f] for f in fields}
        return cache

    def _remember_stats(self, key: str, stats):
        if stats is None or self._stats_cache.get(key) == stats:
            return
        if stats["total"] == 0 and self._stats_cache.get(key, {}).get("total"):
            return
        self._stats_cache[key] = dict(stats)
        fresh = load_settings()
        fresh["home_stats_cache"] = self._stats_cache
        save_settings(fresh)

    def _tile_jobs(self):
        programs = self._programs.stats()
        appx = self._appx.stats()
        startup = self._startup.stats()
        self._remember_stats("appx", appx)
        self._remember_stats("startup", startup)
        appx = appx or self._stats_cache.get("appx")
        startup = startup or self._stats_cache.get("startup")
        new_detail = lambda s: (f"{T('home_new')}: {s['new']}", s["new"] > 0)
        startup_detail = lambda s: (f"{T('home_total')}: {s['total']}"
                                    + (f"  ·  {T('home_new')}: {s['new']}" if s["new"] else ""),
                                    s["new"] > 0)
        return [
            (self._tile_programs, programs is not None,
             lambda: self._show_counts(self._tile_programs, programs, "total", "home_cap_installed", new_detail)),
            (self._tile_appx, appx is not None,
             lambda: self._show_counts(self._tile_appx, appx, "total", "home_cap_installed", new_detail)),
            (self._tile_startup, startup is not None,
             lambda: self._show_counts(self._tile_startup, startup, "active", "home_cap_enabled", startup_detail)),
            (self._tile_junk, not self._junk.stats()["scanning"], self._show_junk),
        ]

    def refresh_stats(self):
        now = time.monotonic()
        remaining = _REVEAL_TIMEOUT - (now - self._created)
        queue_open = constants.EFFECTS and remaining > 0
        blocked = False
        wake = remaining if queue_open else None
        for i, (tile, ready, apply) in enumerate(self._tile_jobs()):
            if i in self._revealed:
                apply()
                continue
            if not ready:
                apply()
                blocked = blocked or queue_open
                continue
            wait = self._last_reveal + _REVEAL_STAGGER - now if queue_open else 0.0
            if blocked or wait > 0:
                tile.set_loading()
                blocked = True
                if wait > 0:
                    wake = wait if wake is None else min(wake, wait)
                continue
            apply()
            self._revealed.add(i)
            self._last_reveal = now
        if blocked and wake is not None:
            self._reveal_timer.start(int(wake * 1000) + 10)

    @staticmethod
    def _show_counts(tile, stats, number_key, caption_key, detail_fn):
        if stats is None:
            tile.set_loading()
            return
        detail, hot = detail_fn(stats)
        tile.set_number_state(stats[number_key], str, T(caption_key), detail, detail_hot=hot)

    def _show_junk(self):
        from .junk_page import _fmt_size
        tile = self._tile_junk
        if self._junk.stats()["scanning"]:
            tile.set_text_state("…", "", T("home_scanning"))
            return
        last = load_settings().get("junk_last_scan")
        if not isinstance(last, dict) or not isinstance(last.get("bytes"), int):
            tile.set_text_state("—", "", T("home_not_scanned"), show_action=True)
            return
        try:
            when = datetime.fromtimestamp(int(last.get("ts", 0))).strftime("%d.%m.%Y")
        except (OverflowError, OSError, ValueError):
            when = ""
        detail = f"{T('home_items')}: {last.get('count', 0)}"
        if when:
            detail += f"  ·  {when}"
        tile.set_number_state(last["bytes"], _fmt_size, T("home_cap_junk"), detail, show_action=True)
