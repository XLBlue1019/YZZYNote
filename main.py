from PySide6.QtGui import *
from PySide6.QtWidgets import *
from PySide6.QtCore import *

from BlurWindow.blurWindow import GlobalBlur

import sys
import json


APP_VERSION = "0.0.1"


class YZZYNote(QWidget):
    def __init__(self):
        super().__init__()
        self.window_rt_y = None
        self.window_rt_x = None
        self.lock = False
        self.moveable = False
        self.size_changeable = False

        self.screenRect = QApplication.primaryScreen().availableSize()

        self.relative_y = 0
        self.relative_x = 0
        self.relative_y_2 = 0

        self.margin_size = 10

        self.setWindowTitle("YZZYNote")
        self.setWindowIcon(QIcon("./YZZYNoteIcon.png"))
        self.setWindowFlags(Qt.WindowType.FramelessWindowHint | Qt.WindowType.Tool | Qt.WindowType.WindowStaysOnTopHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(800, 600)

        self.WVerticalLayout = QVBoxLayout(self)
        self.WVerticalLayout.setSpacing(0)
        self.WVerticalLayout.setObjectName("WVerticalLayout")
        self.WVerticalLayout.setContentsMargins(0, 0, 0, 0)

        self.widget = QWidget(self)
        self.widget.setObjectName("widget")
        self.WVerticalLayout.addWidget(self.widget)

        self.widgetVerticalLayout = QVBoxLayout(self.widget)
        self.widgetVerticalLayout.setObjectName("widgetVerticalLayout")

        self.titleLabel = QLabel(self.widget)
        self.titleLabel.setObjectName("titleLabel")
        self.widgetVerticalLayout.addWidget(self.titleLabel)

        self.textLabel = QLabel(self.widget)
        self.textLabel.setObjectName("textLabel")
        self.widgetVerticalLayout.addWidget(self.textLabel)

        self.verticalSpacer = QSpacerItem(0, 0, QSizePolicy.Policy.Minimum, QSizePolicy.Policy.Expanding)
        self.widgetVerticalLayout.addItem(self.verticalSpacer)

        self.widgetHorizontalLayout = QHBoxLayout(self.widget)
        self.widgetHorizontalLayout.setObjectName("widgetHorizontalLayout")
        self.setContentsMargins(0, 0, 0, 0)
        self.widgetVerticalLayout.addLayout(self.widgetHorizontalLayout)

        self.sizeChangeButton = self.YZZYNoteButton(self.widget,
                                                "sizeChange",
                                                QIcon("BootstrapIcons/white/arrows-angle-expand.svg"))
        self.widgetHorizontalLayout.addWidget(self.sizeChangeButton)
        self.sizeChangeButton.pressed.connect(self.startSizeChange)
        self.sizeChangeButton.released.connect(self.stopSizeChange)
        self.sizeChangeButton.mouseMoveEvent = self.sizeChangeButtonMouseMoveEvent

        self.horizontalSpacer = QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum)
        self.widgetHorizontalLayout.addItem(self.horizontalSpacer)

        self.moveButton = self.YZZYNoteButton(self.widget,
                                          "move",
                                          QIcon("BootstrapIcons/white/arrows-move.svg"))
        self.widgetHorizontalLayout.addWidget(self.moveButton)
        self.moveButton.pressed.connect(self.startMove)
        self.moveButton.released.connect(self.stopMove)
        self.moveButton.mouseMoveEvent = self.moveButtonMouseMoveEvent

        self.lockButton = self.YZZYNoteButton(self.widget,
                                          "lock",
                                          QIcon("BootstrapIcons/white/unlock.svg"))
        self.widgetHorizontalLayout.addWidget(self.lockButton)
        self.lockButton.clicked.connect(self.switchLockStatus)

        self.systemTrayIcon = SystemTrayIcon(self)
        self.systemTrayIcon.quitActionPressed.connect(lambda: sys.exit())
        self.systemTrayIcon.show()

        self.config = None

        self.setup()

    class YZZYNoteButton(QPushButton):
        def __init__(self, parent, button_name, icon):
            super().__init__(parent)

            self.setObjectName(f"{button_name}PushButton")
            self.setIcon(icon)
            # self.setIconSize(QSize(32, 32))
            self.setStyleSheet(".YZZYNoteButton {"
                               "background-color: rgba(0, 0, 0, 50);"
                               "border-radius: 16px;"
                               "width: 32px;"
                               "height: 32px;"
                               "color: rgb(255, 255, 255);"
                               "}"
                               ".YZZYNoteButton::pressed {"
                               "background-color: rgba(255, 255, 255, 50);"
                               "border-radius: 16px;"
                               "width: 32px;"
                               "height: 32px;"
                               "color: rgb(255, 255, 255);"
                               "}"
                               )

        def mouseMoveEvent(self, event):
            pass

    def setup(self):
        self.config = load_config()

        self.titleLabel.setFont(QFont("Microsoft YaHei", 20, QFont.Weight.Bold))
        self.titleLabel.setStyleSheet(".QLabel {"
                                      "color: rgb(255, 255, 255);"
                                      "}")
        self.titleLabel.setText(self.config["general_settings"]["title"])

        self.textLabel.setFont(QFont("Microsoft YaHei", 16))
        self.textLabel.setStyleSheet(".QLabel {"
                                     "color: rgb(255, 255, 255);"
                                     "}")
        self.textLabel.setText(self.config["general_settings"]["text"])

        if self.config["window_settings"]["window_blur"]:
            GlobalBlur(self.winId(),
                       Acrylic=self.config["window_settings"]["window_acrylic"],
                       Dark=self.config["window_settings"]["window_dark"],
                       QWidget=self.widget)

        self.move(self.config["window_settings"]["position"]["x"],
                  self.config["window_settings"]["position"]["y"])

        self.resize(self.config["window_settings"]["size"]["width"],
                    self.config["window_settings"]["size"]["height"])

        self.lock = self.config["window_settings"]["is_locked"]
        self.updateLockStatus()

        self.show()

    def saveConfig(self, is_setup: bool = True):
        save_config(self.config)
        if is_setup:
            self.setup()

    def startMove(self):
        self.moveable = True
        self.relative_x = QCursor.pos().x() - self.pos().x()
        self.relative_y = QCursor.pos().y() - self.pos().y()

    def stopMove(self):
        print("stop move")
        self.moveable = False
        (self.config["window_settings"]["position"]["x"],
         self.config["window_settings"]["position"]["y"]) = \
            self.pos().x(), self.pos().y()
        self.saveConfig(False)

    def startSizeChange(self):
        self.size_changeable = True
        self.relative_x = QCursor.pos().x() - self.pos().x()
        self.relative_y = QCursor.pos().y() - self.pos().y()
        self.relative_y_2 = self.size().height() - self.relative_y

        self.window_rt_x, self.window_rt_y = self.pos().x() + self.size().width(), self.pos().y()

    def stopSizeChange(self):
        self.size_changeable = False
        (self.config["window_settings"]["size"]["width"],
         self.config["window_settings"]["size"]["height"]) = \
            self.size().width(), self.size().height()
        (self.config["window_settings"]["position"]["x"],
         self.config["window_settings"]["position"]["y"]) = \
            self.pos().x(), self.pos().y()
        self.saveConfig(False)

    def moveButtonMouseMoveEvent(self, event):
        if self.moveable:
            x, y = QCursor.pos().x() - self.relative_x, QCursor.pos().y() - self.relative_y

            if x < 0:
                x = 0
            elif x + self.size().width() > self.screenRect.width():
                x = self.screenRect.width() - self.size().width()
            elif abs(x + self.size().width() - self.screenRect.width()) <= self.margin_size:
                x = self.screenRect.width() - self.size().width()
            elif x <= self.margin_size:
                x = 0

            if y < 0:
                y = 0
            elif y + self.size().height() > self.screenRect.height():
                y = self.screenRect.height() - self.size().height()
            elif abs(y + self.size().height() - self.screenRect.height()) <= self.margin_size:
                y = self.screenRect.height() - self.size().height()
            elif y <= self.margin_size:
                y = 0

            self.move(x, y)
        event.accept()

    def sizeChangeButtonMouseMoveEvent(self, event):
        if self.size_changeable:
            x, y = QCursor.pos().x() - self.relative_x, self.pos().y()

            w, h = self.window_rt_x - x, QCursor.pos().y() - self.window_rt_y + self.relative_y_2

            if w < 200:
                w = 200
                x = self.window_rt_x - 200
            elif w > 1500:
                w = 1500
                x = self.window_rt_x - 1500

            if h < 300:
                h = 300
            elif h > 1500:
                h = 1500

            if x < 0:
                x = 0
                w = self.size().width()
            elif x <= self.margin_size:
                x = 0
                w = self.window_rt_x

            if y + h > self.screenRect.height():
                h = self.size().height()
            elif abs(y + h - self.screenRect.height()) <= self.margin_size:
                h = self.screenRect.height() - y

            self.move(x, y)
            self.resize(w, h)

        event.accept()

    def switchLockStatus(self):
        self.lock = not self.lock
        self.updateLockStatus()
        self.config["window_settings"]["is_locked"] = self.lock
        self.saveConfig()

    def updateLockStatus(self):
        if self.lock:
            self.moveable = False
            self.lockButton.setIcon(QIcon("BootstrapIcons/white/lock.svg"))
            self.moveButton.hide()
            self.sizeChangeButton.hide()
        else:
            self.moveable = False
            self.lockButton.setIcon(QIcon("BootstrapIcons/white/unlock.svg"))
            self.moveButton.show()
            self.sizeChangeButton.show()


