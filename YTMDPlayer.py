import os
import sys
import shutil
import socket
import logging
import platform
import subprocess

from PyQt5.QtGui import QPalette, QColor
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt, QSettings, QStandardPaths

from core.application import SingletonApplication

NAME = "Youtube-Music-Desktop-Player"
DISPLAY_NAME = "YouTube Music Desktop Player"
SHORT_NAME = "YTMDPlayer"
VERSION = "1.31.0"
AUTHOR = "deeffest"
WEBSITE = "deeffest.pythonanywhere.com"
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(
    QStandardPaths.writableLocation(
        QStandardPaths.StandardLocation.AppLocalDataLocation
    ),
    AUTHOR,
    NAME,
)
HOME_DIR = os.path.join(os.path.expanduser("~"), NAME)
LOGS_DIR = os.path.join(HOME_DIR, "logs")
PLUGINS_DIR = os.path.join(HOME_DIR, "plugins")

UNIQUE_KEY = f"{AUTHOR}.{NAME}"
ACCENT_COLOR = QColor(255, 41, 41)
DEBUG = not getattr(sys, "frozen", False)


def find_free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind(("localhost", 0))
        return s.getsockname()[1]


def init_app_settings():
    app_settings = QSettings(AUTHOR, NAME)
    if app_settings.value("light_theme") is None:
        app_settings.setValue("light_theme", 0)
    return app_settings


def setup_opengl_environment(app_settings):
    setting = app_settings.value("opengl_enviroment")
    if setting == "Desktop":
        os.environ["QT_OPENGL"] = "desktop"
    elif setting == "Angle":
        os.environ["QT_OPENGL"] = "angle"
    elif setting == "Software":
        os.environ["QT_OPENGL"] = "software"
    else:
        os.environ.pop("QT_OPENGL", None)
    return setting


def hide_home_folder():
    try:
        os.makedirs(HOME_DIR, exist_ok=True)
        if platform.system() == "Windows":
            import ctypes

            ctypes.windll.kernel32.SetFileAttributesW(HOME_DIR, 0x02)
        else:
            parent_dir = os.path.dirname(HOME_DIR)
            hidden_file = os.path.join(parent_dir, ".hidden")
            name = os.path.basename(HOME_DIR)

            existing = []
            if os.path.exists(hidden_file):
                with open(hidden_file, "r") as f:
                    existing = f.read().splitlines()

            if name not in existing:
                with open(hidden_file, "a") as f:
                    f.write(name + "\n")
    except Exception as e:
        print(f"Failed to hide home folder: {str(e)}")


def init_logging():
    from logging.handlers import RotatingFileHandler

    rotating_handler = RotatingFileHandler(
        os.path.join(LOGS_DIR, "app.log"),
        maxBytes=5 * 1024 * 1024,
        backupCount=5,
        encoding="utf-8",
    )
    rotating_handler.setLevel(logging.ERROR)
    rotating_handler.setFormatter(
        logging.Formatter(
            "[%(asctime)s] %(name)s - %(levelname)s - %(filename)s:"
            "%(lineno)d - %(message)s"
        )
    )

    logging.basicConfig(
        level=logging.ERROR, handlers=[rotating_handler, logging.StreamHandler()]
    )


def set_desktop_icon():
    if platform.system() == "Linux":
        try:
            icon_path = os.path.join(CURRENT_DIR, "resources", "icons", "logo.png")
            applications = os.path.expanduser("~/.local/share/applications")
            desktop_path = f"{applications}/{NAME}.desktop"
            content = (
                f"[Desktop Entry]\nType=Application\nName={SHORT_NAME}"
                f"\nIcon={icon_path}\nNoDisplay=true\nStartupWMClass={SHORT_NAME}\n"
            )

            if os.path.exists(desktop_path):
                with open(desktop_path, "r") as f:
                    if f.read() == content:
                        return

            os.makedirs(applications, exist_ok=True)
            with open(desktop_path, "w") as f:
                f.write(content)
        except Exception as e:
            print(f"Failed to set desktop icon: {e}")


