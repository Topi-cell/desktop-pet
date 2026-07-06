"""桌面宠物 - 宠物窗口类"""
from PyQt5.QtWidgets import QLabel, QWidget, QApplication
from PyQt5.QtCore import Qt, QPoint
from PyQt5.QtGui import QPixmap


class PetWindow(QWidget):
    """透明无边框置顶窗口，用于显示桌面宠物图片。"""

    def __init__(self):
        super().__init__()
        self._init_window()
        self._init_image_label()
        self._drag_position = QPoint()

    def _init_window(self):
        """设置透明、无边框、置顶的窗口属性。"""
        self.setWindowFlags(
            Qt.FramelessWindowHint
            | Qt.WindowStaysOnTopHint
            | Qt.Tool
            | Qt.SubWindow
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_TransparentForMouseEvents, False)

        # 窗口大小固定为 200x200
        screen = QApplication.primaryScreen().geometry()
        start_x = (screen.width() - 200) // 2 + screen.x()
        start_y = (screen.height() - 200) // 2 + screen.y()
        self.setGeometry(start_x, start_y, 200, 200)

    def _init_image_label(self):
        """创建用于显示宠物图片的 QLabel。"""
        self.image_label = QLabel(self)
        self.image_label.setAlignment(Qt.AlignCenter)
        self.image_label.setGeometry(0, 0, 200, 200)

    def set_pixmap(self, pixmap):
        """加载 QPixmap 到显示区域。"""
        scaled = pixmap.scaled(
            200, 200,
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        self.image_label.setPixmap(scaled)
        self.setFixedSize(scaled.size())
        self.image_label.setFixedSize(scaled.size())

    def load_image(self, file_path):
        """从文件路径加载图片。"""
        pixmap = QPixmap(file_path)
        if not pixmap.isNull():
            self.set_pixmap(pixmap)

    # ---- 拖拽相关 ----

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            event.accept()
