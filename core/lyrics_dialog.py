import os
import bisect
import logging
from typing import TYPE_CHECKING

from PyQt5.QtGui import QIcon
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtWidgets import QDialog, QLabel, QFileDialog
from qfluentwidgets5 import SplashScreen, Action, RoundMenu, CheckableMenu

from core.helpers import recolor_icon, open_url
from core.lyrics_loader import LoadLyricsThread
from core.ui.ui_lyrics_dialog import Ui_LyricsDialog

if TYPE_CHECKING:
    from core.main_window import MainWindow


class LyricsDialog(QDialog, Ui_LyricsDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.window: "MainWindow" = parent

        self.lines = []
        self.labels = []
        self.timestamps = []
        self.current_index = -1
        self.load_lyrics_thread = None
        self.is_lyrics_loading = False

        self.configure_window()
        self.configure_ui_elements()
        self.create_actions()
        self.create_submenus()
        self.create_context_menus()
        self.load_lyrics()

    def configure_window(self):
        self.setupUi(self)
        self.setWindowTitle(f"Lyrics │ {self.window.title}")
        self.setWindowIcon(QIcon(f"{self.window.icon_folder}/lyrics-colored.png"))
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

        self.splash_screen = SplashScreen(
            self.windowIcon(), self.scrollArea, enableTitleBar=False
        )
        self.splash_screen.setIconSize(QSize(102, 102))

        opacity = self.window.lyrics_dialog_opacity_setting
        if opacity < 100:
            self.setWindowOpacity(opacity / 100)

        self.finished.connect(self.on_finished)

    def configure_ui_elements(self):
        self.verticalLayout_4.setAlignment(Qt.AlignmentFlag.AlignTop)

    def load_lyrics(self):
        self.lines = []
        self.labels = []
        self.current_index = -1
        self.is_lyrics_loading = True
        self.main_menu.setActionVisible(self.reload_lyrics_action, False)
        self.save_lyrics_as_action.setEnabled(False)

        while self.verticalLayout_4.count():
            item = self.verticalLayout_4.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        self.splash_screen.show()

        title = self.window.title
        self.setWindowTitle(f"Lyrics │ {title}")

        if not title:
            return

        if self.load_lyrics_thread and self.load_lyrics_thread.isRunning():
            self.load_lyrics_thread.stop()

        self.load_lyrics_thread = LoadLyricsThread(
            self.window.title,
            self.window.artist,
            self.window.duration,
            self.window.cache_dir,
            self.window.video_id,
            self,
        )
        self.load_lyrics_thread.load_lyrics_error.connect(self.on_load_lyrics_error)
        self.load_lyrics_thread.load_lyrics_failed.connect(self.on_load_lyrics_failed)
        self.load_lyrics_thread.load_lyrics_success.connect(self.on_load_lyrics_success)
        self.load_lyrics_thread.finished.connect(self.on_load_lyrics_finished)
        self.load_lyrics_thread.start()

    def on_load_lyrics_success(self, lines):
        self.is_lyrics_loading = False
        self.save_lyrics_as_action.setEnabled(True)

        self.lines = lines
        self.timestamps = [t for t, _ in lines]
        for _, text in lines:
            label = self.create_label(text)
            self.labels.append(label)
            self.verticalLayout_4.addWidget(label)

        self.scrollArea.verticalScrollBar().rangeChanged.connect(self.on_range_changed)

    def on_range_changed(self, min, max):
        if max > 0:
            self.scrollArea.verticalScrollBar().rangeChanged.disconnect(
                self.on_range_changed
            )
            self.sync_lyrics_to_time(self.window.current_time)

    def on_load_lyrics_failed(self):
        self.is_lyrics_loading = False

        self.verticalLayout_4.addWidget(self.create_label("Lyrics not found :("))

    def on_load_lyrics_error(self, msg):
        self.is_lyrics_loading = False
        self.main_menu.setActionVisible(self.reload_lyrics_action, True)

        self.verticalLayout_4.addWidget(self.create_label(msg, "red"))

    def on_load_lyrics_finished(self):
        if not self.is_lyrics_loading:
            self.splash_screen.hide()

    def create_actions(self):
        self.reload_lyrics_action = Action("Reload lyrics")
        self.reload_lyrics_action.setIcon(
            recolor_icon(
                f"{self.window.icon_folder}/reload.png",
                self.window.light_theme_setting,
            )
        )
        self.reload_lyrics_action.triggered.connect(self.load_lyrics)

        self.save_lyrics_as_action = Action("Save lyrics as...")
        self.save_lyrics_as_action.setIcon(
            recolor_icon(
                f"{self.window.icon_folder}/save_as.png",
                self.window.light_theme_setting,
            )
        )
        self.save_lyrics_as_action.setEnabled(False)
        self.save_lyrics_as_action.triggered.connect(self.save_lyrics_as)

        self.powered_by_lrclib_action = Action("Powered by lrclib.net")
        self.powered_by_lrclib_action.setIcon(
            QIcon(f"{self.window.icon_folder}/lrclib.png")
        )
        self.powered_by_lrclib_action.triggered.connect(
            lambda: open_url("https://lrclib.net")
        )

    def create_submenus(self):
        self.opacity_menu = CheckableMenu("Opacity")
        self.opacity_actions = {}
        for i in range(50, 101, 5):
            action = Action(f"{i}%")
            action.setCheckable(True)
            action.setChecked(i == self.window.lyrics_dialog_opacity_setting)
            action.triggered.connect(lambda checked, value=i: self.set_opacity(value))
            self.opacity_menu.addAction(action)
            self.opacity_actions[i] = action

    def set_opacity(self, value):
        self.window.lyrics_dialog_opacity_setting = value
        self.window.settings_.setValue("lyrics_dialog_opacity", value)
        self.setWindowOpacity(value / 100)
        for i, action in self.opacity_actions.items():
            action.setChecked(i == value)

    def save_lyrics_as(self):
        if not self.lines:
            return

        save_lyrics_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save lyrics as...",
            f"{self.window.last_save_lyrics_path_setting}/"
            f"{self.window.title or 'Unknown'}.lrc",
            "LRC Files (*.lrc);;Text Files (*.txt);;All Files (*)",
        )
        if not save_lyrics_path:
            return

        self.window.last_save_lyrics_path_setting = os.path.dirname(save_lyrics_path)
        self.window.settings_.setValue(
            "last_save_lyrics_path", self.window.last_save_lyrics_path_setting
        )

        try:
            with open(save_lyrics_path, "w", encoding="utf-8") as f:
                for t, text in self.lines:
                    minutes = int(t // 60)
                    seconds = t % 60
                    f.write(f"[{minutes:02d}:{seconds:05.2f}]{text}\n")
        except Exception as e:
            logging.error(f"Failed to save lyrics: {str(e)}")

    def create_context_menus(self):
        self.main_menu = RoundMenu()
        self.main_menu.addAction(self.reload_lyrics_action)
        self.main_menu.setActionVisible(self.reload_lyrics_action, False)
        self.main_menu.addSeparator()
        self.main_menu.addAction(self.save_lyrics_as_action)
        self.main_menu.addMenu(self.opacity_menu)
        self.main_menu.addAction(self.powered_by_lrclib_action)

    def sync_lyrics_to_time(self, current_time):
        if not self.lines:
            return

        seconds = float(current_time)
        idx = bisect.bisect_right(self.timestamps, seconds) - 1

        if idx == self.current_index:
            return

        self.current_index = idx
        active_color = "black" if self.window.light_theme_setting == 1 else "white"

        for i, label in enumerate(self.labels):
            color = active_color if i == idx else "gray"
            label.setStyleSheet(f"font-family: Arial; font-size: 16pt; color: {color};")

        self.scroll_to_active_label()

    def create_label(self, text, color="gray"):
        label = QLabel(text or "♪", self.widget)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setWordWrap(True)
        label.setStyleSheet(f"font-family: Arial; font-size: 16pt; color: {color};")
        return label

    def scroll_to_active_label(self):
        if 0 <= self.current_index < len(self.labels):
            label = self.labels[self.current_index]
            pos = label.mapTo(self.scrollAreaWidgetContents, label.rect().center())
            viewport_half = self.scrollArea.viewport().height() // 2
            self.scrollArea.verticalScrollBar().setValue(pos.y() - viewport_half)

    def on_finished(self):
        if self.load_lyrics_thread and self.load_lyrics_thread.isRunning():
            self.load_lyrics_thread.stop()

        self.window.lyrics_dialog = None

    def contextMenuEvent(self, event):
        self.main_menu.exec(event.globalPos())

    def keyPressEvent(self, event):
        key = event.key()
        if key in (Qt.Key.Key_Plus, Qt.Key.Key_Equal):
            delta = 5
        elif key == Qt.Key.Key_Minus:
            delta = -5
        else:
            super().keyPressEvent(event)
            return

        current = self.window.lyrics_dialog_opacity_setting
        new_value = min(100, max(50, current + delta))

        if new_value != current:
            self.set_opacity(new_value)

        event.accept()