def set_app_palette(app, theme_setting):
    def qcolor_to_rgb(color):
        return f"rgb({color.red()}, {color.green()}, {color.blue()})"

    palette = QPalette()

    if theme_setting == 0:
        palette.setColor(QPalette.ColorRole.Window, QColor(39, 39, 39))
        palette.setColor(QPalette.ColorRole.WindowText, Qt.GlobalColor.white)
        palette.setColor(QPalette.ColorRole.Base, QColor(32, 32, 32))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(43, 43, 43))
        palette.setColor(QPalette.ColorRole.Text, Qt.GlobalColor.white)
        palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(110, 110, 110))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(255, 41, 41))
        palette.setColor(QPalette.ColorRole.Button, QColor(50, 50, 50))
        palette.setColor(QPalette.ColorRole.ButtonText, Qt.GlobalColor.white)
        palette.setColor(QPalette.ColorRole.Light, QColor(55, 55, 55))
        palette.setColor(QPalette.ColorRole.Midlight, QColor(52, 52, 52))
        palette.setColor(QPalette.ColorRole.Mid, QColor(45, 45, 45))
        palette.setColor(QPalette.ColorRole.Dark, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.Shadow, QColor(10, 10, 10))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(31, 31, 31))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(202, 202, 202))

        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.WindowText,
            QColor(109, 109, 109),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.Text,
            QColor(109, 109, 109),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.PlaceholderText,
            QColor(70, 70, 70),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.ButtonText,
            QColor(109, 109, 109),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.Base,
            QColor(28, 28, 28),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.Highlight,
            QColor(60, 60, 60),
        )

        os_style_sheet = """
            QToolTip {
                color: rgb(202, 202, 202);
                background-color: rgb(31, 31, 31);
                border: 1px solid rgb(202, 202, 202);
                padding: 2px;
            }
        """

        palette.setColor(QPalette.ColorRole.Highlight, ACCENT_COLOR)
        palette.setColor(QPalette.ColorRole.Link, ACCENT_COLOR)
        palette.setColor(QPalette.ColorRole.LinkVisited, ACCENT_COLOR)

        style_sheet = f"""
            {os_style_sheet}

            QFrame#ToolBar {{
                background-color: rgb(39, 39, 39);
                border: none;
                border-bottom: 1px solid rgb(12, 12, 13);
            }}

            QLabel#url_label {{
                color: rgb(210, 210, 210);
                background-color: rgb(33, 33, 33);
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 3px 6px;
            }}

            QLabel#url_label:hover {{
                border: 1px solid {qcolor_to_rgb(ACCENT_COLOR)};
            }}
        """
    else:
        palette.setColor(QPalette.ColorRole.Window, QColor(240, 240, 240))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.Base, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(233, 233, 233))
        palette.setColor(QPalette.ColorRole.Text, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.PlaceholderText, QColor(160, 160, 160))
        palette.setColor(QPalette.ColorRole.BrightText, Qt.GlobalColor.red)
        palette.setColor(QPalette.ColorRole.Button, QColor(225, 225, 225))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor(30, 30, 30))
        palette.setColor(QPalette.ColorRole.Light, QColor(255, 255, 255))
        palette.setColor(QPalette.ColorRole.Midlight, QColor(227, 227, 227))
        palette.setColor(QPalette.ColorRole.Mid, QColor(200, 200, 200))
        palette.setColor(QPalette.ColorRole.Dark, QColor(160, 160, 160))
        palette.setColor(QPalette.ColorRole.Shadow, QColor(100, 100, 100))
        palette.setColor(QPalette.ColorRole.ToolTipBase, QColor(245, 245, 245))
        palette.setColor(QPalette.ColorRole.ToolTipText, QColor(53, 53, 53))

        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.WindowText,
            QColor(160, 160, 160),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.Text,
            QColor(160, 160, 160),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.PlaceholderText,
            QColor(200, 200, 200),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.ButtonText,
            QColor(160, 160, 160),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.Base,
            QColor(235, 235, 235),
        )
        palette.setColor(
            QPalette.ColorGroup.Disabled,
            QPalette.ColorRole.Highlight,
            QColor(200, 200, 200),
        )

        os_style_sheet = """
            QToolTip {
                color: rgb(53, 53, 53);
                background-color: rgb(245, 245, 245);
                border: 1px solid rgb(180, 180, 180);
                padding: 2px;
            }
        """

        palette.setColor(QPalette.ColorRole.Highlight, ACCENT_COLOR)
        palette.setColor(QPalette.ColorRole.Link, ACCENT_COLOR)
        palette.setColor(QPalette.ColorRole.LinkVisited, ACCENT_COLOR)

        style_sheet = f"""
            {os_style_sheet}

            QFrame#ToolBar {{
                background-color: rgb(240, 240, 240);
                border: none;
                border-bottom: 1px solid rgb(204, 204, 204);
            }}

            QLabel#url_label {{
                color: rgb(30, 30, 30);
                background-color: rgb(234, 234, 234);
                border: 1px solid transparent;
                border-radius: 6px;
                padding: 3px 6px;
            }}

            QLabel#url_label:hover {{
                border: 1px solid {qcolor_to_rgb(ACCENT_COLOR)};
            }}
        """

    app.setPalette(palette)
    app.setStyleSheet(style_sheet)


