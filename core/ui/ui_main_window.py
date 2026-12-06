# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'main_window.ui'
##
## Created by: Qt User Interface Compiler version 6.8.3
##
## WARNING! All changes made in this file will be lost when recompiling UI file!
################################################################################

from PySide6.QtCore import (
    QCoreApplication,
    QDate,
    QDateTime,
    QLocale,
    QMetaObject,
    QObject,
    QPoint,
    QRect,
    QSize,
    QTime,
    QUrl,
    Qt,
)
from PySide6.QtGui import (
    QBrush,
    QColor,
    QConicalGradient,
    QCursor,
    QFont,
    QFontDatabase,
    QGradient,
    QIcon,
    QImage,
    QKeySequence,
    QLinearGradient,
    QPainter,
    QPalette,
    QPixmap,
    QRadialGradient,
    QTransform,
)
from PySide6.QtWidgets import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QMainWindow,
    QSizePolicy,
    QSpacerItem,
    QVBoxLayout,
    QWidget,
)

from qfluentwidgets6 import (
    BodyLabel,
    TransparentDropDownToolButton,
    TransparentToolButton,
    TransparentToolButtonWithMenu,
)


class Ui_MainWindow(object):
    def setupUi(self, MainWindow):
        if not MainWindow.objectName():
            MainWindow.setObjectName("MainWindow")
        MainWindow.resize(789, 495)
        self.centralwidget = QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")
        self.verticalLayout = QVBoxLayout(self.centralwidget)
        self.verticalLayout.setSpacing(0)
        self.verticalLayout.setObjectName("verticalLayout")
        self.verticalLayout.setContentsMargins(0, 0, 0, 0)
        self.ToolBar = QFrame(self.centralwidget)
        self.ToolBar.setObjectName("ToolBar")
        self.toolbar_layout = QHBoxLayout(self.ToolBar)
        self.toolbar_layout.setSpacing(0)
        self.toolbar_layout.setObjectName("toolbar_layout")
        self.toolbar_layout.setContentsMargins(6, 4, 6, 4)
        self.back_tbutton = TransparentToolButton(self.ToolBar)
        self.back_tbutton.setObjectName("back_tbutton")
        self.back_tbutton.setEnabled(False)
        self.back_tbutton.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.toolbar_layout.addWidget(self.back_tbutton)

        self.forward_tbutton = TransparentToolButton(self.ToolBar)
        self.forward_tbutton.setObjectName("forward_tbutton")
        self.forward_tbutton.setEnabled(False)
        self.forward_tbutton.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.toolbar_layout.addWidget(self.forward_tbutton)

        self.reload_tbutton = TransparentToolButton(self.ToolBar)
        self.reload_tbutton.setObjectName("reload_tbutton")
        self.reload_tbutton.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.toolbar_layout.addWidget(self.reload_tbutton)

        self.horizontalSpacer = QSpacerItem(
            6, 0, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum
        )

        self.toolbar_layout.addItem(self.horizontalSpacer)

        self.url_label = BodyLabel(self.ToolBar)
        self.url_label.setObjectName("url_label")
        sizePolicy = QSizePolicy(
            QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Preferred
        )
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.url_label.sizePolicy().hasHeightForWidth())
        self.url_label.setSizePolicy(sizePolicy)
        self.url_label.setMinimumSize(QSize(30, 0))
        self.url_label.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))

        self.toolbar_layout.addWidget(self.url_label)

        self.horizontalSpacer_2 = QSpacerItem(
            6, 0, QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Minimum
        )

        self.toolbar_layout.addItem(self.horizontalSpacer_2)

        self.download_ddtbutton = TransparentDropDownToolButton(self.ToolBar)
        self.download_ddtbutton.setObjectName("download_ddtbutton")
        self.download_ddtbutton.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.toolbar_layout.addWidget(self.download_ddtbutton)

        self.lyrics_tbutton = TransparentToolButton(self.ToolBar)
        self.lyrics_tbutton.setObjectName("lyrics_tbutton")

        self.toolbar_layout.addWidget(self.lyrics_tbutton)

        self.comments_tbutton = TransparentToolButton(self.ToolBar)
        self.comments_tbutton.setObjectName("comments_tbutton")

        self.toolbar_layout.addWidget(self.comments_tbutton)

        self.settings_ddtbutton = TransparentToolButtonWithMenu(self.ToolBar)
        self.settings_ddtbutton.setObjectName("settings_ddtbutton")
        self.settings_ddtbutton.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.toolbar_layout.addWidget(self.settings_ddtbutton)

        self.plugins_ddtbutton = TransparentDropDownToolButton(self.ToolBar)
        self.plugins_ddtbutton.setObjectName("plugins_ddtbutton")
        self.plugins_ddtbutton.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.toolbar_layout.addWidget(self.plugins_ddtbutton)

        self.see_more_ddtbutton = TransparentToolButtonWithMenu(self.ToolBar)
        self.see_more_ddtbutton.setObjectName("see_more_ddtbutton")
        self.see_more_ddtbutton.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.toolbar_layout.addWidget(self.see_more_ddtbutton)

        self.verticalLayout.addWidget(self.ToolBar)

        self.MainLayout = QHBoxLayout()
        self.MainLayout.setObjectName("MainLayout")
        self.verticalSpacer = QSpacerItem(
            0, 40, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding
        )

        self.MainLayout.addItem(self.verticalSpacer)

        self.verticalLayout.addLayout(self.MainLayout)

        MainWindow.setCentralWidget(self.centralwidget)

        self.retranslateUi(MainWindow)

        QMetaObject.connectSlotsByName(MainWindow)

    # setupUi

    def retranslateUi(self, MainWindow):
        MainWindow.setWindowTitle(
            QCoreApplication.translate(
                "MainWindow", "YouTube Music Desktop Player", None
            )
        )
        # if QT_CONFIG(tooltip)
        self.back_tbutton.setToolTip(
            QCoreApplication.translate("MainWindow", "Back", None)
        )
        # endif // QT_CONFIG(tooltip)
        # if QT_CONFIG(tooltip)
        self.forward_tbutton.setToolTip(
            QCoreApplication.translate("MainWindow", "Forward", None)
        )
        # endif // QT_CONFIG(tooltip)
        # if QT_CONFIG(tooltip)
        self.reload_tbutton.setToolTip(
            QCoreApplication.translate("MainWindow", "Reload", None)
        )
        # endif // QT_CONFIG(tooltip)
        # if QT_CONFIG(tooltip)
        self.url_label.setToolTip(
            QCoreApplication.translate(
                "MainWindow",
                '\u2022 Left Click: Open the "Enter URL" dialog.\n'
                "\u2022 Middle Click: Load the home page.\n"
                "\u2022 Right Click: Show the context menu.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.url_label.setText(
            QCoreApplication.translate("MainWindow", "music.youtube.com", None)
        )
        # if QT_CONFIG(tooltip)
        self.download_ddtbutton.setToolTip(
            QCoreApplication.translate("MainWindow", "Download", None)
        )
        # endif // QT_CONFIG(tooltip)
        # if QT_CONFIG(tooltip)
        self.lyrics_tbutton.setToolTip(
            QCoreApplication.translate("MainWindow", "Lyrics...", None)
        )
        # endif // QT_CONFIG(tooltip)
        self.lyrics_tbutton.setText("")
        # if QT_CONFIG(tooltip)
        self.comments_tbutton.setToolTip(
            QCoreApplication.translate("MainWindow", "Comments...", None)
        )
        # endif // QT_CONFIG(tooltip)
        self.comments_tbutton.setText("")
        # if QT_CONFIG(tooltip)
        self.settings_ddtbutton.setToolTip(
            QCoreApplication.translate("MainWindow", "Settings...", None)
        )
        # endif // QT_CONFIG(tooltip)
        # if QT_CONFIG(tooltip)
        self.plugins_ddtbutton.setToolTip(
            QCoreApplication.translate("MainWindow", "Plugins", None)
        )
        # endif // QT_CONFIG(tooltip)
        self.plugins_ddtbutton.setText("")
        # if QT_CONFIG(tooltip)
        self.see_more_ddtbutton.setToolTip(
            QCoreApplication.translate("MainWindow", "See more", None)
        )


# endif // QT_CONFIG(tooltip)
# retranslateUi
