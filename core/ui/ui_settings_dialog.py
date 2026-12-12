# -*- coding: utf-8 -*-

################################################################################
## Form generated from reading UI file 'settings_dialog.ui'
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
    QAbstractButton,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QSizePolicy,
    QSlider,
    QSpacerItem,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)


class Ui_SettingsDialog(object):
    def setupUi(self, SettingsDialog):
        if not SettingsDialog.objectName():
            SettingsDialog.setObjectName("SettingsDialog")
        SettingsDialog.resize(335, 525)
        SettingsDialog.setMinimumSize(QSize(335, 525))
        self.horizontalLayout_2 = QHBoxLayout(SettingsDialog)
        self.horizontalLayout_2.setSpacing(0)
        self.horizontalLayout_2.setObjectName("horizontalLayout_2")
        self.horizontalLayout_2.setContentsMargins(0, 0, 0, 0)
        self.frame = QFrame(SettingsDialog)
        self.frame.setObjectName("frame")
        self.frame.setFrameShape(QFrame.Shape.NoFrame)
        self.frame.setFrameShadow(QFrame.Shadow.Raised)
        self.verticalLayout = QVBoxLayout(self.frame)
        self.verticalLayout.setObjectName("verticalLayout")
        self.tabWidget = QTabWidget(self.frame)
        self.tabWidget.setObjectName("tabWidget")
        sizePolicy = QSizePolicy(
            QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding
        )
        sizePolicy.setHorizontalStretch(0)
        sizePolicy.setVerticalStretch(0)
        sizePolicy.setHeightForWidth(self.tabWidget.sizePolicy().hasHeightForWidth())
        self.tabWidget.setSizePolicy(sizePolicy)
        self.tabWidget.setFocusPolicy(Qt.FocusPolicy.ClickFocus)
        self.tab = QWidget()
        self.tab.setObjectName("tab")
        self.verticalLayout_2 = QVBoxLayout(self.tab)
        self.verticalLayout_2.setObjectName("verticalLayout_2")
        self.groupBox = QGroupBox(self.tab)
        self.groupBox.setObjectName("groupBox")
        self.verticalLayout_3 = QVBoxLayout(self.groupBox)
        self.verticalLayout_3.setObjectName("verticalLayout_3")
        self.checkBox = QCheckBox(self.groupBox)
        self.checkBox.setObjectName("checkBox")
        self.checkBox.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_3.addWidget(self.checkBox)

        self.checkBox_2 = QCheckBox(self.groupBox)
        self.checkBox_2.setObjectName("checkBox_2")
        self.checkBox_2.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_3.addWidget(self.checkBox_2)

        self.checkBox_3 = QCheckBox(self.groupBox)
        self.checkBox_3.setObjectName("checkBox_3")
        self.checkBox_3.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_3.addWidget(self.checkBox_3)

        self.verticalLayout_2.addWidget(self.groupBox)

        self.groupBox_8 = QGroupBox(self.tab)
        self.groupBox_8.setObjectName("groupBox_8")
        self.verticalLayout_11 = QVBoxLayout(self.groupBox_8)
        self.verticalLayout_11.setObjectName("verticalLayout_11")
        self.checkBox_7 = QCheckBox(self.groupBox_8)
        self.checkBox_7.setObjectName("checkBox_7")
        self.checkBox_7.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_11.addWidget(self.checkBox_7)

        self.horizontalLayout_3 = QHBoxLayout()
        self.horizontalLayout_3.setObjectName("horizontalLayout_3")
        self.label = QLabel(self.groupBox_8)
        self.label.setObjectName("label")
        self.label.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.horizontalLayout_3.addWidget(self.label)

        self.comboBox_2 = QComboBox(self.groupBox_8)
        self.comboBox_2.addItem("")
        self.comboBox_2.addItem("")
        self.comboBox_2.addItem("")
        self.comboBox_2.setObjectName("comboBox_2")
        sizePolicy1 = QSizePolicy(
            QSizePolicy.Policy.MinimumExpanding, QSizePolicy.Policy.Fixed
        )
        sizePolicy1.setHorizontalStretch(0)
        sizePolicy1.setVerticalStretch(0)
        sizePolicy1.setHeightForWidth(self.comboBox_2.sizePolicy().hasHeightForWidth())
        self.comboBox_2.setSizePolicy(sizePolicy1)
        self.comboBox_2.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.horizontalLayout_3.addWidget(self.comboBox_2)

        self.verticalLayout_11.addLayout(self.horizontalLayout_3)

        self.verticalLayout_2.addWidget(self.groupBox_8)

        self.groupBox_10 = QGroupBox(self.tab)
        self.groupBox_10.setObjectName("groupBox_10")
        self.verticalLayout_14 = QVBoxLayout(self.groupBox_10)
        self.verticalLayout_14.setObjectName("verticalLayout_14")
        self.checkBox_14 = QCheckBox(self.groupBox_10)
        self.checkBox_14.setObjectName("checkBox_14")
        self.checkBox_14.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_14.addWidget(self.checkBox_14)

        self.checkBox_10 = QCheckBox(self.groupBox_10)
        self.checkBox_10.setObjectName("checkBox_10")
        self.checkBox_10.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_14.addWidget(self.checkBox_10)

        self.checkBox_11 = QCheckBox(self.groupBox_10)
        self.checkBox_11.setObjectName("checkBox_11")
        self.checkBox_11.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_14.addWidget(self.checkBox_11)

        self.checkBox_13 = QCheckBox(self.groupBox_10)
        self.checkBox_13.setObjectName("checkBox_13")
        self.checkBox_13.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_14.addWidget(self.checkBox_13)

        self.verticalLayout_2.addWidget(self.groupBox_10)

        self.verticalSpacer = QSpacerItem(
            20, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.MinimumExpanding
        )

        self.verticalLayout_2.addItem(self.verticalSpacer)

        self.tabWidget.addTab(self.tab, "")
        self.tab_2 = QWidget()
        self.tab_2.setObjectName("tab_2")
        self.verticalLayout_4 = QVBoxLayout(self.tab_2)
        self.verticalLayout_4.setObjectName("verticalLayout_4")
        self.groupBox_2 = QGroupBox(self.tab_2)
        self.groupBox_2.setObjectName("groupBox_2")
        self.verticalLayout_12 = QVBoxLayout(self.groupBox_2)
        self.verticalLayout_12.setObjectName("verticalLayout_12")
        self.checkBox_8 = QCheckBox(self.groupBox_2)
        self.checkBox_8.setObjectName("checkBox_8")
        self.checkBox_8.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_12.addWidget(self.checkBox_8)

        self.checkBox_9 = QCheckBox(self.groupBox_2)
        self.checkBox_9.setObjectName("checkBox_9")
        self.checkBox_9.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_12.addWidget(self.checkBox_9)

        self.verticalLayout_4.addWidget(self.groupBox_2)

        self.groupBox_5 = QGroupBox(self.tab_2)
        self.groupBox_5.setObjectName("groupBox_5")
        self.verticalLayout_7 = QVBoxLayout(self.groupBox_5)
        self.verticalLayout_7.setObjectName("verticalLayout_7")
        self.checkBox_15 = QCheckBox(self.groupBox_5)
        self.checkBox_15.setObjectName("checkBox_15")
        self.checkBox_15.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_7.addWidget(self.checkBox_15)

        self.pushButton_4 = QPushButton(self.groupBox_5)
        self.pushButton_4.setObjectName("pushButton_4")
        self.pushButton_4.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.pushButton_4.setAutoDefault(False)

        self.verticalLayout_7.addWidget(self.pushButton_4)

        self.verticalLayout_4.addWidget(self.groupBox_5)

        self.verticalSpacer_2 = QSpacerItem(
            20, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.MinimumExpanding
        )

        self.verticalLayout_4.addItem(self.verticalSpacer_2)

        self.tabWidget.addTab(self.tab_2, "")
        self.tab_3 = QWidget()
        self.tab_3.setObjectName("tab_3")
        self.verticalLayout_5 = QVBoxLayout(self.tab_3)
        self.verticalLayout_5.setObjectName("verticalLayout_5")
        self.groupBox_3 = QGroupBox(self.tab_3)
        self.groupBox_3.setObjectName("groupBox_3")
        self.groupBox_3.setCheckable(False)
        self.verticalLayout_8 = QVBoxLayout(self.groupBox_3)
        self.verticalLayout_8.setObjectName("verticalLayout_8")
        self.horizontalLayout_4 = QHBoxLayout()
        self.horizontalLayout_4.setObjectName("horizontalLayout_4")
        self.label_3 = QLabel(self.groupBox_3)
        self.label_3.setObjectName("label_3")
        self.label_3.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.horizontalLayout_4.addWidget(self.label_3)

        self.comboBox_3 = QComboBox(self.groupBox_3)
        self.comboBox_3.addItem("")
        self.comboBox_3.addItem("")
        self.comboBox_3.addItem("")
        self.comboBox_3.addItem("")
        self.comboBox_3.setObjectName("comboBox_3")
        sizePolicy1.setHeightForWidth(self.comboBox_3.sizePolicy().hasHeightForWidth())
        self.comboBox_3.setSizePolicy(sizePolicy1)
        self.comboBox_3.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.horizontalLayout_4.addWidget(self.comboBox_3)

        self.verticalLayout_8.addLayout(self.horizontalLayout_4)

        self.checkBox_4 = QCheckBox(self.groupBox_3)
        self.checkBox_4.setObjectName("checkBox_4")
        self.checkBox_4.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_8.addWidget(self.checkBox_4)

        self.checkBox_6 = QCheckBox(self.groupBox_3)
        self.checkBox_6.setObjectName("checkBox_6")
        self.checkBox_6.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_8.addWidget(self.checkBox_6)

        self.checkBox_17 = QCheckBox(self.groupBox_3)
        self.checkBox_17.setObjectName("checkBox_17")
        self.checkBox_17.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_8.addWidget(self.checkBox_17)

        self.checkBox_16 = QCheckBox(self.groupBox_3)
        self.checkBox_16.setObjectName("checkBox_16")
        self.checkBox_16.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_8.addWidget(self.checkBox_16)

        self.pushButton = QPushButton(self.groupBox_3)
        self.pushButton.setObjectName("pushButton")
        self.pushButton.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.pushButton.setAutoDefault(False)

        self.verticalLayout_8.addWidget(self.pushButton)

        self.verticalLayout_5.addWidget(self.groupBox_3)

        self.groupBox_6 = QGroupBox(self.tab_3)
        self.groupBox_6.setObjectName("groupBox_6")
        self.groupBox_6.setEnabled(True)
        self.groupBox_6.setFlat(False)
        self.groupBox_6.setCheckable(False)
        self.verticalLayout_9 = QVBoxLayout(self.groupBox_6)
        self.verticalLayout_9.setObjectName("verticalLayout_9")
        self.checkBox_5 = QCheckBox(self.groupBox_6)
        self.checkBox_5.setObjectName("checkBox_5")
        self.checkBox_5.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_9.addWidget(self.checkBox_5)

        self.pushButton_2 = QPushButton(self.groupBox_6)
        self.pushButton_2.setObjectName("pushButton_2")
        self.pushButton_2.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.pushButton_2.setAutoDefault(False)

        self.verticalLayout_9.addWidget(self.pushButton_2)

        self.verticalLayout_5.addWidget(self.groupBox_6)

        self.groupBox_7 = QGroupBox(self.tab_3)
        self.groupBox_7.setObjectName("groupBox_7")
        self.groupBox_7.setCheckable(False)
        self.verticalLayout_10 = QVBoxLayout(self.groupBox_7)
        self.verticalLayout_10.setObjectName("verticalLayout_10")
        self.checkBox_18 = QCheckBox(self.groupBox_7)
        self.checkBox_18.setObjectName("checkBox_18")
        self.checkBox_18.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_10.addWidget(self.checkBox_18)

        self.pushButton_3 = QPushButton(self.groupBox_7)
        self.pushButton_3.setObjectName("pushButton_3")
        self.pushButton_3.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.pushButton_3.setAutoDefault(False)

        self.verticalLayout_10.addWidget(self.pushButton_3)

        self.verticalLayout_5.addWidget(self.groupBox_7)

        self.verticalSpacer_4 = QSpacerItem(
            20, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.MinimumExpanding
        )

        self.verticalLayout_5.addItem(self.verticalSpacer_4)

        self.tabWidget.addTab(self.tab_3, "")
        self.tab_4 = QWidget()
        self.tab_4.setObjectName("tab_4")
        self.verticalLayout_18 = QVBoxLayout(self.tab_4)
        self.verticalLayout_18.setObjectName("verticalLayout_18")
        self.groupBox_12 = QGroupBox(self.tab_4)
        self.groupBox_12.setObjectName("groupBox_12")
        self.verticalLayout_17 = QVBoxLayout(self.groupBox_12)
        self.verticalLayout_17.setObjectName("verticalLayout_17")
        self.horizontalLayout_5 = QHBoxLayout()
        self.horizontalLayout_5.setObjectName("horizontalLayout_5")
        self.label_4 = QLabel(self.groupBox_12)
        self.label_4.setObjectName("label_4")

        self.horizontalLayout_5.addWidget(self.label_4)

        self.lineEdit = QLineEdit(self.groupBox_12)
        self.lineEdit.setObjectName("lineEdit")
        self.lineEdit.setFocusPolicy(Qt.FocusPolicy.ClickFocus)

        self.horizontalLayout_5.addWidget(self.lineEdit)

        self.verticalLayout_17.addLayout(self.horizontalLayout_5)

        self.horizontalLayout_6 = QHBoxLayout()
        self.horizontalLayout_6.setObjectName("horizontalLayout_6")
        self.label_5 = QLabel(self.groupBox_12)
        self.label_5.setObjectName("label_5")
        self.label_5.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.horizontalLayout_6.addWidget(self.label_5)

        self.horizontalSlider = QSlider(self.groupBox_12)
        self.horizontalSlider.setObjectName("horizontalSlider")
        self.horizontalSlider.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.horizontalSlider.setMinimum(1)
        self.horizontalSlider.setMaximum(12)
        self.horizontalSlider.setPageStep(1)
        self.horizontalSlider.setOrientation(Qt.Orientation.Horizontal)
        self.horizontalSlider.setTickPosition(QSlider.TickPosition.TicksBelow)

        self.horizontalLayout_6.addWidget(self.horizontalSlider)

        self.label_6 = QLabel(self.groupBox_12)
        self.label_6.setObjectName("label_6")
        self.label_6.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignTrailing
            | Qt.AlignmentFlag.AlignVCenter
        )

        self.horizontalLayout_6.addWidget(self.label_6)

        self.verticalLayout_17.addLayout(self.horizontalLayout_6)

        self.verticalLayout_18.addWidget(self.groupBox_12)

        self.groupBox_4 = QGroupBox(self.tab_4)
        self.groupBox_4.setObjectName("groupBox_4")
        self.verticalLayout_6 = QVBoxLayout(self.groupBox_4)
        self.verticalLayout_6.setObjectName("verticalLayout_6")
        self.horizontalLayout_7 = QHBoxLayout()
        self.horizontalLayout_7.setObjectName("horizontalLayout_7")
        self.label_8 = QLabel(self.groupBox_4)
        self.label_8.setObjectName("label_8")
        self.label_8.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.horizontalLayout_7.addWidget(self.label_8)

        self.horizontalSlider_2 = QSlider(self.groupBox_4)
        self.horizontalSlider_2.setObjectName("horizontalSlider_2")
        self.horizontalSlider_2.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.horizontalSlider_2.setMinimum(3)
        self.horizontalSlider_2.setMaximum(12)
        self.horizontalSlider_2.setPageStep(1)
        self.horizontalSlider_2.setOrientation(Qt.Orientation.Horizontal)
        self.horizontalSlider_2.setTickPosition(QSlider.TickPosition.TicksBelow)

        self.horizontalLayout_7.addWidget(self.horizontalSlider_2)

        self.label_7 = QLabel(self.groupBox_4)
        self.label_7.setObjectName("label_7")
        self.label_7.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignTrailing
            | Qt.AlignmentFlag.AlignVCenter
        )

        self.horizontalLayout_7.addWidget(self.label_7)

        self.verticalLayout_6.addLayout(self.horizontalLayout_7)

        self.verticalLayout_18.addWidget(self.groupBox_4)

        self.verticalSpacer_5 = QSpacerItem(
            20, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.MinimumExpanding
        )

        self.verticalLayout_18.addItem(self.verticalSpacer_5)

        self.tabWidget.addTab(self.tab_4, "")
        self.tab_5 = QWidget()
        self.tab_5.setObjectName("tab_5")
        self.verticalLayout_13 = QVBoxLayout(self.tab_5)
        self.verticalLayout_13.setObjectName("verticalLayout_13")
        self.groupBox_9 = QGroupBox(self.tab_5)
        self.groupBox_9.setObjectName("groupBox_9")
        self.verticalLayout_15 = QVBoxLayout(self.groupBox_9)
        self.verticalLayout_15.setObjectName("verticalLayout_15")
        self.checkBox_19 = QCheckBox(self.groupBox_9)
        self.checkBox_19.setObjectName("checkBox_19")
        self.checkBox_19.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_15.addWidget(self.checkBox_19)

        self.checkBox_20 = QCheckBox(self.groupBox_9)
        self.checkBox_20.setObjectName("checkBox_20")
        self.checkBox_20.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.verticalLayout_15.addWidget(self.checkBox_20)

        self.checkBox_12 = QCheckBox(self.groupBox_9)
        self.checkBox_12.setObjectName("checkBox_12")

        self.verticalLayout_15.addWidget(self.checkBox_12)

        self.checkBox_21 = QCheckBox(self.groupBox_9)
        self.checkBox_21.setObjectName("checkBox_21")

        self.verticalLayout_15.addWidget(self.checkBox_21)

        self.horizontalLayout = QHBoxLayout()
        self.horizontalLayout.setObjectName("horizontalLayout")
        self.pushButton_5 = QPushButton(self.groupBox_9)
        self.pushButton_5.setObjectName("pushButton_5")
        self.pushButton_5.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.horizontalLayout.addWidget(self.pushButton_5)

        self.pushButton_6 = QPushButton(self.groupBox_9)
        self.pushButton_6.setObjectName("pushButton_6")
        self.pushButton_6.setFocusPolicy(Qt.FocusPolicy.NoFocus)

        self.horizontalLayout.addWidget(self.pushButton_6)

        self.verticalLayout_15.addLayout(self.horizontalLayout)

        self.verticalLayout_13.addWidget(self.groupBox_9)

        self.verticalSpacer_3 = QSpacerItem(
            20, 307, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.MinimumExpanding
        )

        self.verticalLayout_13.addItem(self.verticalSpacer_3)

        self.tabWidget.addTab(self.tab_5, "")

        self.verticalLayout.addWidget(self.tabWidget)

        self.buttonBox = QDialogButtonBox(self.frame)
        self.buttonBox.setObjectName("buttonBox")
        self.buttonBox.setStandardButtons(
            QDialogButtonBox.StandardButton.Cancel
            | QDialogButtonBox.StandardButton.Save
        )

        self.verticalLayout.addWidget(self.buttonBox)

        self.horizontalLayout_2.addWidget(self.frame)

        self.retranslateUi(SettingsDialog)

        self.tabWidget.setCurrentIndex(0)

        QMetaObject.connectSlotsByName(SettingsDialog)

    # setupUi

    def retranslateUi(self, SettingsDialog):
        SettingsDialog.setWindowTitle(
            QCoreApplication.translate("SettingsDialog", "Settings", None)
        )
        self.groupBox.setTitle(
            QCoreApplication.translate("SettingsDialog", "Startup", None)
        )
        self.checkBox.setText(
            QCoreApplication.translate("SettingsDialog", "Restore window state", None)
        )
        self.checkBox_2.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Restore the last song played", None
            )
        )
        self.checkBox_3.setText(
            QCoreApplication.translate("SettingsDialog", "Restore zoom factor", None)
        )
        self.groupBox_8.setTitle(
            QCoreApplication.translate("SettingsDialog", "Appearance", None)
        )
        self.checkBox_7.setText(
            QCoreApplication.translate("SettingsDialog", "Light theme", None)
        )
        self.label.setText(
            QCoreApplication.translate("SettingsDialog", "Tray icons color", None)
        )
        self.comboBox_2.setItemText(
            0, QCoreApplication.translate("SettingsDialog", "Auto", None)
        )
        self.comboBox_2.setItemText(
            1, QCoreApplication.translate("SettingsDialog", "Dark", None)
        )
        self.comboBox_2.setItemText(
            2, QCoreApplication.translate("SettingsDialog", "Light", None)
        )

        self.groupBox_10.setTitle(
            QCoreApplication.translate("SettingsDialog", "Features", None)
        )
        self.checkBox_14.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Windows taskbar integration", None
            )
        )
        self.checkBox_10.setText(
            QCoreApplication.translate("SettingsDialog", "System tray icon", None)
        )
        self.checkBox_11.setText(
            QCoreApplication.translate("SettingsDialog", "Discord Rich Presence", None)
        )
        # if QT_CONFIG(tooltip)
        self.checkBox_13.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                '<html><head/><body><p>\u2022 Ctrl + Shift + Space: Play/Pause.<br/>\u2022 Ctrl + Shift + Left: Previous.<br/>\u2022 Ctrl + Shift + Right: Next.<br/>\u2022 Ctrl + Shift + Up: Volume up.<br/>\u2022 Ctrl + Shift + Down: Volume down.</p><p><span style=" font-style:italic;">It may not work on Wayland.</span></p></body></html>',
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.checkBox_13.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Global playback hotkeys*", None
            )
        )
        self.tabWidget.setTabText(
            self.tabWidget.indexOf(self.tab),
            QCoreApplication.translate("SettingsDialog", "General", None),
        )
        self.groupBox_2.setTitle(
            QCoreApplication.translate("SettingsDialog", "Features", None)
        )
        self.checkBox_8.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Full-screen mode support", None
            )
        )
        self.checkBox_9.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Animated scrolling support", None
            )
        )
        self.groupBox_5.setTitle(
            QCoreApplication.translate("SettingsDialog", "Cookies", None)
        )
        self.checkBox_15.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Do not save cookies to disk", None
            )
        )
        self.pushButton_4.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Delete all saved cookies", None
            )
        )
        self.tabWidget.setTabText(
            self.tabWidget.indexOf(self.tab_2),
            QCoreApplication.translate("SettingsDialog", "Web engine", None),
        )
        self.groupBox_3.setTitle(
            QCoreApplication.translate("SettingsDialog", "yt-dlp", None)
        )
        # if QT_CONFIG(tooltip)
        self.label_3.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "All of these formats are provided by YouTube itself, so the audio is not transcoded.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.label_3.setText(
            QCoreApplication.translate("SettingsDialog", "Format*", None)
        )
        self.comboBox_3.setItemText(
            0, QCoreApplication.translate("SettingsDialog", "Opus", None)
        )
        self.comboBox_3.setItemText(
            1, QCoreApplication.translate("SettingsDialog", "M4A", None)
        )
        self.comboBox_3.setItemText(
            2, QCoreApplication.translate("SettingsDialog", "MP4", None)
        )
        self.comboBox_3.setItemText(
            3, QCoreApplication.translate("SettingsDialog", "WebM", None)
        )

        self.checkBox_4.setText(
            QCoreApplication.translate("SettingsDialog", "Use cookies", None)
        )
        self.checkBox_6.setText(
            QCoreApplication.translate("SettingsDialog", "Auto update", None)
        )
        self.checkBox_17.setText(
            QCoreApplication.translate("SettingsDialog", "Embed metadata", None)
        )
        # if QT_CONFIG(tooltip)
        self.checkBox_16.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "The system's yt-dlp will be used, if available.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.checkBox_16.setText(
            QCoreApplication.translate("SettingsDialog", "Prefer system yt-dlp*", None)
        )
        # if QT_CONFIG(tooltip)
        self.pushButton.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "This will not remove the system version of yt-dlp - only the built-in version.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.pushButton.setText(
            QCoreApplication.translate("SettingsDialog", "Remove from device*", None)
        )
        self.groupBox_6.setTitle(
            QCoreApplication.translate("SettingsDialog", "FFmpeg", None)
        )
        # if QT_CONFIG(tooltip)
        self.checkBox_5.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "The system's FFmpeg will be used, if available.\n"
                "If you encounter errors, make sure that yt-dlp is compatible with your version of FFmpeg.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.checkBox_5.setText(
            QCoreApplication.translate("SettingsDialog", "Prefer system FFmpeg*", None)
        )
        # if QT_CONFIG(tooltip)
        self.pushButton_2.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "This will not remove the system version of FFmpeg - only the built-in version.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.pushButton_2.setText(
            QCoreApplication.translate("SettingsDialog", "Remove from device*", None)
        )
        self.groupBox_7.setTitle(
            QCoreApplication.translate("SettingsDialog", "Deno", None)
        )
        # if QT_CONFIG(tooltip)
        self.checkBox_18.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "The system's Deno will be used, if available.\n"
                "If you encounter errors, make sure that yt-dlp is compatible with your version of Deno.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.checkBox_18.setText(
            QCoreApplication.translate("SettingsDialog", "Prefer system Deno*", None)
        )
        # if QT_CONFIG(tooltip)
        self.pushButton_3.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "This will not remove the system version of Deno - only the built-in version.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.pushButton_3.setText(
            QCoreApplication.translate("SettingsDialog", "Remove from device*", None)
        )
        self.tabWidget.setTabText(
            self.tabWidget.indexOf(self.tab_3),
            QCoreApplication.translate("SettingsDialog", "Tools", None),
        )
        self.groupBox_12.setTitle(
            QCoreApplication.translate("SettingsDialog", "AudD API", None)
        )
        # if QT_CONFIG(tooltip)
        self.label_4.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "To get more than 10 recognitions, obtain a token from the AudD API dashboard.\n"
                "Alternatively, please wait; recognitions should be restored shortly.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.label_4.setText(
            QCoreApplication.translate("SettingsDialog", "Token*", None)
        )
        self.lineEdit.setPlaceholderText(
            QCoreApplication.translate(
                "SettingsDialog", "Enter your AudD token here", None
            )
        )
        self.label_5.setText(
            QCoreApplication.translate("SettingsDialog", "Recording lenght", None)
        )
        # if QT_CONFIG(tooltip)
        self.horizontalSlider.setToolTip("")
        # endif // QT_CONFIG(tooltip)
        self.label_6.setText(QCoreApplication.translate("SettingsDialog", "1s", None))
        self.groupBox_4.setTitle(
            QCoreApplication.translate("SettingsDialog", "Shazam API", None)
        )
        self.label_8.setText(
            QCoreApplication.translate("SettingsDialog", "Recording lenght", None)
        )
        # if QT_CONFIG(tooltip)
        self.horizontalSlider_2.setToolTip("")
        # endif // QT_CONFIG(tooltip)
        self.label_7.setText(QCoreApplication.translate("SettingsDialog", "1s", None))
        self.tabWidget.setTabText(
            self.tabWidget.indexOf(self.tab_4),
            QCoreApplication.translate("SettingsDialog", "Music recognition", None),
        )
        self.groupBox_9.setTitle(
            QCoreApplication.translate("SettingsDialog", "Misc", None)
        )
        self.checkBox_19.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Check for updates at startup", None
            )
        )
        # if QT_CONFIG(tooltip)
        self.checkBox_20.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "Allows navigation to or entry of any URL (not recommended).",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.checkBox_20.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Disable navigation restrictions*", None
            )
        )
        # if QT_CONFIG(tooltip)
        self.checkBox_12.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                '<html><head/><body><p>Try turning it off if something seems broken.</p><p><span style=" font-style:italic;">Uses the Disconnect tracker list (disconnect.me).</span></p></body></html>',
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.checkBox_12.setText(
            QCoreApplication.translate("SettingsDialog", "Block Google trackers*", None)
        )
        # if QT_CONFIG(tooltip)
        self.checkBox_21.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "Don't turn it on unless you know what you're doing and unless it's absolutely necessary.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.checkBox_21.setText(
            QCoreApplication.translate(
                "SettingsDialog", "Identify as Google Chrome*", None
            )
        )
        # if QT_CONFIG(tooltip)
        self.pushButton_5.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "We recommend attaching the `app.log` file from this folder to your bug report on GitHub.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.pushButton_5.setText(
            QCoreApplication.translate("SettingsDialog", "Logs folder*", None)
        )
        # if QT_CONFIG(tooltip)
        self.pushButton_6.setToolTip(
            QCoreApplication.translate(
                "SettingsDialog",
                "Drag and drop the `.js` files (scripts) that should run on YT Music and/or other pages into this folder.\n"
                "You can write them yourself or get them from sites like Greasy Fork.",
                None,
            )
        )
        # endif // QT_CONFIG(tooltip)
        self.pushButton_6.setText(
            QCoreApplication.translate("SettingsDialog", "Plugins folder*", None)
        )
        self.tabWidget.setTabText(
            self.tabWidget.indexOf(self.tab_5),
            QCoreApplication.translate("SettingsDialog", "Advanced", None),
        )

    # retranslateUi