def main():
    os.makedirs(HOME_DIR, exist_ok=True)
    os.makedirs(LOGS_DIR, exist_ok=True)
    os.makedirs(PLUGINS_DIR, exist_ok=True)

    hide_home_folder()
    init_logging()
    set_desktop_icon()

    app_settings = init_app_settings()
    opengl_setting = setup_opengl_environment(app_settings)
    light_theme_setting = int(app_settings.value("light_theme"))

    os.environ.pop("QTWEBENGINE_REMOTE_DEBUGGING", None)

    if DEBUG:
        os.environ["QTWEBENGINE_REMOTE_DEBUGGING"] = str(find_free_port())

    from PyQt5 import QtWebEngineWidgets  # noqa: F401

    app = SingletonApplication(
        sys.argv
        + (
            ["-platform", f"windows:darkmode={int(not light_theme_setting)}"]
            if platform.system() == "Windows"
            else []
        ),
        UNIQUE_KEY,
    )
    app.setApplicationName(SHORT_NAME)
    app.setApplicationVersion(VERSION)
    app.setOrganizationName(AUTHOR)
    app.setOrganizationDomain(WEBSITE)
    app.setAttribute(Qt.ApplicationAttribute.AA_DontCreateNativeWidgetSiblings)
    app.setDesktopFileName(SHORT_NAME)

    app.setStyle("Fusion")
    set_app_palette(app, light_theme_setting)

    # https://stackoverflow.com/q/76724700/20546833
    if platform.system() == "Windows":
        sw_dir = os.path.expanduser(
            f"~/AppData/Local/{AUTHOR}/{NAME}/QtWebEngine/Default/Service Worker"
        )
    else:
        sw_dir = os.path.expanduser(
            f"~/.local/share/{AUTHOR}/{NAME}/QtWebEngine/Default/Service Worker"
        )
    try:
        shutil.rmtree(sw_dir)
    except Exception as e:
        logging.error(f"Failed to remove Service Worker: {str(e)}")

    from core.main_window import MainWindow

    window = MainWindow(
        app_settings,
        opengl_setting,
        light_theme_setting,
        app_info=[
            NAME,
            DISPLAY_NAME,
            SHORT_NAME,
            VERSION,
            AUTHOR,
            WEBSITE,
            CURRENT_DIR,
            DATA_DIR,
            HOME_DIR,
            LOGS_DIR,
            PLUGINS_DIR,
        ],
    )
    app.aboutToQuit.connect(window.app_quit)
    window.show_window()

    sys.exit(app.exec())


def check_glx():
    if "--child" in sys.argv:
        app = QApplication([])  # noqa: F841
        sys.exit(0)

    env = os.environ.copy()
    env["LD_PRELOAD"] = os.path.join(CURRENT_DIR, "core", "glx", "abort_override.so")

    result = subprocess.run(
        [sys.executable, sys.argv[0], "--child"], stdout=subprocess.DEVNULL, env=env
    )
    return result.returncode == 0


if __name__ == "__main__":
    if not platform.system() == "Windows" and not check_glx():
        os.environ["QT_XCB_GL_INTEGRATION"] = "none"

    main()
