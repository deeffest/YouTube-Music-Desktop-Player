import os
import sys
import json
import base64
import logging
import platform
from urllib.parse import urlparse, quote

from PySide6.QtCore import (
    Qt,
    QUrl,
    QSize,
    QRect,
    QFile,
    QPoint,
    QTimer,
    QEvent,
    QProcess,
    QIODevice,
    QTextStream,
)
from PySide6.QtWidgets import (
    QFileDialog,
    QMainWindow,
    QApplication,
    QSystemTrayIcon,
)
from PySide6.QtTest import QTest
from PySide6.QtWebEngineCore import (
    QWebEnginePage,
    QWebEngineScript,
    QWebEngineProfile,
    QWebEngineSettings,
)
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtGui import QIcon, QKeySequence, QAction, QShortcut
from qfluentwidgets6 import (
    Theme,
    Action,
    InfoBar,
    setTheme,
    RoundMenu,
    MessageBox,
    PushButton,
    StateToolTip,
    SplashScreen,
    CheckableMenu,
    ToolTipFilter,
    setThemeColor,
    ToolTipPosition,
    InfoBarPosition,
    FluentIcon as FIF,
)
from packaging import version as pkg_version
from discordrpc import RPC, button, Activity, progress_bar

from core.helpers import (
    open_url,
    copy_text,
    str_to_bool,
    recolor_icon,
    get_geometry,
    is_valid_ytmusic_url,
)
from core.about_card import AboutCard
from core.signal_bus import signal_bus
from core.multi_action import MultiAction
from core.lyrics_dialog import LyricsDialog
from core.update_checker import UpdateChecker
from core.input_msg_box import InputMessageBox
from core.web_engine_page import WebEnginePage
from core.web_engine_view import WebEngineView
from core.settings_dialog import SettingsDialog
from core.comments_dialog import CommentsDialog
from core.system_tray_icon import SystemTrayIcon
from core.ui.ui_main_window import Ui_MainWindow
from core.hotkey_controller import HotkeyController
from core.ytmusic_downloader import YTMusicDownloader
from core.text_view_msg_box import TextViewMessageBox
from core.web_channel_backend import WebChannelBackend
from core.music_recognizer import MusicRecognizerThread
from core.trackers_list_updater import TrackersListUpdater
from core.web_engine_url_request_interceptor import WebEngineUrlRequestInterceptor

if platform.system() == "Windows":
    from core.taskbar_api import (
        TaskbarAPI,
        THBF_ENABLED,
        THBF_DISABLED,
        TBPF_NORMAL,
        TBPF_PAUSED,
        TBPF_NOPROGRESS,
    )