class SystemTrayIcon(QSystemTrayIcon):
    quitActionPressed = Signal()

    def __init__(self, parent):
        super().__init__(parent)
        self.setIcon(QIcon("./YZZYNoteIcon.png"))

        self.titleAction = QAction("YZZYNote V1.0.0", self)
        self.quitAction = QAction("退出", self)
        self.quitAction.triggered.connect(lambda: self.quitActionPressed.emit())
        self.githubAction = QAction("打开项目Github主页")
        self.githubAction.triggered.connect(lambda: QDesktopServices.openUrl(QUrl("https://github.com/XLBlue1019/YZZYNote/")))

        self.menu = QMenu(parent)
        self.menu.addAction(self.titleAction)
        self.menu.addSeparator()
        self.menu.addAction(self.quitAction)
        self.menu.addSeparator()
        self.menu.addAction(self.githubAction)

        self.setContextMenu(self.menu)


def main():
    app = QApplication(sys.argv)
    window = YZZYNote()
    sys.exit(app.exec())


default_config_file = {
    "version": APP_VERSION,
    "general_settings": {
        "title": "标题",
        "text": "正文"
    },
    "window_settings": {
        "window_blur": True,
        "window_dark": True,
        "window_acrylic": True,
        "position": {
            "x": 0,
            "y": 0
        },
        "size": {
            "width": 800,
            "height": 600
        },
        "is_locked": False
    }
}


def save_config(content: dict):
    try:
        with open("config.json", "w") as f:
            f.write(json.dumps(content))
    except PermissionError:
        widget = QWidget()
        QMessageBox.warning(widget, "错误", "由于没有足够的权限，无法保存配置文件！")
        sys.exit(1)


def load_config() -> dict:
    try:
        with open("config.json", "r") as f:
            content = json.loads(f.read())
    except FileNotFoundError:
        content = default_config_file
        save_config(content)
    return content


if __name__ == "__main__":
    main()
