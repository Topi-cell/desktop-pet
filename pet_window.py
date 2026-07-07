"""桌面宠物 - 宠物窗口类"""
from PyQt5.QtWidgets import QLabel, QWidget, QApplication
from PyQt5.QtCore import Qt, QPoint, QRect
from PyQt5.QtGui import QPixmap

import position_store


class PetWindow(QWidget):
    """透明无边框置顶窗口，用于显示桌面宠物图片。"""

    def __init__(self):
        super().__init__()
        self._init_window()
        self._init_image_label()
        self._drag_position = QPoint()
        self._dragging = False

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

        screen = QApplication.primaryScreen().geometry()
        size = 200
        saved = position_store.load_position()
        if saved is not None:
            x, y = saved
            x, y = self._clamp_to_screen(x, y, size, screen)
        else:
            x = (screen.width() - size) // 2 + screen.x()
            y = (screen.height() - size) // 2 + screen.y()
        self.setGeometry(x, y, size, size)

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

    def _clamp_to_screen(self, x, y, w, h, screen):
        """把窗口位置限制在屏幕可见区域内（至少留 20px 边角）。"""
        margin = 20
        avail = QRect(
            screen.x() + margin,
            screen.y() + margin,
            max(1, screen.width() - 2 * margin - w),
            max(1, screen.height() - 2 * margin - h),
        )
        return avail.x() + min(max(0, x - avail.x()), avail.width()), avail.y() + min(max(0, y - avail.y()), avail.height())

    # ---- 拖拽相关 ----

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self._drag_position = event.globalPos() - self.frameGeometry().topLeft()
            self._dragging = True
            event.accept()

    def mouseMoveEvent(self, event):
        if self._dragging and event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._dragging:
            self._dragging = False
            self._persist_position()
            event.accept()

    def moveEvent(self, event):
        """拖动过程中也实时夹紧，避免拖出屏幕。"""
        super().moveEvent(event)
        if self._dragging:
            screen = QApplication.primaryScreen().geometry()
            x, y = self._clamp_to_screen(self.x(), self.y(), self.width(), self.height(), screen)
            if (x, y) != (self.x(), self.y()):
                self.move(x, y)

    def _persist_position(self):
        """保存当前窗口位置到磁盘。"""
        try:
            position_store.save_position(self.x(), self.y())
        except Exception:
            pass