class MainWindow(QMainWindow, Ui_MainWindow):
    def __init__(
        self,
        app_settings,
        light_theme_setting,
        app_info,
    ):
        super().__init__()
        self.settings_ = app_settings
        self.light_theme_setting = light_theme_setting
        self.name = app_info[0]
        self.display_name = app_info[1]
        self.short_name = app_info[2]
        self.version = app_info[3]
        self.author = app_info[4]
        self.website = app_info[5]
        self.current_dir = app_info[6]
        self.data_dir = app_info[7]
        self.home_dir = app_info[8]
        self.logs_dir = app_info[9]
        self.plugins_dir = app_info[10]

        self.title = ""
        self.artist = ""
        self.artwork = ""
        self.duration = 0
        self.video_id = ""
        self.taskbar = None
        self.playlist_id = ""
        self.current_url = None
        self.force_exit = False
        self.current_time = "0"
        self.discord_rpc = None
        self.lyrics_dialog = None
        self.comments_dialogs = {}
        self.song_state = "NoSong"
        self.is_restarting = False
        self.is_downloading = False
        self.settings_dialog = None
        self.system_tray_icon = None
        self.song_status = "Indifferent"
        self.update_checker_thread = None
        self.music_recognizer_thread = None
        self.hotkey_controller_thread = None
        self.taskbar_buttons_created = False
        self.ytmusic_downloader_thread = None
        self.downloading_state_tool_tip = None
        self.recognizing_state_tool_tip = None
        self.trackers_list_updater_thread = None
        self.default_home_url = "https://music.youtube.com/"
        self.default_geometry = QRect(get_geometry(1000, 799))
        self.icon_folder = f"{self.current_dir}/resources/icons"

        if platform.system() == "Windows":
            self.ffmpeg_url = (
                "https://github.com/deeffest/pytubefix/"
                "releases/download/v8.12.3/FFmpeg-Win32.exe"
            )
            self.deno_url = (
                "https://github.com/deeffest/pytubefix/"
                "releases/download/v8.12.3/Deno-Win32.exe"
            )
            self.ytdlp_url = (
                "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
            )
            self.ffmpeg_path = os.path.join(self.home_dir, "bin", "ffmpeg.exe")
            self.deno_path = os.path.join(self.home_dir, "bin", "deno.exe")
            self.ytdlp_path = os.path.join(self.home_dir, "bin", "yt-dlp.exe")
        else:
            self.ffmpeg_url = (
                "https://github.com/deeffest/pytubefix/"
                "releases/download/v8.12.3/FFmpeg-Linux"
            )
            self.deno_url = (
                "https://github.com/deeffest/pytubefix/"
                "releases/download/v8.12.3/Deno-Linux"
            )
            self.ytdlp_url = (
                "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_linux"
            )
            self.ffmpeg_path = os.path.join(self.home_dir, "bin", "ffmpeg")
            self.deno_path = os.path.join(self.home_dir, "bin", "deno")
            self.ytdlp_path = os.path.join(self.home_dir, "bin", "yt-dlp_linux")

        self.cache_dir = os.path.join(self.home_dir, "__cache__")
        os.makedirs(self.cache_dir, exist_ok=True)
        self.cookies_txt = os.path.join(self.cache_dir, "cookies.txt")

        self.load_settings()
        self.configure_window()
        self.connect_signals()
        self.connect_shortcuts()
        self.create_actions()
        self.create_submenus()
        self.create_context_menus()
        self.setup_web_engine()
        self.show_splash_screen()
        self.configure_ui_elements()
        self.activate_plugins()
        self.activate_custom_plugins()
        self.connect_actions()
        self.create_win_thumbnail_buttons()
        self.show_system_tray_icon()
        self.run_discord_rpc()
        self.start_playback_control()

    def load_settings(self):
        if self.settings_.value("ad_blocker") is None:
            self.settings_.setValue("ad_blocker", 1)
        if self.settings_.value("save_last_win_geometry") is None:
            self.settings_.setValue("save_last_win_geometry", 1)
        if self.settings_.value("open_last_url_at_startup") is None:
            self.settings_.setValue("open_last_url_at_startup", 1)
        if self.settings_.value("last_video_id") is None:
            self.settings_.setValue("last_video_id", "")
        if self.settings_.value("last_playlist_id") is None:
            self.settings_.setValue("last_playlist_id", "")
        if self.settings_.value("last_time") is None:
            self.settings_.setValue("last_time", 0.0)
        if self.settings_.value("fullscreen_mode_support") is None:
            self.settings_.setValue("fullscreen_mode_support", 1)
        if self.settings_.value("support_animated_scrolling") is None:
            self.settings_.setValue("support_animated_scrolling", 0)
        if self.settings_.value("last_win_geometry") is None:
            self.settings_.setValue("last_win_geometry", self.default_geometry)
        if self.settings_.value("save_last_zoom_factor") is None:
            self.settings_.setValue("save_last_zoom_factor", 1)
        if self.settings_.value("last_zoom_factor") is None:
            self.settings_.setValue("last_zoom_factor", 1.0)
        if self.settings_.value("last_download_folder") is None:
            self.settings_.setValue("last_download_folder", os.path.expanduser("~"))
        if self.settings_.value("discord_rpc") is None:
            self.settings_.setValue("discord_rpc", 0)
        if self.settings_.value("tray_icon") is None:
            self.settings_.setValue(
                "tray_icon", 1 if QSystemTrayIcon.isSystemTrayAvailable() else 0
            )
        if self.settings_.value("hotkey_playback_control") is None:
            self.settings_.setValue("hotkey_playback_control", 0)
        if self.settings_.value("only_audio_mode") is None:
            self.settings_.setValue("only_audio_mode", 0)
        if self.settings_.value("nonstop_music") is None:
            self.settings_.setValue("nonstop_music", 1)
        if self.settings_.value("hide_toolbar") is None:
            self.settings_.setValue("hide_toolbar", 0)
        if self.settings_.value("use_hd_thumbnails") is None:
            self.settings_.setValue("use_hd_thumbnails", 0)
        if self.settings_.value("hide_mini_player") is None:
            self.settings_.setValue("hide_mini_player", 0)
        if self.settings_.value("use_cookies") is None:
            self.settings_.setValue("use_cookies", "false")
        if self.settings_.value("auto_update_ytdlp") is None:
            self.settings_.setValue("auto_update_ytdlp", "true")
        if self.settings_.value("maximized_state_setting") is None:
            self.settings_.setValue("maximized_state_setting", 0)
        if self.settings_.value("im_not_a_kid") is None:
            self.settings_.setValue("im_not_a_kid", 1)
        if self.settings_.value("icon_color") is None:
            self.settings_.setValue("icon_color", 0)
        if self.settings_.value("do_not_save_cookies") is None:
            self.settings_.setValue("do_not_save_cookies", 0)
        if self.settings_.value("embed_metadata") is None:
            self.settings_.setValue("embed_metadata", 1)
        if self.settings_.value("ytdlp_format") is None:
            self.settings_.setValue("ytdlp_format", 1)
        if self.settings_.value("audd_api_token") is None:
            self.settings_.setValue("audd_api_token", "")
        if self.settings_.value("audd_recording_lenght") is None:
            self.settings_.setValue("audd_recording_lenght", 5)
        if self.settings_.value("prefer_system_ffmpeg") is None:
            self.settings_.setValue("prefer_system_ffmpeg", 0)
        if self.settings_.value("prefer_system_deno") is None:
            self.settings_.setValue("prefer_system_deno", 0)
        if self.settings_.value("invert_to_light_theme") is None:
            self.settings_.setValue("invert_to_light_theme", 0)
        if self.settings_.value("clean_share_link") is None:
            self.settings_.setValue("clean_share_link", 1)
        if self.settings_.value("performance_mode") is None:
            self.settings_.setValue("performance_mode", 0)
        if self.settings_.value("skip_disliked_songs") is None:
            self.settings_.setValue("skip_disliked_songs", 0)
        if self.settings_.value("sponsorblock") is None:
            self.settings_.setValue("sponsorblock", 1)
        if self.settings_.value("win_thumbnail_buttons") is None:
            self.settings_.setValue(
                "win_thumbnail_buttons", 1 if platform.system() == "Windows" else 0
            )
        if self.settings_.value("last_save_lyrics_path") is None:
            self.settings_.setValue("last_save_lyrics_path", os.path.expanduser("~"))
        if self.settings_.value("prefer_system_ytdlp") is None:
            self.settings_.setValue("prefer_system_ytdlp", 0)
        if self.settings_.value("lyrics_dialog_opacity") is None:
            self.settings_.setValue("lyrics_dialog_opacity", 100)
        if self.settings_.value("comments_dialog_opacity") is None:
            self.settings_.setValue("comments_dialog_opacity", 100)
        if self.settings_.value("check_for_updates_at_startup") is None:
            self.settings_.setValue("check_for_updates_at_startup", 1)
        if self.settings_.value("disable_navigation_restrictions") is None:
            self.settings_.setValue("disable_navigation_restrictions", 0)
        if self.settings_.value("block_google_trackers") is None:
            self.settings_.setValue("block_google_trackers", 1)
        if self.settings_.value("shazam_recording_lenght") is None:
            self.settings_.setValue("shazam_recording_lenght", 5)
        if self.settings_.value("identify_as_google_chrome") is None:
            self.settings_.setValue("identify_as_google_chrome", 0)

        self.ad_blocker_setting = int(self.settings_.value("ad_blocker"))
        self.save_last_win_geometry_setting = int(
            self.settings_.value("save_last_win_geometry")
        )
        self.open_last_url_at_startup_setting = int(
            self.settings_.value("open_last_url_at_startup")
        )
        self.last_url_setting = self.settings_.value("last_url")
        self.fullscreen_mode_support_setting = int(
            self.settings_.value("fullscreen_mode_support")
        )
        self.support_animated_scrolling_setting = int(
            self.settings_.value("support_animated_scrolling")
        )
        self.last_win_geometry_setting = self.settings_.value("last_win_geometry")
        self.save_last_zoom_factor_setting = int(
            self.settings_.value("save_last_zoom_factor")
        )
        self.last_zoom_factor_setting = float(self.settings_.value("last_zoom_factor"))
        self.last_download_folder_setting = self.settings_.value("last_download_folder")
        self.discord_rpc_setting = int(self.settings_.value("discord_rpc"))
        self.tray_icon_setting = (
            int(self.settings_.value("tray_icon"))
            if QSystemTrayIcon.isSystemTrayAvailable()
            else 0
        )
        self.hotkey_playback_control_setting = int(
            self.settings_.value("hotkey_playback_control")
        )
        self.only_audio_mode_setting = int(self.settings_.value("only_audio_mode"))
        self.nonstop_music_setting = int(self.settings_.value("nonstop_music"))
        self.hide_toolbar_setting = int(self.settings_.value("hide_toolbar"))
        self.use_hd_thumbnails_setting = int(self.settings_.value("use_hd_thumbnails"))
        self.hide_mini_player_setting = int(self.settings_.value("hide_mini_player"))
        self.use_cookies_setting = str_to_bool(self.settings_.value("use_cookies"))
        self.auto_update_ytdlp_setting = str_to_bool(
            self.settings_.value("auto_update_ytdlp")
        )
        self.maximized_state_setting = int(
            self.settings_.value("maximized_state_setting")
        )
        self.im_not_a_kid_setting = int(self.settings_.value("im_not_a_kid"))
        self.icon_color_setting = int(self.settings_.value("icon_color"))
        self.do_not_save_cookies_setting = int(
            self.settings_.value("do_not_save_cookies")
        )
        self.embed_metadata_setting = int(self.settings_.value("embed_metadata"))
        self.ytdlp_format_setting = int(self.settings_.value("ytdlp_format"))
        self.audd_api_token_setting = self.settings_.value("audd_api_token")
        self.audd_recording_lenght_setting = int(
            self.settings_.value("audd_recording_lenght")
        )
        self.prefer_system_ffmpeg_setting = int(
            self.settings_.value("prefer_system_ffmpeg")
        )
        self.prefer_system_deno_setting = int(
            self.settings_.value("prefer_system_deno")
        )
        self.invert_to_light_theme_setting = int(
            self.settings_.value("invert_to_light_theme")
        )
        self.clean_share_link_setting = int(self.settings_.value("clean_share_link"))
        self.performance_mode_setting = int(self.settings_.value("performance_mode"))
        self.skip_disliked_songs_setting = int(
            self.settings_.value("skip_disliked_songs")
        )
        self.sponsorblock_setting = int(self.settings_.value("sponsorblock"))
        self.win_thumbnail_buttons_setting = int(
            self.settings_.value("win_thumbnail_buttons")
        )
        self.last_save_lyrics_path_setting = self.settings_.value(
            "last_save_lyrics_path"
        )
        self.prefer_system_ytdlp_setting = int(
            self.settings_.value("prefer_system_ytdlp")
        )
        self.lyrics_dialog_opacity_setting = int(
            self.settings_.value("lyrics_dialog_opacity")
        )
        self.comments_dialog_opacity_setting = int(
            self.settings_.value("comments_dialog_opacity")
        )
        self.check_for_updates_at_startup_setting = int(
            self.settings_.value("check_for_updates_at_startup")
        )
        self.disable_navigation_restrictions_setting = int(
            self.settings_.value("disable_navigation_restrictions")
        )
        self.block_google_trackers_setting = int(
            self.settings_.value("block_google_trackers")
        )
        self.shazam_recording_lenght_setting = int(
            self.settings_.value("shazam_recording_lenght")
        )
        self.identify_as_google_chrome_setting = int(
            self.settings_.value("identify_as_google_chrome")
        )

    def configure_window(self):
        setTheme(Theme.DARK) if self.light_theme_setting == 0 else setTheme(Theme.LIGHT)
        setThemeColor("red")

        self.setupUi(self)
        self.setWindowIcon(QIcon(f"{self.icon_folder}/icon.ico"))
        if self.save_last_win_geometry_setting == 1:
            self.setGeometry(self.last_win_geometry_setting)
            if self.maximized_state_setting == 1:
                self.setWindowState(Qt.WindowState.WindowMaximized)
        else:
            self.setGeometry(self.default_geometry)

    def connect_signals(self):
        signal_bus.show_window_sig.connect(self.show_window)
        signal_bus.app_error_sig.connect(self.show_error_message)

    def show_error_message(self, msg, title=None):
        text_view_dialog = TextViewMessageBox(
            f"{title}" if title else "Unexpected error", msg, self
        )
        text_view_dialog.cancelButton.hide()
        text_view_dialog.exec()

    def connect_shortcuts(self):
        self.back_shortcut = QShortcut(QKeySequence("Alt+Left"), self)
        self.back_shortcut.activated.connect(self.back)

        self.forward_shortcut = QShortcut(QKeySequence("Alt+Right"), self)
        self.forward_shortcut.activated.connect(self.forward)

        self.reload_shortcut = QShortcut(QKeySequence("Ctrl+R"), self)
        self.reload_shortcut.activated.connect(self.reload)

        self.stop_shortcut = QShortcut(QKeySequence("Esc"), self)
        self.stop_shortcut.setEnabled(False)
        self.stop_shortcut.activated.connect(self.stop)

        self.go_to_youtube_shortcut = QShortcut(QKeySequence("Ctrl+Y"), self)
        self.go_to_youtube_shortcut.setEnabled(False)
        self.go_to_youtube_shortcut.activated.connect(self.go_to_youtube)

        self.download_song_shortcut = QShortcut(QKeySequence("Ctrl+D"), self)
        self.download_song_shortcut.setEnabled(False)
        self.download_song_shortcut.activated.connect(self.download_song)

        self.download_album_shortcut = QShortcut(QKeySequence("Ctrl+P"), self)
        self.download_album_shortcut.setEnabled(False)
        self.download_album_shortcut.activated.connect(self.download_album)

        self.lyrics_shortcut = QShortcut(QKeySequence("Ctrl+L"), self)
        self.lyrics_shortcut.setEnabled(False)
        self.lyrics_shortcut.activated.connect(self.lyrics)

        self.comments_shortcut = QShortcut(QKeySequence("Ctrl+M"), self)
        self.comments_shortcut.setEnabled(False)
        self.comments_shortcut.activated.connect(self.comments)

        self.audd_shortcut = QShortcut(QKeySequence("Ctrl+U"), self)
        self.audd_shortcut.activated.connect(lambda: self.recognize_music("AudD"))

        self.shazam_shortcut = QShortcut(QKeySequence("Ctrl+H"), self)
        self.shazam_shortcut.activated.connect(lambda: self.recognize_music("Shazam"))

        self.settings_shortcut = QShortcut(QKeySequence("Ctrl+S"), self)
        self.settings_shortcut.activated.connect(self.settings)

        self.hide_toolbar_shortcut = QShortcut(QKeySequence("Ctrl+T"), self)
        self.hide_toolbar_shortcut.activated.connect(self.hide_toolbar)

        self.restart_app_shortcut = QShortcut(QKeySequence("Ctrl+Shift+R"), self)
        self.restart_app_shortcut.activated.connect(self.restart_app)

    def show_splash_screen(self):
        self.splash_screen = SplashScreen(
            self.windowIcon(), self.webview, enableTitleBar=False
        )
        self.splash_screen.setIconSize(QSize(102, 102))
        self.update_splash_screen()

    def update_splash_screen(self):
        if hasattr(self, "splash_screen") and self.splash_screen is not None:
            self.splash_screen.resize(self.size())
            self.splash_screen.raise_()
            self.splash_screen.show()

    def setup_web_engine(self):
        if self.do_not_save_cookies_setting:
            self.webprofile = QWebEngineProfile(self)
        else:
            self.webprofile = QWebEngineProfile("Default", self)
            self.webprofile.setPersistentStoragePath(
                f"{self.data_dir}/QtWebEngine/Default"
            )
            self.webprofile.setCachePath(f"{self.data_dir}/cache/QtWebEngine/Default")

        if self.identify_as_google_chrome_setting == 1:
            hints = self.webprofile.clientHints()
            current_version = hints.fullVersion()
            brands = {
                "Chromium": current_version,
                "Google Chrome": current_version,
                "Not A;Brand": "99",
            }
            hints.setFullVersionList(brands)

        self.webinterceptor = WebEngineUrlRequestInterceptor(self)
        self.webprofile.setUrlRequestInterceptor(self.webinterceptor)

        if self.block_google_trackers_setting == 1:
            self.update_trackers_list()

        webchannel_backend = WebChannelBackend(self)
        self.webchannel = QWebChannel()
        self.webchannel.registerObject("backend", webchannel_backend)

        self.webpage = WebEnginePage(self.webprofile, self)
        self.webpage.setWebChannel(self.webchannel)
        self.webpage.fullScreenRequested.connect(self.on_fullscreen_requested)

        websettings = self.webprofile.settings()
        websettings.setAttribute(
            QWebEngineSettings.WebAttribute.FullScreenSupportEnabled,
            self.fullscreen_mode_support_setting,
        )
        websettings.setAttribute(
            QWebEngineSettings.WebAttribute.ScrollAnimatorEnabled,
            self.support_animated_scrolling_setting,
        )

        self.webview = WebEngineView(self)
        self.webview.setPage(self.webpage)
        self.webview.urlChanged.connect(self.on_url_changed)
        self.webview.loadProgress.connect(self.on_load_progress)
        self.webview.loadStarted.connect(self.on_load_started)

        self.pending_seek = None
        start_url = self.default_home_url
        if self.open_last_url_at_startup_setting == 1:
            video_id = self.settings_.value("last_video_id")
            if video_id:
                start_url = f"https://music.youtube.com/watch?v={quote(video_id)}"
                playlist_id = self.settings_.value("last_playlist_id")
                if playlist_id:
                    start_url += f"&list={quote(playlist_id)}"
                last_time = int(float(self.settings_.value("last_time")))
                if last_time > 0:
                    start_url += f"&t={last_time}"
                self.pending_seek = video_id
        self.webview.load(QUrl(start_url))

        if self.save_last_zoom_factor_setting == 1:
            self.webview.setZoomFactor(self.last_zoom_factor_setting)

    def create_actions(self):
        self.exit_full_screen_action = Action("Exit full screen", shortcut="Esc")
        self.exit_full_screen_action.setIcon(
            recolor_icon(
                f"{self.icon_folder}/exit_full_screen.png", self.light_theme_setting
            )
        )
        self.exit_full_screen_action.triggered.connect(self.exit_full_screen)

        self.back_action = Action("Back", shortcut="Alt+Left")
        self.back_action.setIcon(
            recolor_icon(f"{self.icon_folder}/left.png", self.light_theme_setting)
        )
        self.back_action.setEnabled(False)
        self.back_action.triggered.connect(self.back)

        self.forward_action = Action("Forward", shortcut="Alt+Right")
        self.forward_action.setIcon(
            recolor_icon(f"{self.icon_folder}/right.png", self.light_theme_setting)
        )
        self.forward_action.setEnabled(False)
        self.forward_action.triggered.connect(self.forward)

        self.reload_action = Action("Reload", shortcut="Ctrl+R")
        self.reload_action.setIcon(
            recolor_icon(f"{self.icon_folder}/reload.png", self.light_theme_setting)
        )
        self.reload_action.triggered.connect(self.reload)

        self.go_to_youtube_action = MultiAction()

        self.musicbrainz_action = MultiAction()

        self.spotify_action = MultiAction()

        self.apple_music_action = MultiAction()

        self.tidal_action = MultiAction()

        self.amazon_music_action = MultiAction()

        self.deezer_action = MultiAction()

        self.download_song_action = Action("Song", shortcut="Ctrl+D")
        self.download_song_action.setIcon(
            recolor_icon(f"{self.icon_folder}/song.png", self.light_theme_setting)
        )
        self.download_song_action.setEnabled(False)
        self.download_song_action.triggered.connect(self.download_song)

        self.download_album_action = Action("Album", shortcut="Ctrl+P")
        self.download_album_action.setIcon(
            recolor_icon(f"{self.icon_folder}/album.png", self.light_theme_setting)
        )
        self.download_album_action.setEnabled(False)
        self.download_album_action.triggered.connect(self.download_album)

        self.lyrics_action = Action("Lyrics...", shortcut="Ctrl+L")
        self.lyrics_action.setIcon(
            recolor_icon(f"{self.icon_folder}/lyrics.png", self.light_theme_setting)
        )
        self.lyrics_action.setEnabled(False)
        self.lyrics_action.triggered.connect(self.lyrics)

        self.comments_action = Action("Comments...", shortcut="Ctrl+M")
        self.comments_action.setIcon(
            recolor_icon(f"{self.icon_folder}/comments.png", self.light_theme_setting)
        )
        self.comments_action.setEnabled(False)
        self.comments_action.triggered.connect(self.comments)

        self.audd_action = MultiAction()

        self.shazam_action = MultiAction()

        self.restart_app_action = Action("Restart app", shortcut="Ctrl+Shift+R")
        self.restart_app_action.setIcon(
            recolor_icon(f"{self.icon_folder}/restart.png", self.light_theme_setting)
        )
        self.restart_app_action.triggered.connect(self.restart_app)

        self.settings_action = Action("Settings...", shortcut="Ctrl+S")
        self.settings_action.setIcon(
            recolor_icon(f"{self.icon_folder}/settings.png", self.light_theme_setting)
        )
        self.settings_action.triggered.connect(self.settings)

        self.bug_report_action = Action("Bug report")
        self.bug_report_action.setIcon(
            recolor_icon(f"{self.icon_folder}/bug.png", self.light_theme_setting)
        )
        self.bug_report_action.triggered.connect(self.bug_report)

        self.visit_github_action = QAction("Visit GitHub", self)
        self.visit_github_action.setIcon(QIcon(f"{self.icon_folder}/github.png"))
        self.visit_github_action.triggered.connect(self.visit_github)

        self.icons_by_icons8_action = QAction("Icons by Icons8", self)
        self.icons_by_icons8_action.setIcon(QIcon(f"{self.icon_folder}/icons8.png"))
        self.icons_by_icons8_action.triggered.connect(self.icons_by_icons8)

        self.by_deeffest_action = QAction("by deeffest, 2024-2026", self)
        self.by_deeffest_action.setIcon(QIcon(f"{self.icon_folder}/deeffest.png"))
        self.by_deeffest_action.triggered.connect(self.by_deeffest)

        self.hide_toolbar_action = MultiAction()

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

        self.copy_url_action = Action("Copy URL")
        self.copy_url_action.setIcon(
            recolor_icon(f"{self.icon_folder}/copy_url.png", self.light_theme_setting)
        )
        self.copy_url_action.triggered.connect(self.copy_url)

        self.open_url_in_browser_action = Action("Open URL in browser", self)
        self.open_url_in_browser_action.setIcon(
            recolor_icon(
                f"{self.icon_folder}/open_in_browser.png", self.light_theme_setting
            )
        )
        self.open_url_in_browser_action.triggered.connect(self.open_url_in_browser)

        self.skip_video_ads_action = Action("Skip video ads")
        self.skip_video_ads_action.setIcon(QIcon(f"{self.icon_folder}/adblock.png"))
        self.skip_video_ads_action.setCheckable(True)
        self.skip_video_ads_action.setChecked(bool(self.ad_blocker_setting))

        self.audio_only_mode_action = Action("Audio-only mode")
        self.audio_only_mode_action.setIcon(QIcon(f"{self.icon_folder}/audio_only.png"))
        self.audio_only_mode_action.setCheckable(True)
        self.audio_only_mode_action.setChecked(bool(self.only_audio_mode_setting))

        self.nonstop_music_action = Action("Non-stop music")
        self.nonstop_music_action.setIcon(
            QIcon(f"{self.icon_folder}/nonstop_music.png")
        )
        self.nonstop_music_action.setCheckable(True)
        self.nonstop_music_action.setChecked(bool(self.nonstop_music_setting))

        self.hide_mini_player_action = Action("Hide mini player")
        self.hide_mini_player_action.setIcon(
            QIcon(f"{self.icon_folder}/hide_mini_player.png")
        )
        self.hide_mini_player_action.setCheckable(True)
        self.hide_mini_player_action.setChecked(bool(self.hide_mini_player_setting))

        self.im_not_a_kid_action = Action("I'm not a kid!")
        self.im_not_a_kid_action.setIcon(QIcon(f"{self.icon_folder}/im_not_a_kid.png"))
        self.im_not_a_kid_action.setCheckable(True)
        self.im_not_a_kid_action.setChecked(bool(self.im_not_a_kid_setting))

        self.invert_to_light_theme_action = Action("Invert to light theme")
        self.invert_to_light_theme_action.setIcon(
            QIcon(f"{self.icon_folder}/invert_to_light_theme.png")
        )
        self.invert_to_light_theme_action.setCheckable(True)
        self.invert_to_light_theme_action.setChecked(
            bool(self.invert_to_light_theme_setting)
        )

        self.clean_share_link_action = Action("Clean share link")
        self.clean_share_link_action.setIcon(
            QIcon(f"{self.icon_folder}/clean_share_link.png")
        )
        self.clean_share_link_action.setCheckable(True)
        self.clean_share_link_action.setChecked(bool(self.clean_share_link_setting))

        self.performance_mode_action = Action("Performance mode")
        self.performance_mode_action.setIcon(
            QIcon(f"{self.icon_folder}/performance_mode.png")
        )
        self.performance_mode_action.setCheckable(True)
        self.performance_mode_action.setChecked(bool(self.performance_mode_setting))

        self.skip_disliked_songs_action = Action("Skip disliked songs")
        self.skip_disliked_songs_action.setIcon(
            QIcon(f"{self.icon_folder}/skip_disliked_songs.png")
        )
        self.skip_disliked_songs_action.setCheckable(True)
        self.skip_disliked_songs_action.setChecked(
            bool(self.skip_disliked_songs_setting)
        )

        self.sponsorblock_action = Action("SponsorBlock")
        self.sponsorblock_action.setIcon(QIcon(f"{self.icon_folder}/sponsorblock.png"))
        self.sponsorblock_action.setCheckable(True)
        self.sponsorblock_action.setChecked(bool(self.sponsorblock_setting))

    def create_submenus(self):
        self.search_on_menu = self.create_search_on_menu()

        self.download_menu = RoundMenu("Download")
        self.download_menu.setIcon(
            recolor_icon(f"{self.icon_folder}/download.png", self.light_theme_setting)
        )
        self.download_menu.addAction(self.download_song_action)
        self.download_menu.addAction(self.download_album_action)

        self.recognize_music_menu = self.create_recognize_music_menu()

        self.plugins_menu = CheckableMenu("Plugins")
        self.plugins_menu.setIcon(
            recolor_icon(f"{self.icon_folder}/plugins.png", self.light_theme_setting)
        )
        self.plugins_menu.addAction(self.skip_video_ads_action)
        self.plugins_menu.addAction(self.audio_only_mode_action)
        self.plugins_menu.addAction(self.nonstop_music_action)
        self.plugins_menu.addAction(self.hide_mini_player_action)
        self.plugins_menu.addAction(self.im_not_a_kid_action)
        self.plugins_menu.addAction(self.invert_to_light_theme_action)
        self.plugins_menu.addAction(self.clean_share_link_action)
        self.plugins_menu.addAction(self.performance_mode_action)
        self.plugins_menu.addAction(self.skip_disliked_songs_action)
        self.plugins_menu.addAction(self.sponsorblock_action)

        self.about_menu = self.create_about_menu()

    def create_context_menus(self):
        self.main_menu = RoundMenu()
        self.main_menu.addAction(self.exit_full_screen_action)
        self.main_menu.setActionVisible(self.exit_full_screen_action, False)
        self.main_menu.addSeparator()
        self.main_menu.addAction(self.back_action)
        self.main_menu.addAction(self.forward_action)
        self.main_menu.addAction(self.reload_action)
        self.main_menu.addSeparator()
        self.go_to_youtube_action.add(
            self.main_menu, self.create_go_to_youtube_action()
        )
        self.main_menu.addMenu(self.search_on_menu)
        self.main_menu.addSeparator()
        self.main_menu.addMenu(self.download_menu)
        self.main_menu.addAction(self.lyrics_action)
        self.main_menu.addAction(self.comments_action)
        self.main_menu.addMenu(self.recognize_music_menu)
        self.main_menu.addAction(self.restart_app_action)
        self.main_menu.addSeparator()
        self.main_menu.addAction(self.settings_action)
        self.main_menu.addMenu(self.plugins_menu)
        self.main_menu.addSeparator()
        self.main_menu.addAction(self.bug_report_action)
        self.main_menu.addMenu(self.about_menu)
        self.main_menu.addSeparator()
        self.hide_toolbar_action.add(self.main_menu, self.create_hide_toolbar_action())

        self.see_more_menu = RoundMenu()
        self.go_to_youtube_action.add(
            self.see_more_menu, self.create_go_to_youtube_action()
        )
        self.see_more_menu.addMenu(self.create_search_on_menu())
        self.see_more_menu.addSeparator()
        self.see_more_menu.addMenu(self.create_recognize_music_menu())
        self.see_more_menu.addAction(self.restart_app_action)
        self.see_more_menu.addSeparator()
        self.see_more_menu.addAction(self.bug_report_action)
        self.see_more_menu.addMenu(self.create_about_menu())
        self.see_more_menu.addSeparator()
        self.hide_toolbar_action.add(
            self.see_more_menu, self.create_hide_toolbar_action()
        )

        self.url_menu = RoundMenu()
        self.url_menu.addAction(self.copy_url_action)
        self.url_menu.addAction(self.open_url_in_browser_action)

    def configure_ui_elements(self):
        self.back_tbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/left.png", self.light_theme_setting)
        )
        self.back_tbutton.setEnabled(False)
        self.back_tbutton.clicked.connect(self.back)

        self.forward_tbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/right.png", self.light_theme_setting)
        )
        self.forward_tbutton.setEnabled(False)
        self.forward_tbutton.clicked.connect(self.forward)

        self.reload_tbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/reload.png", self.light_theme_setting)
        )
        self.reload_tbutton.clicked.connect(self.reload)

        self.update_url_label(self.current_url)
        self.url_label.customContextMenuRequested.disconnect()
        self.url_label.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.url_label.customContextMenuRequested.connect(self.show_url_menu)
        self.url_label.installEventFilter(self)

        self.download_ddtbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/download.png", self.light_theme_setting)
        )
        self.download_ddtbutton.setMenu(self.download_menu)

        self.lyrics_tbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/lyrics.png", self.light_theme_setting)
        )
        self.lyrics_tbutton.setEnabled(False)
        self.lyrics_tbutton.clicked.connect(self.lyrics)

        self.comments_tbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/comments.png", self.light_theme_setting)
        )
        self.comments_tbutton.setEnabled(False)
        self.comments_tbutton.clicked.connect(self.comments)

        self.plugins_ddtbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/plugins.png", self.light_theme_setting)
        )
        self.plugins_ddtbutton.setMenu(self.plugins_menu)

        self.settings_ddtbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/settings.png", self.light_theme_setting)
        )
        self.settings_ddtbutton.clicked.connect(self.settings)

        self.see_more_ddtbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/see_more.png", self.light_theme_setting)
        )
        self.see_more_ddtbutton.setMenu(self.see_more_menu)

        self.back_tbutton.installEventFilter(
            ToolTipFilter(self.back_tbutton, 300, ToolTipPosition.BOTTOM)
        )
        self.forward_tbutton.installEventFilter(
            ToolTipFilter(self.forward_tbutton, 300, ToolTipPosition.BOTTOM)
        )
        self.reload_tbutton.installEventFilter(
            ToolTipFilter(self.reload_tbutton, 300, ToolTipPosition.BOTTOM)
        )
        self.url_label.installEventFilter(
            ToolTipFilter(self.url_label, 300, ToolTipPosition.BOTTOM)
        )
        self.download_ddtbutton.installEventFilter(
            ToolTipFilter(self.download_ddtbutton, 300, ToolTipPosition.BOTTOM)
        )
        self.lyrics_tbutton.installEventFilter(
            ToolTipFilter(self.lyrics_tbutton, 300, ToolTipPosition.BOTTOM)
        )
        self.comments_tbutton.installEventFilter(
            ToolTipFilter(self.comments_tbutton, 300, ToolTipPosition.BOTTOM)
        )
        self.settings_ddtbutton.installEventFilter(
            ToolTipFilter(self.settings_ddtbutton, 300, ToolTipPosition.BOTTOM)
        )
        self.plugins_ddtbutton.installEventFilter(
            ToolTipFilter(self.plugins_ddtbutton, 300, ToolTipPosition.BOTTOM)
        )
        self.see_more_ddtbutton.installEventFilter(
            ToolTipFilter(self.see_more_ddtbutton, 300, ToolTipPosition.BOTTOM)
        )

        self.ToolBar.installEventFilter(self)
        if self.hide_toolbar_setting == 1:
            QTimer.singleShot(0, lambda: self.ToolBar.hide())

        self.MainLayout.addWidget(self.webview)

    def delete_all_cookies(self):
        cookie_store = self.webprofile.cookieStore()
        cookie_store.deleteAllCookies()

    def lyrics(self):
        if self.lyrics_dialog is not None:
            self.lyrics_dialog.activateWindow()
        else:
            self.lyrics_dialog = LyricsDialog(self)
            self.lyrics_dialog.show()

    def comments(self):
        if self.video_id in self.comments_dialogs:
            dialog = self.comments_dialogs[self.video_id]
            dialog.activateWindow()
        else:
            if not self.comments_dialogs:
                self.toggle_script(
                    "comments_dialog.js",
                    True,
                    run_at=1,
                    config={
                        "light_theme": self.light_theme_setting,
                        "video_id": self.video_id,
                    },
                )
            self.comments_dialog = CommentsDialog(self.video_id, self)
            self.comments_dialogs[self.video_id] = self.comments_dialog
            self.comments_dialog.destroyed.connect(
                lambda obj, vid=self.video_id: self.on_comments_destroyed(vid)
            )
            self.comments_dialog.show()

    def on_comments_destroyed(self, video_id):
        self.comments_dialogs.pop(video_id, None)
        if not self.comments_dialogs:
            self.toggle_script("comments_dialog.js", False)

    def settings(self):
        if self.settings_dialog is not None:
            self.settings_dialog.activateWindow()
        else:
            self.settings_dialog = SettingsDialog(self)
            self.settings_dialog.show()

    def restart_app(self):
        msg_box = None

        if self.song_state == "Playing":
            msg_box = MessageBox(
                "Restart confirmation",
                (
                    "Restarting now will stop the current playback and "
                    "close the application.\n"
                    "Do you want to restart now?"
                ),
                self,
            )
            msg_box.yesButton.setText("Restart")
        if not msg_box or msg_box.exec():
            self.is_restarting = True

            QProcess.startDetached(sys.executable, sys.argv)
            QApplication.quit()

    def remove_tool_from_device(self, tool):
        try:
            if tool == "yt-dlp":
                os.remove(self.ytdlp_path)
                os.remove(self.cookies_txt)
            elif tool == "FFmpeg":
                os.remove(self.ffmpeg_path)
            elif tool == "Deno":
                os.remove(self.deno_path)
        except Exception as e:
            logging.error(f"Failed to remove {tool} from device: {e}")

    def check_tool_availability(self, tool):
        if tool == "yt-dlp":
            return os.path.isfile(self.ytdlp_path)
        elif tool == "FFmpeg":
            return os.path.isfile(self.ffmpeg_path)
        elif tool == "Deno":
            return os.path.isfile(self.deno_path)

    def copy_url(self):
        copy_text(self.current_url)

    def open_url_in_browser(self):
        open_url(self.current_url)

    def show_url_menu(self, pos):
        def reset_hover():
            self.url_label.setAttribute(Qt.WidgetAttribute.WA_UnderMouse, False)
            self.url_label.style().unpolish(self.url_label)
            self.url_label.style().polish(self.url_label)
            self.url_label.update()

        self.url_menu.exec(self.url_label.mapToGlobal(pos))
        QTimer.singleShot(0, reset_hover)

    def show_enter_url_dialog(self):
        dialog = InputMessageBox("Enter URL", parent=self)
        dialog.line_edit.setPlaceholderText(
            "Enter the URL for a song, album, podcast, etc."
        )
        dialog.yesButton.setText("Go")
        if dialog.exec():
            url = dialog.line_edit.text().strip()
            if url and url != self.current_url:
                self.webview.setUrl(QUrl.fromUserInput(url))

    def create_hide_toolbar_action(self):
        action = Action("Hide toolbar", shortcut="Ctrl+T")
        action.setIcon(
            recolor_icon(
                f"{self.icon_folder}/hide_toolbar.png", self.light_theme_setting
            )
        )
        action.triggered.connect(self.hide_toolbar)
        return action

    def create_shazam_action(self):
        action = Action("Shazam API", shortcut="Ctrl+H")
        action.setIcon(QIcon(f"{self.icon_folder}/shazam.png"))
        action.triggered.connect(lambda: self.recognize_music("Shazam"))
        return action

    def create_audd_action(self):
        action = Action("AudD API", shortcut="Ctrl+U")
        action.setIcon(QIcon(f"{self.icon_folder}/audd.png"))
        action.triggered.connect(lambda: self.recognize_music("AudD"))
        return action

    def create_deezer_action(self):
        action = Action("Deezer")
        action.setIcon(QIcon(f"{self.icon_folder}/deezer.png"))
        action.setEnabled(False)
        action.triggered.connect(lambda: self.search_on("Deezer"))
        return action

    def create_amazon_music_action(self):
        action = Action("Amazon Music")
        action.setIcon(QIcon(f"{self.icon_folder}/amazon_music.png"))
        action.setEnabled(False)
        action.triggered.connect(lambda: self.search_on("Amazon Music"))
        return action

    def create_tidal_action(self):
        action = Action("Tidal")
        action.setIcon(QIcon(f"{self.icon_folder}/tidal.png"))
        action.setEnabled(False)
        action.triggered.connect(lambda: self.search_on("Tidal"))
        return action

    def create_apple_music_action(self):
        action = Action("Apple Music US")
        action.setIcon(QIcon(f"{self.icon_folder}/apple_music.png"))
        action.setEnabled(False)
        action.triggered.connect(lambda: self.search_on("Apple Music US"))
        return action

    def create_spotify_action(self):
        action = Action("Spotify")
        action.setIcon(QIcon(f"{self.icon_folder}/spotify.png"))
        action.setEnabled(False)
        action.triggered.connect(lambda: self.search_on("Spotify"))
        return action

    def create_musicbrainz_action(self):
        action = Action("MusicBrainz")
        action.setIcon(QIcon(f"{self.icon_folder}/musicbrainz.png"))
        action.setEnabled(False)
        action.triggered.connect(lambda: self.search_on("MusicBrainz"))
        return action

    def create_go_to_youtube_action(self):
        action = Action("Go to YouTube", shortcut="Ctrl+Y")
        action.setIcon(
            recolor_icon(f"{self.icon_folder}/open.png", self.light_theme_setting)
        )
        action.setEnabled(False)
        action.triggered.connect(self.go_to_youtube)
        return action

    def create_search_on_menu(self):
        menu = RoundMenu("Search on")
        menu.setIcon(
            recolor_icon(f"{self.icon_folder}/search.png", self.light_theme_setting)
        )

        self.musicbrainz_action.add(menu, self.create_musicbrainz_action())
        self.spotify_action.add(menu, self.create_spotify_action())
        self.apple_music_action.add(menu, self.create_apple_music_action())
        self.tidal_action.add(menu, self.create_tidal_action())
        self.amazon_music_action.add(menu, self.create_amazon_music_action())
        self.deezer_action.add(menu, self.create_deezer_action())
        return menu

    def create_recognize_music_menu(self):
        menu = RoundMenu("Recognize music", self)
        menu.setIcon(
            recolor_icon(
                f"{self.icon_folder}/recognize_music.png", self.light_theme_setting
            )
        )
        self.audd_action.add(menu, self.create_audd_action())
        self.shazam_action.add(menu, self.create_shazam_action())
        return menu

    def create_about_menu(self):
        menu = RoundMenu("About")
        menu.setIcon(
            recolor_icon(f"{self.icon_folder}/about.png", self.light_theme_setting)
        )

        card = AboutCard(
            f"{self.icon_folder}/logo.png",
            self.display_name,
            f"Version: {self.version}",
            self,
        )
        card.setFixedSize(card.sizeHint())

        menu.addWidget(card, selectable=False)
        menu.addSeparator()
        menu.addAction(self.visit_github_action)
        menu.addAction(self.icons_by_icons8_action)
        menu.addAction(self.by_deeffest_action)
        return menu

    def recognize_music(self, service):
        self.audd_action.setEnabled(False)
        self.audd_shortcut.setEnabled(False)
        self.shazam_action.setEnabled(False)
        self.shazam_shortcut.setEnabled(False)

        if service == "AudD":
            duration = self.audd_recording_lenght_setting
        elif service == "Shazam":
            duration = self.shazam_recording_lenght_setting

        self.music_recognizer_thread = MusicRecognizerThread(service, duration, self)
        self.music_recognizer_thread.recording_audio_from_pc.connect(
            self.on_recording_audio_from_pc
        )
        self.music_recognizer_thread.recording_audio_from_pc_success.connect(
            self.on_recording_audio_from_pc_success
        )
        self.music_recognizer_thread.recognizing_via_audd_api.connect(
            self.on_recognizing_via_audd_api
        )
        self.music_recognizer_thread.recognizing_via_audd_api_error.connect(
            self.on_recognizing_via_audd_api_error
        )
        self.music_recognizer_thread.recognizing_via_audd_api_success.connect(
            self.on_recognizing_via_audd_api_success
        )
        self.music_recognizer_thread.recognizing_via_shazam_api.connect(
            self.on_recognizing_via_shazam_api
        )
        self.music_recognizer_thread.recognizing_via_shazam_api_error.connect(
            self.on_recognizing_via_shazam_api_error
        )
        self.music_recognizer_thread.recognizing_via_shazam_api_success.connect(
            self.on_recognizing_via_shazam_api_success
        )
        self.music_recognizer_thread.finished.connect(self.on_recognizing_finish)
        self.music_recognizer_thread.start()

    def show_recognizing_state_tooltip(self, title, content):
        def calculate_tooltip_pos(
            parent_widget,
            tooltip_widget,
            margin=20,
            top_offset=63 if self.hide_toolbar_setting == 0 else 20,
        ):
            parent_width = parent_widget.width()
            parent_height = parent_widget.height()

            tooltip_width = tooltip_widget.width()
            tooltip_height = tooltip_widget.height()

            x = parent_width - tooltip_width - margin
            y = top_offset

            if x < 0:
                x = 0
            if y < 0:
                y = 0
            if x + tooltip_width > parent_width:
                x = parent_width - tooltip_width
            if y + tooltip_height > parent_height:
                y = parent_height - tooltip_height

            return QPoint(x, y)

        self.recognizing_state_tool_tip = StateToolTip(title, content, self)
        pos = calculate_tooltip_pos(self, self.recognizing_state_tool_tip)
        self.recognizing_state_tool_tip.move(pos)
        self.recognizing_state_tool_tip.show()

    def hide_recognizing_state_tooltip(self):
        if self.recognizing_state_tool_tip is not None:
            self.recognizing_state_tool_tip.setState(True)
            self.recognizing_state_tool_tip = None

    def on_recording_audio_from_pc(self):
        self.show_recognizing_state_tooltip("Recording audio from PC", "Please wait...")

    def on_recording_audio_from_pc_success(self):
        self.hide_recognizing_state_tooltip()

    def on_recognizing_via_audd_api(self):
        self.show_recognizing_state_tooltip(
            "Recognizing via AudD API", "Please wait..."
        )

    def on_recognizing_via_shazam_api(self):
        self.show_recognizing_state_tooltip(
            "Recognizing via Shazam API", "Please wait..."
        )

    def on_recognizing_via_audd_api_error(self, code, msg, service):
        self.hide_recognizing_state_tooltip()

        info_bar = InfoBar.error(
            title=f"Error code: {code}",
            content="Recognize music failed!",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.BOTTOM,
            duration=-1,
            parent=self,
        )

        button = PushButton(
            recolor_icon(f"{self.icon_folder}/show.png", self.light_theme_setting),
            "Show error",
            self,
        )
        button.clicked.connect(
            lambda: self.show_recognize_error(msg, service, info_bar)
        )
        info_bar.addWidget(button)

    def on_recognizing_via_shazam_api_error(self, code, msg, service):
        self.hide_recognizing_state_tooltip()

        info_bar = InfoBar.error(
            title=f"Error code: {code}",
            content="Recognize music failed!",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.BOTTOM,
            duration=-1,
            parent=self,
        )

        button = PushButton(
            recolor_icon(f"{self.icon_folder}/show.png", self.light_theme_setting),
            "Show error",
            self,
        )
        button.clicked.connect(
            lambda: self.show_recognize_error(msg, service, info_bar)
        )
        info_bar.addWidget(button)

    def on_recognizing_via_audd_api_success(self, author, title):
        self.hide_downloading_state_tooltip()

        info_bar = InfoBar.success(
            title=f"{author} - {title}",
            content="Recognize music successfully!",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.BOTTOM,
            duration=-1,
            parent=self,
        )

        button = PushButton(
            recolor_icon(f"{self.icon_folder}/search.png", self.light_theme_setting),
            "Search song",
            self,
        )
        button.clicked.connect(lambda: self.search_song(f"{author} {title}", info_bar))
        info_bar.addWidget(button)

    def on_recognizing_via_shazam_api_success(self, author, title):
        self.hide_downloading_state_tooltip()

        info_bar = InfoBar.success(
            title=f"{author} - {title}",
            content="Recognize music successfully!",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.BOTTOM,
            duration=-1,
            parent=self,
        )

        button = PushButton(
            recolor_icon(f"{self.icon_folder}/search.png", self.light_theme_setting),
            "Search song",
            self,
        )
        button.clicked.connect(lambda: self.search_song(f"{author} {title}", info_bar))
        info_bar.addWidget(button)

    def show_recognize_error(self, msg, service, info_bar):
        info_bar.close()

        QTimer.singleShot(
            0, lambda: self.show_error_message(msg, f"{service} API error")
        )

    def search_song(self, query, info_bar):
        info_bar.close()

        js = f"({self.read_script('search.js')})({json.dumps(query)})"

        def after_insert(_):
            QTest.keyClick(self.webview.focusProxy(), Qt.Key.Key_Return)

        if is_valid_ytmusic_url(self.current_url):
            self.webpage.runJavaScript(js, after_insert)
        else:
            self.webview.setUrl(
                QUrl(f"https://music.youtube.com/search?q={quote(query, safe='')}")
            )

    def on_recognizing_finish(self):
        self.music_recognizer_thread = None
        self.hide_recognizing_state_tooltip()

        self.audd_action.setEnabled(True)
        self.audd_shortcut.setEnabled(True)
        self.shazam_action.setEnabled(True)
        self.shazam_shortcut.setEnabled(True)

    def toggle_script(self, filenames, enabled, source=None, run_at=0, config=None):
        def inject_script(name, source, script_run_at):
            script = QWebEngineScript()
            script.setName(name)
            script.setSourceCode(source)
            script.setInjectionPoint(
                QWebEngineScript.InjectionPoint.DocumentCreation
                if script_run_at
                else QWebEngineScript.InjectionPoint.DocumentReady
            )
            script.setWorldId(QWebEngineScript.ScriptWorldId.MainWorld)
            script.setRunsOnSubFrames(False)
            return script

        if isinstance(filenames, str):
            filenames = [filenames]
        scripts = self.webpage.profile().scripts()

        for item in filenames:
            filename, script_run_at = (item, run_at) if isinstance(item, str) else item
            for script in scripts.find(filename):
                scripts.remove(script)
            if enabled:
                src = source or self.read_script(filename)
                if config is not None:
                    src = f"({src.strip().rstrip(';')})({json.dumps(config)});"
                scripts.insert(inject_script(filename, src, script_run_at))

    def activate_plugins(self):
        file = QFile(":/qtwebchannel/qwebchannel.js")
        if file.open(QIODevice.OpenModeFlag.ReadOnly | QIODevice.OpenModeFlag.Text):
            stream = QTextStream(file)
            self.toggle_script("qwebchannel.js", True, stream.readAll(), run_at=1)
            file.close()

        self.toggle_script("trustedtypes.js", True, run_at=1)
        self.toggle_script("greasemonkey.js", True, run_at=1)
        self.toggle_script("ytmusic_observer.js", True)
        if self.ad_blocker_setting == 1:
            self.toggle_script("skip_video_ads.js", True)
        if self.only_audio_mode_setting == 1:
            self.toggle_script(["audio_only_mode.js", ("block_video.js", 1)], True)
        if self.nonstop_music_setting == 1:
            self.toggle_script("non_stop_music.js", True)
        if self.hide_mini_player_setting == 1:
            self.toggle_script("hide_mini_player.js", True)
        if self.im_not_a_kid_setting == 1:
            self.toggle_script("im_not_a_kid.js", True)
        if self.invert_to_light_theme_setting == 1:
            self.toggle_script("invert_to_light_theme.js", True)
        if self.clean_share_link_setting == 1:
            self.toggle_script("clean_share_link.js", True)
        if self.performance_mode_setting == 1:
            self.toggle_script("performance_mode.js", True)
        if self.skip_disliked_songs_setting == 1:
            self.toggle_script("skip_disliked_songs.js", True)
        if self.sponsorblock_setting == 1:
            self.toggle_script("sponsorblock.js", True)

    def activate_custom_plugins(self):
        plugin_locations = [
            os.path.join(self.current_dir, "plugins"),
            self.plugins_dir,
        ]

        seen_plugins = set()

        for plugins_dir in plugin_locations:
            if not os.path.isdir(plugins_dir):
                continue

            js_files = sorted(f for f in os.listdir(plugins_dir) if f.endswith(".js"))

            for filename in js_files:
                if filename in seen_plugins:
                    continue

                filepath = os.path.join(plugins_dir, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        source = f.read()
                except Exception as e:
                    logging.error(
                        f"Failed to load custom plugin '{filename}': {str(e)}"
                    )
                    continue

                self.toggle_script(f"custom_{filename}", True, source)

                action = Action(filename)
                action.setEnabled(False)
                self.plugins_menu.addAction(action)

                seen_plugins.add(filename)

    def connect_actions(self):
        self.skip_video_ads_action.toggled.connect(
            lambda checked: self.toggle_script("skip_video_ads.js", checked)
        )
        self.audio_only_mode_action.toggled.connect(
            lambda checked: self.toggle_script(
                ["audio_only_mode.js", "block_video.js"], checked
            )
        )
        self.nonstop_music_action.toggled.connect(
            lambda checked: self.toggle_script("non_stop_music.js", checked)
        )
        self.hide_mini_player_action.toggled.connect(
            lambda checked: self.toggle_script("hide_mini_player.js", checked)
        )
        self.im_not_a_kid_action.toggled.connect(
            lambda checked: self.toggle_script("im_not_a_kid.js", checked)
        )
        self.invert_to_light_theme_action.toggled.connect(
            lambda checked: self.toggle_script("invert_to_light_theme.js", checked)
        )

    def create_win_thumbnail_buttons(self):
        if platform.system() == "Windows" and self.win_thumbnail_buttons_setting == 1:
            self.taskbar = TaskbarAPI()

    def update_trackers_list(self):
        self.trackers_list_updater_thread = TrackersListUpdater(self)
        self.trackers_list_updater_thread.trackers_list_updated.connect(
            self.on_trackers_list_updated
        )
        self.trackers_list_updater_thread.start()

    def on_trackers_list_updated(self, domains):
        self.trackers_list_updater_thread = None
        self.webinterceptor.blocked_domains = set(domains)

    def on_load_progress(self, progress):
        if progress > 70:
            self.reload_tbutton.setToolTip("Reload")
            self.reload_tbutton.setIcon(
                recolor_icon(f"{self.icon_folder}/reload.png", self.light_theme_setting)
            )
            self.reload_tbutton.clicked.disconnect()
            self.reload_tbutton.clicked.connect(self.reload)

            self.reload_action.setText("Reload")
            self.reload_action.setShortcut("Ctrl+R")
            self.reload_action.setIcon(
                recolor_icon(f"{self.icon_folder}/reload.png", self.light_theme_setting)
            )
            self.reload_action.triggered.disconnect()
            self.reload_action.triggered.connect(self.reload)

            self.stop_shortcut.setEnabled(False)

            if self.splash_screen is not None:
                self.close_splash_screen()
                if self.check_for_updates_at_startup_setting == 1:
                    self.check_updates()

    def on_load_started(self):
        self.reload_tbutton.setToolTip("Stop")
        self.reload_tbutton.setIcon(
            recolor_icon(f"{self.icon_folder}/close.png", self.light_theme_setting)
        )
        self.reload_tbutton.clicked.disconnect()
        self.reload_tbutton.clicked.connect(self.stop)

        self.reload_action.setText("Stop")
        self.reload_action.setShortcut("Esc")
        self.reload_action.setIcon(
            recolor_icon(f"{self.icon_folder}/close.png", self.light_theme_setting)
        )
        self.reload_action.triggered.disconnect()
        self.reload_action.triggered.connect(self.stop)

        self.stop_shortcut.setEnabled(True)

    def close_splash_screen(self):
        self.splash_screen.deleteLater()
        self.splash_screen = None

    def check_updates(self):
        self.update_checker_thread = UpdateChecker(self)
        self.update_checker_thread.update_checked.connect(self.on_update_checked)
        self.update_checker_thread.start()

    def on_update_checked(self, last_version, title, whats_new, last_release_url):
        self.update_checker_thread = None

        if pkg_version.parse(self.version) < pkg_version.parse(last_version):
            msg_box = MessageBox(title, whats_new, self)
            msg_box.yesButton.setText("Download")
            msg_box.cancelButton.setText("Later")
            if msg_box.exec():
                open_url(last_release_url)
                self.force_exit = True
                self.close()

    def on_fullscreen_requested(self, request):
        if not self.isFullScreen():
            if self.isMaximized():
                self.maximized_state_setting = 1
            else:
                self.maximized_state_setting = 0
                self.last_win_geometry_setting = self.geometry()
                self.settings_.setValue(
                    "last_win_geometry", self.last_win_geometry_setting
                )
            self.ToolBar.hide()
            self.showFullScreen()
            self.main_menu.setActionVisible(self.exit_full_screen_action, True)
        else:
            if self.hide_toolbar_setting == 0:
                self.ToolBar.show()
            if self.maximized_state_setting == 1:
                self.maximized_state_setting = 0
                self.showMaximized()
            else:
                self.showNormal()
            self.main_menu.setActionVisible(self.exit_full_screen_action, False)
        request.accept()

    def exit_full_screen(self):
        self.webpage.triggerAction(QWebEnginePage.WebAction.ExitFullScreen)

    def on_url_changed(self, url):
        self.current_url = url.toString()
        self.update_url_label(self.current_url)

        can_go_back = self.webview.history().canGoBack()
        can_go_forward = self.webview.history().canGoForward()
        self.back_action.setEnabled(can_go_back)
        self.back_tbutton.setEnabled(can_go_back)
        self.forward_action.setEnabled(can_go_forward)
        self.forward_tbutton.setEnabled(can_go_forward)

        self.update_download_buttons_state()

    def update_url_label(self, url):
        def lock_svg(locked):
            icon_name = (
                f"lock1-{self.light_theme_setting}.svg"
                if locked
                else f"lock2-{self.light_theme_setting}.svg"
            )
            icon_path = f"{self.icon_folder}/{icon_name}"
            with open(icon_path, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            return (
                f'<img src="data:image/svg+xml;base64,{b64}" '
                'width="16" height="16" style="vertical-align: middle;"/>'
            )

        parsed = urlparse(url)
        lock_img = lock_svg(parsed.scheme == "https")
        host = parsed.hostname or ""

        parts = host.split(".")
        if len(parts) > 2:
            subdomain = ".".join(parts[:-2])
            domain = ".".join(parts[-2:])
        else:
            subdomain = ""
            domain = host

        rest = parsed.path
        if parsed.query:
            rest += "?" + parsed.query
        if parsed.fragment:
            rest += "#" + parsed.fragment

        if self.light_theme_setting == 0:
            gray = "rgb(130, 130, 130)"
        else:
            gray = "rgb(150, 150, 150)"

        parts_html = [f"{lock_img}&nbsp;&nbsp;"]
        if subdomain:
            parts_html.append(f'<span style="color: {gray};">{subdomain}.</span>')
        parts_html.append(domain)
        if rest and rest != "/":
            parts_html.append(f'<span style="color: {gray};">{rest}</span>')

        self.url_label.setText("".join(parts_html))
        self.url_label.setTextFormat(Qt.TextFormat.RichText)

    def update_win_thumbnail_buttons_song_state(self):
        if self.taskbar is not None:
            if self.song_state == "Playing":
                self.taskbar.update_button(1, flags=THBF_ENABLED)
                self.taskbar.update_button(2, flags=THBF_ENABLED)
                self.taskbar.update_button(
                    3,
                    icon=f"{self.icon_folder}/pause-taskbar.png",
                    tooltip="Pause",
                    flags=THBF_ENABLED,
                )
                self.taskbar.update_button(4, flags=THBF_ENABLED)
                self.taskbar.update_button(5, flags=THBF_ENABLED)
                self.taskbar.set_progress_state(TBPF_NORMAL)
            elif self.song_state == "Paused":
                self.taskbar.update_button(1, flags=THBF_ENABLED)
                self.taskbar.update_button(2, flags=THBF_ENABLED)
                self.taskbar.update_button(
                    3,
                    icon=f"{self.icon_folder}/play-taskbar.png",
                    tooltip="Play",
                    flags=THBF_ENABLED,
                )
                self.taskbar.update_button(4, flags=THBF_ENABLED)
                self.taskbar.update_button(5, flags=THBF_ENABLED)
                self.taskbar.set_progress_state(TBPF_PAUSED)
            else:
                self.taskbar.update_button(1, flags=THBF_DISABLED)
                self.taskbar.update_button(2, flags=THBF_DISABLED)
                self.taskbar.update_button(
                    3,
                    icon=f"{self.icon_folder}/play-taskbar.png",
                    tooltip="Play",
                    flags=THBF_DISABLED,
                )
                self.taskbar.update_button(4, flags=THBF_DISABLED)
                self.taskbar.update_button(5, flags=THBF_DISABLED)
                self.taskbar.set_progress_state(TBPF_NOPROGRESS)

    def update_win_thumbnail_buttons_song_status(self):
        if self.taskbar is not None:
            if self.song_status == "Like":
                self.taskbar.update_button(
                    1, icon=f"{self.icon_folder}/like-taskbar-filled.png"
                )
                self.taskbar.update_button(
                    5, icon=f"{self.icon_folder}/dislike-taskbar.png"
                )
            elif self.song_status == "Dislike":
                self.taskbar.update_button(
                    1, icon=f"{self.icon_folder}/like-taskbar.png"
                )
                self.taskbar.update_button(
                    5,
                    icon=f"{self.icon_folder}/dislike-taskbar-filled.png",
                )
            else:
                self.taskbar.update_button(
                    1, icon=f"{self.icon_folder}/like-taskbar.png"
                )
                self.taskbar.update_button(
                    5, icon=f"{self.icon_folder}/dislike-taskbar.png"
                )

    def update_win_thumbnail_buttons_song_progress(self):
        if self.taskbar is not None:
            total_seconds = float(self.duration)
            if total_seconds <= 0:
                return
            self.taskbar.set_progress_value(
                int(float(self.current_time)), int(total_seconds)
            )

    def show_system_tray_icon(self):
        if self.tray_icon_setting == 1:
            self.system_tray_icon = SystemTrayIcon(self.windowIcon(), self)
            self.system_tray_icon.setToolTip(self.display_name)
            self.system_tray_icon.show()

    def update_system_tray_icon_song_state(self):
        if self.tray_icon_setting == 1 and self.system_tray_icon:
            if self.song_state == "Playing":
                self.system_tray_icon.play_pause_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/pause.png",
                        (
                            1
                            if self.icon_color_setting == 1
                            else (
                                2
                                if self.icon_color_setting == 2
                                else self.light_theme_setting
                            )
                        ),
                    )
                )
                self.system_tray_icon.play_pause_action.setText("Pause")
                self.system_tray_icon.play_pause_action.setEnabled(True)
                self.system_tray_icon.like_action.setEnabled(True)
                self.system_tray_icon.previous_action.setEnabled(True)
                self.system_tray_icon.next_action.setEnabled(True)
                self.system_tray_icon.dislike_action.setEnabled(True)
            elif self.song_state == "Paused":
                self.system_tray_icon.play_pause_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/play.png",
                        (
                            1
                            if self.icon_color_setting == 1
                            else (
                                2
                                if self.icon_color_setting == 2
                                else self.light_theme_setting
                            )
                        ),
                    )
                )
                self.system_tray_icon.play_pause_action.setText("Play")
                self.system_tray_icon.play_pause_action.setEnabled(True)
                self.system_tray_icon.like_action.setEnabled(True)
                self.system_tray_icon.previous_action.setEnabled(True)
                self.system_tray_icon.next_action.setEnabled(True)
                self.system_tray_icon.dislike_action.setEnabled(True)
            else:
                self.system_tray_icon.play_pause_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/play.png",
                        (
                            1
                            if self.icon_color_setting == 1
                            else (
                                2
                                if self.icon_color_setting == 2
                                else self.light_theme_setting
                            )
                        ),
                    )
                )
                self.system_tray_icon.play_pause_action.setText("Play")
                self.system_tray_icon.play_pause_action.setEnabled(False)
                self.system_tray_icon.like_action.setEnabled(False)
                self.system_tray_icon.previous_action.setEnabled(False)
                self.system_tray_icon.next_action.setEnabled(False)
                self.system_tray_icon.dislike_action.setEnabled(False)

    def update_system_tray_icon_song_status(self):
        if self.tray_icon_setting == 1 and self.system_tray_icon:
            if self.song_status == "Like":
                self.system_tray_icon.like_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/like-filled.png",
                        (
                            1
                            if self.icon_color_setting == 1
                            else (
                                2
                                if self.icon_color_setting == 2
                                else self.light_theme_setting
                            )
                        ),
                    )
                )
                self.system_tray_icon.dislike_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/dislike.png",
                        (
                            1
                            if self.icon_color_setting == 1
                            else (
                                2
                                if self.icon_color_setting == 2
                                else self.light_theme_setting
                            )
                        ),
                    )
                )
            elif self.song_status == "Dislike":
                self.system_tray_icon.like_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/like.png",
                        (
                            1
                            if self.icon_color_setting == 1
                            else (
                                2
                                if self.icon_color_setting == 2
                                else self.light_theme_setting
                            )
                        ),
                    )
                )
                self.system_tray_icon.dislike_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/dislike-filled.png",
                        (
                            1
                            if self.icon_color_setting == 1
                            else (
                                2
                                if self.icon_color_setting == 2
                                else self.light_theme_setting
                            )
                        ),
                    )
                )
            else:
                self.system_tray_icon.like_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/like.png",
                        (
                            1
                            if self.icon_color_setting == 1
                            else (
                                2
                                if self.icon_color_setting == 2
                                else self.light_theme_setting
                            )
                        ),
                    )
                )
                self.system_tray_icon.dislike_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/dislike.png",
                        (
                            1
                            if self.icon_color_setting == 1
                            else (
                                2
                                if self.icon_color_setting == 2
                                else self.light_theme_setting
                            )
                        ),
                    )
                )

    def run_discord_rpc(self):
        if self.discord_rpc_setting == 1:
            try:
                self.discord_rpc = RPC(
                    app_id="1254202610781655050",
                    output=False,
                    exit_if_discord_close=False,
                    exit_on_disconnect=False,
                )
            except Exception as e:
                self.discord_rpc = None
                logging.error(f"Failed to activate Discord RPC: {str(e)}")

    def update_discord_rpc(self):
        if not self.discord_rpc:
            self.run_discord_rpc()

        if self.discord_rpc:
            details = (
                self.title + "\u200b" if len(self.title) == 1 else self.title[:128]
            )
            state = (
                self.artist + "\u200b" if len(self.artist) == 1 else self.artist[:128]
            )
            large_image = self.artwork
            small_image = (
                "https://cdn.discordapp.com/app-icons/1254202610781655050/"
                "7b17108b8163296be0fc10b7de248e70.png"
            )
            duration = self.duration
            project_url = f"https://github.com/{self.author}/{self.name}"
            video_url = f"https://music.youtube.com/watch?v={self.video_id}"

            try:
                self.discord_rpc.set_activity(
                    details=details,
                    state=state,
                    large_image=large_image,
                    small_image=small_image,
                    act_type=Activity.Listening,
                    **progress_bar(0, duration),
                    buttons=[
                        button("Play in Browser", video_url),
                        button("Get App on GitHub", project_url),
                    ],
                )
            except Exception as e:
                if "[Errno 22]" in str(e) or "[Errno 32]" in str(e):
                    self.reconnect_discord_rpc()
                else:
                    logging.error(f"Failed to update Discord RPC: {str(e)}")

    def clear_discord_rpc(self):
        if self.discord_rpc:
            try:
                self.discord_rpc.clear()
            except Exception as e:
                logging.error(f"Failed to clear Discord RPC: {str(e)}")

    def reconnect_discord_rpc(self):
        if self.discord_rpc:
            self.run_discord_rpc()
            self.update_discord_rpc()

    def start_playback_control(self):
        if self.hotkey_playback_control_setting == 1:
            self.hotkey_controller_thread = HotkeyController(self)
            self.hotkey_controller_thread.play_pause.connect(self.play_pause)
            self.hotkey_controller_thread.previous.connect(self.previous)
            self.hotkey_controller_thread.next.connect(self.next)
            self.hotkey_controller_thread.volume_up.connect(self.volume_up)
            self.hotkey_controller_thread.volume_down.connect(self.volume_down)
            self.hotkey_controller_thread.start()

    def play_pause(self):
        self.webpage.runJavaScript(self.read_script("play_pause.js"))

    def previous(self):
        self.webpage.runJavaScript(self.read_script("previous.js"))

    def next(self):
        self.webpage.runJavaScript(self.read_script("next.js"))

    def like(self):
        self.webpage.runJavaScript(self.read_script("like.js"))

    def dislike(self):
        self.webpage.runJavaScript(self.read_script("dislike.js"))

    def volume_up(self):
        self.webpage.runJavaScript(self.read_script("volume_up.js"))

    def volume_down(self):
        self.webpage.runJavaScript(self.read_script("volume_down.js"))

    def read_script(self, filename):
        with open(f"{self.current_dir}/core/js/{filename}", "r", encoding="utf-8") as f:
            return f.read()

    def back(self):
        self.webview.back()

    def forward(self):
        self.webview.forward()

    def reload(self):
        self.webview.reload()

    def stop(self):
        self.webview.stop()

    def search_on(self, service):
        query = quote(f"{self.artist} {self.title}", safe="")
        if service == "MusicBrainz":
            artist = quote(self.artist, safe="")
            track = quote(self.title, safe="")
            duration_ms = round(self.duration * 1000)
            open_url(
                "https://musicbrainz.org/taglookup?"
                f"artist={artist}&track={track}&duration={duration_ms}"
            )
        elif service == "Spotify":
            open_url(f"https://open.spotify.com/search/{query}/tracks")
        elif service == "Apple Music US":
            open_url(f"https://music.apple.com/us/search?term={query}")
        elif service == "Tidal":
            open_url(f"https://tidal.com/search/tracks?q={query}")
        elif service == "Amazon Music":
            open_url(f"https://music.amazon.de/search/{query}")
        elif service == "Deezer":
            open_url(f"https://www.deezer.com/search/{query}/track")

    def go_to_youtube(self):
        open_url(f"https://www.youtube.com/watch?v={self.video_id}")

    def select_download_folder(self):
        title = f"Download | {self.title}"
        folder = QFileDialog.getExistingDirectory(
            self, title, self.last_download_folder_setting
        )
        return folder if folder else None

    def download_song(self):
        self.start_download(f"https://music.youtube.com/watch?v={self.video_id}")

    def download_album(self):
        self.start_download(self.current_url, type=1)

    def start_download(self, download_url, type=0):
        download_folder = QFileDialog.getExistingDirectory(
            self,
            f"Download | {download_url if type == 1 else self.title}",
            self.last_download_folder_setting,
        )
        if not download_folder:
            return

        self.last_download_folder_setting = download_folder
        self.settings_.setValue("last_download_folder", download_folder)

        self.is_downloading = True
        self.update_download_buttons_state()

        self.ytmusic_downloader_thread = YTMusicDownloader(
            download_url,
            download_folder,
            use_cookies=self.use_cookies_setting,
            auto_update=self.auto_update_ytdlp_setting,
            embed_metadata=self.embed_metadata_setting,
            ytdlp_format=self.ytdlp_format_setting,
            parent=self,
        )
        self.ytmusic_downloader_thread.downloading_ffmpeg.connect(
            self.on_downloading_ffmpeg
        )
        self.ytmusic_downloader_thread.downloading_ffmpeg_success.connect(
            self.on_downloading_ffmpeg_success
        )

        self.ytmusic_downloader_thread.downloading_deno.connect(
            self.on_downloading_deno
        )
        self.ytmusic_downloader_thread.downloading_deno_success.connect(
            self.on_downloading_deno_success
        )

        self.ytmusic_downloader_thread.downloading_ytdlp.connect(
            self.on_downloading_ytdlp
        )
        self.ytmusic_downloader_thread.downloading_ytdlp_success.connect(
            self.on_downloading_ytdlp_success
        )

        self.ytmusic_downloader_thread.downloading_audio.connect(
            self.on_downloading_audio
        )
        self.ytmusic_downloader_thread.downloading_audio_error.connect(
            self.on_downloading_audio_error
        )
        self.ytmusic_downloader_thread.downloading_audio_success.connect(
            self.on_downloading_audio_success
        )

        self.ytmusic_downloader_thread.finished.connect(self.on_download_finished)
        self.ytmusic_downloader_thread.start()

    def show_downloading_state_tooltip(self, title, content):
        def calculate_tooltip_pos(
            parent_widget,
            tooltip_widget,
            margin=20,
            top_offset=63 if self.hide_toolbar_setting == 0 else 20,
        ):
            parent_width = parent_widget.width()
            parent_height = parent_widget.height()

            tooltip_width = tooltip_widget.width()
            tooltip_height = tooltip_widget.height()

            x = parent_width - tooltip_width - margin
            y = top_offset

            if x < 0:
                x = 0
            if y < 0:
                y = 0
            if x + tooltip_width > parent_width:
                x = parent_width - tooltip_width
            if y + tooltip_height > parent_height:
                y = parent_height - tooltip_height

            return QPoint(x, y)

        self.downloading_state_tool_tip = StateToolTip(title, content, self)
        pos = calculate_tooltip_pos(self, self.downloading_state_tool_tip)
        self.downloading_state_tool_tip.move(pos)
        self.downloading_state_tool_tip.show()

    def hide_downloading_state_tooltip(self):
        if self.downloading_state_tool_tip is not None:
            self.downloading_state_tool_tip.setState(True)
            self.downloading_state_tool_tip = None

    def on_downloading_ffmpeg(self):
        self.show_downloading_state_tooltip("Downloading ffmpeg", "Please wait...")

    def on_downloading_ffmpeg_success(self):
        self.hide_downloading_state_tooltip()

    def on_downloading_deno(self):
        self.show_downloading_state_tooltip("Downloading deno", "Please wait...")

    def on_downloading_deno_success(self):
        self.hide_downloading_state_tooltip()

    def on_downloading_ytdlp(self):
        self.show_downloading_state_tooltip("Downloading yt-dlp", "Please wait...")

    def on_downloading_ytdlp_success(self):
        self.hide_downloading_state_tooltip()

    def on_downloading_audio(self):
        self.show_downloading_state_tooltip("Downloading audio", "Please wait...")

    def on_downloading_audio_error(self, msg, title):
        self.hide_downloading_state_tooltip()

        info_bar = InfoBar.error(
            title=f"{title}",
            content="Audio downloaded failed!",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.BOTTOM,
            duration=-1,
            parent=self,
        )

        button = PushButton(
            recolor_icon(f"{self.icon_folder}/show.png", self.light_theme_setting),
            "Show error",
            self,
        )
        button.clicked.connect(lambda: self.show_download_error(msg, info_bar))
        info_bar.addWidget(button)

    def on_downloading_audio_success(self, folder, title):
        self.hide_downloading_state_tooltip()

        info_bar = InfoBar.success(
            title=f"{title}",
            content="Audio downloaded successfully!",
            orient=Qt.Orientation.Horizontal,
            isClosable=True,
            position=InfoBarPosition.BOTTOM,
            duration=-1,
            parent=self,
        )

        button = PushButton(
            recolor_icon(
                f"{self.icon_folder}/open_folder.png", self.light_theme_setting
            ),
            "Open folder",
            self,
        )
        button.clicked.connect(lambda: self.open_download_folder(folder, info_bar))
        info_bar.addWidget(button)

    def show_download_error(self, msg, info_bar):
        info_bar.close()

        QTimer.singleShot(0, lambda: self.show_error_message(msg, "yt-dlp error"))

    def open_download_folder(self, folder, info_bar):
        info_bar.close()
        open_url(folder)

    def on_download_finished(self):
        self.ytmusic_downloader_thread = None
        self.hide_downloading_state_tooltip()

        self.is_downloading = False
        self.update_download_buttons_state()

    def update_download_buttons_state(self):
        can_download_song = not self.is_downloading and bool(self.video_id)
        can_download_album = not self.is_downloading and "playlist" in self.current_url

        self.download_song_action.setEnabled(can_download_song)
        self.download_song_shortcut.setEnabled(can_download_song)
        self.download_album_action.setEnabled(can_download_album)
        self.download_album_shortcut.setEnabled(can_download_album)

    def load_url(self, url):
        self.webview.load(QUrl(url))

    def restore_playback_position(self):
        if self.pending_seek is None:
            return
        self.pending_seek = None

    def bug_report(self):
        open_url(f"https://github.com/{self.author}/{self.name}/issues")

    def visit_github(self):
        open_url(f"https://github.com/{self.author}/{self.name}")

    def icons_by_icons8(self):
        open_url("https://icons8.com")

    def by_deeffest(self):
        open_url("https://deeffest.pythonanywhere.com")

    def hide_toolbar(self):
        if self.ToolBar.isHidden():
            self.ToolBar.show()
            self.hide_toolbar_setting = 0
        else:
            self.ToolBar.hide()
            self.hide_toolbar_setting = 1
        self.settings_.setValue("hide_toolbar", self.hide_toolbar_setting)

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

    def save_settings(self):
        if self.pending_seek is None:
            self.settings_.setValue("last_video_id", self.video_id)
            self.settings_.setValue("last_playlist_id", self.playlist_id)
            self.settings_.setValue("last_time", self.current_time)
        if self.save_last_win_geometry_setting == 1:
            if self.isMaximized():
                self.settings_.setValue("maximized_state_setting", 1)
            elif self.isFullScreen():
                self.settings_.setValue(
                    "last_win_geometry", self.last_win_geometry_setting
                )
            else:
                self.settings_.setValue("last_win_geometry", self.geometry())
                self.settings_.setValue("maximized_state_setting", 0)
        if self.save_last_zoom_factor_setting == 1:
            self.settings_.setValue("last_zoom_factor", self.webview.zoomFactor())
        self.settings_.setValue(
            "ad_blocker", int(self.skip_video_ads_action.isChecked())
        )
        self.settings_.setValue(
            "only_audio_mode", int(self.audio_only_mode_action.isChecked())
        )
        self.settings_.setValue(
            "nonstop_music", int(self.nonstop_music_action.isChecked())
        )
        self.settings_.setValue(
            "hide_mini_player", int(self.hide_mini_player_action.isChecked())
        )
        self.settings_.setValue(
            "im_not_a_kid", int(self.im_not_a_kid_action.isChecked())
        )
        self.settings_.setValue(
            "invert_to_light_theme", int(self.invert_to_light_theme_action.isChecked())
        )
        self.settings_.setValue(
            "clean_share_link", int(self.clean_share_link_action.isChecked())
        )
        self.settings_.setValue(
            "performance_mode", int(self.performance_mode_action.isChecked())
        )
        self.settings_.setValue(
            "skip_disliked_songs", int(self.skip_disliked_songs_action.isChecked())
        )
        self.settings_.setValue(
            "sponsorblock", int(self.sponsorblock_action.isChecked())
        )

    def show_window(self, last_win_geo=None, maximized_state=None):
        if maximized_state == 1:
            self.showMaximized()
        elif self.isMinimized() or self.isHidden():
            if self.windowState() & Qt.WindowState.WindowMaximized:
                self.showMaximized()
            else:
                self.showNormal()
        else:
            self.show()

        self.activateWindow()
        self.raise_()

        if last_win_geo and maximized_state != 1:
            self.setGeometry(last_win_geo)

        if self.system_tray_icon:
            self.system_tray_icon.last_win_geo = None
            self.system_tray_icon.maximized_state = None

    def stop_running_threads(self):
        if (
            self.hotkey_controller_thread is not None
            and self.hotkey_controller_thread.isRunning()
        ):
            self.hotkey_controller_thread.stop()

        if (
            self.ytmusic_downloader_thread is not None
            and self.ytmusic_downloader_thread.isRunning()
        ):
            self.ytmusic_downloader_thread.stop()

        if (
            self.update_checker_thread is not None
            and self.update_checker_thread.isRunning()
        ):
            self.update_checker_thread.stop()

        if (
            self.music_recognizer_thread is not None
            and self.music_recognizer_thread.isRunning()
        ):
            self.music_recognizer_thread.stop()

        if (
            self.trackers_list_updater_thread is not None
            and self.trackers_list_updater_thread.isRunning()
        ):
            self.trackers_list_updater_thread.stop()

    def app_quit(self):
        self.save_settings()
        self.webpage.deleteLater()
        self.stop_running_threads()

        app = QApplication.instance()
        if hasattr(app, "memory") and app.memory.isAttached():
            app.memory.detach()
        if hasattr(app, "server"):
            app.server.close()

    def nativeEvent(self, eventType, message):
        if self.taskbar is not None:
            event = self.taskbar.handle_message(int(message))
            if event:
                if event["type"] == "created":
                    if not self.taskbar_buttons_created:
                        self.taskbar.register(int(self.winId()))
                        self.taskbar.add_buttons(
                            [
                                {
                                    "id": 1,
                                    "icon": f"{self.icon_folder}/like-taskbar.png",
                                    "tooltip": "Like",
                                    "flags": THBF_DISABLED,
                                },
                                {
                                    "id": 2,
                                    "icon": f"{self.icon_folder}/previous-taskbar.png",
                                    "tooltip": "Previous",
                                    "flags": THBF_DISABLED,
                                },
                                {
                                    "id": 3,
                                    "icon": f"{self.icon_folder}/play-taskbar.png",
                                    "tooltip": "Play",
                                    "flags": THBF_DISABLED,
                                },
                                {
                                    "id": 4,
                                    "icon": f"{self.icon_folder}/next-taskbar.png",
                                    "tooltip": "Next",
                                    "flags": THBF_DISABLED,
                                },
                                {
                                    "id": 5,
                                    "icon": f"{self.icon_folder}/dislike-taskbar.png",
                                    "tooltip": "Dislike",
                                    "flags": THBF_DISABLED,
                                },
                            ]
                        )
                        self.taskbar_buttons_created = True
                elif event["type"] == "click" and event["id"] == 1:
                    self.like()
                elif event["type"] == "click" and event["id"] == 2:
                    self.previous()
                elif event["type"] == "click" and event["id"] == 3:
                    self.play_pause()
                elif event["type"] == "click" and event["id"] == 4:
                    self.next()
                elif event["type"] == "click" and event["id"] == 5:
                    self.dislike()
            return False, 0

    def eventFilter(self, obj, event):
        if obj == self.ToolBar:
            if event.type() == QEvent.Type.Show:
                self.hide_toolbar_action.setText("Hide toolbar")
                self.hide_toolbar_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/hide_toolbar.png", self.light_theme_setting
                    )
                )
            elif event.type() == QEvent.Type.Hide:
                self.hide_toolbar_action.setText("Show toolbar")
                self.hide_toolbar_action.setIcon(
                    recolor_icon(
                        f"{self.icon_folder}/toolbar.png", self.light_theme_setting
                    )
                )
        elif obj == self.url_label:
            if event.type() == QEvent.Type.MouseButtonPress:
                if event.button() == Qt.MouseButton.MiddleButton:
                    self.webview.setUrl(QUrl(self.default_home_url))
                    return True
                elif event.button() == Qt.MouseButton.LeftButton:
                    self.show_enter_url_dialog()
                    return True

        return super().eventFilter(obj, event)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update_splash_screen()

    def closeEvent(self, event):
        if self.is_restarting:
            event.accept()
            return

        if self.tray_icon_setting == 1 and self.system_tray_icon is not None:
            if not self.force_exit:
                self.system_tray_icon.last_win_geo = self.geometry()
                self.system_tray_icon.maximized_state = self.isMaximized()
                self.hide()
                event.ignore()
                return

        if self.song_state == "Playing":
            self.show_window()

            msg_box = MessageBox(
                "Exit confirmation",
                (
                    "Exiting now will stop the current playback and "
                    "close the application.\n"
                    "Do you want to exit now?"
                ),
                self,
            )
            msg_box.yesButton.setText("Exit")
            if not msg_box.exec():
                self.force_exit = False
                event.ignore()
                return

        event.accept()
