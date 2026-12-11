import re
import logging
from typing import TYPE_CHECKING

from PyQt5.QtGui import QIcon
from PyQt5.QtWidgets import QDialog
from PyQt5.QtCore import QUrl, Qt, QSize
from PyQt5.QtWebEngineWidgets import QWebEnginePage
from qfluentwidgets5 import (
    Action,
    RoundMenu,
    SplashScreen,
    CheckableMenu,
    FluentIcon as FIF,
)

from core.helpers import recolor_icon
from core.web_engine_view import WebEngineView
from core.ui.ui_comments_dialog import Ui_CommentsDialog

if TYPE_CHECKING:
    from main_window import MainWindow


class WebEnginePage(QWebEnginePage):
    def __init__(self, profile, parent):
        super().__init__(profile, parent)

    def acceptNavigationRequest(self, url, type, isMainFrame):
        url_str = url.toString()
        if re.match(r"^https://m\.youtube\.com/watch\?v=", url_str):
            return True
        return False

    def javaScriptConsoleMessage(self, level, message, lineNumber, sourceID):
        if level == QWebEnginePage.JavaScriptConsoleMessageLevel.ErrorMessageLevel:
            logging.error(
                f"JavaScript Console Error: {message} "
                f"(Line: {lineNumber}, Source: {sourceID})"
            )
        else:
            print(
                f"JavaScript Console Message: {message} "
                f"(Line: {lineNumber}, Source: {sourceID})"
            )


class CommentsDialog(QDialog, Ui_CommentsDialog):
    def __init__(self, video_id, parent=None):
        super().__init__(parent)
        self.window: "MainWindow" = parent
        self.video_id = video_id

        self.configure_window()
        self.setup_web_engine()
        self.configure_ui_elements()
        self.create_actions()
        self.create_submenus()
        self.create_context_menus()
        self.show_splash_screen()

    def configure_window(self):
        self.setupUi(self)
        self.setWindowTitle(f"Comments │ {self.window.title}")
        self.setWindowIcon(QIcon(f"{self.window.icon_folder}/comments-colored.png"))
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        self.setWindowFlag(Qt.WindowType.WindowContextHelpButtonHint, False)

        opacity = self.window.comments_dialog_opacity_setting
        if opacity < 100:
            self.setWindowOpacity(opacity / 100)

        self.finished.connect(self.on_finished)

    def setup_web_engine(self):
        self.webpage = WebEnginePage(self.window.webprofile, self)

        self.webview = WebEngineView(self)
        self.webview.setPage(self.webpage)
        self.webview.loadFinished.connect(self.on_load_finished)
        self.webview.load(QUrl(f"https://m.youtube.com/watch?v={self.video_id}"))

    def configure_ui_elements(self):
        self.verticalLayout.addWidget(self.webview)

    def create_actions(self):
        self.refresh_comments_action = Action("Refresh comments")
        self.refresh_comments_action.setIcon(
            recolor_icon(
                f"{self.window.icon_folder}/reload.png",
                self.window.light_theme_setting,
            )
        )
        self.refresh_comments_action.triggered.connect(self.refresh_comments)

        self.cut_action = Action("Cut", shortcut="Ctrl+X")
        self.cut_action.setIcon(FIF.CUT.icon())
        self.cut_action.triggered.connect(self.cut)

        self.copy_action = Action("Copy", shortcut="Ctrl+C")
        self.copy_action.setIcon(FIF.COPY.icon())
        self.copy_action.triggered.connect(self.copy)

        self.paste_action = Action("Paste", shortcut="Ctrl+V")
        self.paste_action.setIcon(FIF.PASTE.icon())
        self.paste_action.triggered.connect(self.paste)

        self.cancel_action = Action("Cancel", shortcut="Ctrl+Z")
        self.cancel_action.setIcon(FIF.CANCEL.icon())
        self.cancel_action.triggered.connect(self.cancel)

        self.select_all_action = Action("Select all", shortcut="Ctrl+A")
        self.select_all_action.triggered.connect(self.select_all)

    def refresh_comments(self):
        if self.splash_screen is None:
            self.show_splash_screen()
        self.webview.reload()

    def cut(self):
        self.webpage.triggerAction(QWebEnginePage.WebAction.Cut)

    def copy(self):
        self.webpage.triggerAction(QWebEnginePage.WebAction.Copy)

    def paste(self):
        self.webpage.triggerAction(QWebEnginePage.WebAction.Paste)

    def cancel(self):
        self.webpage.triggerAction(QWebEnginePage.WebAction.Undo)

    def select_all(self):
        self.webpage.triggerAction(QWebEnginePage.WebAction.SelectAll)

    def create_submenus(self):
        self.opacity_menu = CheckableMenu("Opacity")
        self.opacity_actions = {}
        for i in range(50, 101, 5):
            action = Action(f"{i}%")
            action.setCheckable(True)
            action.setChecked(i == self.window.comments_dialog_opacity_setting)
            action.triggered.connect(lambda checked, value=i: self.set_opacity(value))
            self.opacity_menu.addAction(action)
            self.opacity_actions[i] = action

    def set_opacity(self, value):
        self.window.comments_dialog_opacity_setting = value
        self.window.settings_.setValue("comments_dialog_opacity", value)
        self.setWindowOpacity(value / 100)
        for i, action in self.opacity_actions.items():
            action.setChecked(i == value)

    def create_context_menus(self):
        self.main_menu = RoundMenu()
        self.main_menu.addAction(self.refresh_comments_action)
        self.main_menu.addSeparator()
        self.main_menu.addMenu(self.opacity_menu)

    def show_splash_screen(self):
        self.splash_screen = SplashScreen(
            self.windowIcon(), self.webview, enableTitleBar=False
        )
        self.splash_screen.setIconSize(QSize(102, 102))

    def on_load_finished(self):
        if self.splash_screen is not None:
            self.close_splash_screen()

    def close_splash_screen(self):
        self.splash_screen.deleteLater()
        self.splash_screen = None

    def on_finished(self):
        self.webpage.deleteLater()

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

        current = self.window.comments_dialog_opacity_setting
        new_value = min(100, max(50, current + delta))

        if new_value != current:
            self.set_opacity(new_value)

        event.accept()
