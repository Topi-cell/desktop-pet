"""桌面宠物 - 系统托盘图标"""
from PyQt5.QtWidgets import QSystemTrayIcon, QMenu, QAction, QApplication
from PyQt5.QtGui import QIcon, QPixmap, QPainter, QColor
from PyQt5.QtCore import Qt


class TrayIcon(QSystemTrayIcon):
    """系统托盘图标，提供显示/隐藏和退出功能。"""

    def __init__(self, pet_window):
        super().__init__()
        self.pet_window = pet_window
        self._visible = True
        self._init_icon()
        self._init_menu()

    def _init_icon(self):
        """设置托盘图标。"""
        icon = QIcon(self._create_default_icon())
        self.setIcon(icon)
        self.setToolTip("桌面宠物")

    def _create_default_icon(self):
        """创建一个简单的默认托盘图标。"""
        pixmap = QPixmap(32, 32)
        pixmap.fill(Qt.transparent)
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.setBrush(QColor("#FF6B9D"))
        painter.setPen(QColor("#FF4081"))
        painter.drawEllipse(2, 2, 28, 28)
        painter.end()
        return pixmap

    def _init_menu(self):
        """创建托盘右键菜单。"""
        self.menu = QMenu()

        self.toggle_action = QAction("隐藏", self.menu)
        self.toggle_action.triggered.connect(self._toggle_visibility)
        self.menu.addAction(self.toggle_action)

        self.menu.addSeparator()

        self.quit_action = QAction("退出", self.menu)
        self.quit_action.triggered.connect(self._quit)
        self.menu.addAction(self.quit_action)

        self.setContextMenu(self.menu)

    def _toggle_visibility(self):
        """切换宠物窗口的显示/隐藏状态。"""
        self._visible = not self._visible
        if self._visible:
            self.pet_window.show()
            self.toggle_action.setText("隐藏")
        else:
            self.pet_window.hide()
            self.toggle_action.setText("显示")

    def _quit(self):
        """退出应用程序。"""
        self.setVisible(False)
        QApplication.quit()
