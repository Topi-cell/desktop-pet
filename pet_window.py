"""桌面宠物 - 宠物窗口类"""
from PyQt5.QtWidgets import QLabel, QWidget, QApplication
from PyQt5.QtCore import Qt, QPoint, QRect
from PyQt5.QtGui import QPixmap

import position_store
from animations import build_idle_animator


class PetWindow(QWidget):
    """透明无边框置顶窗口，用于显示桌面宠物图片。"""

    def __init__(self):
        super().__init__()
        self._init_window()
        self._init_image_label()
        self._drag_position = QPoint()
        self._dragging = False
        self._idle_animator = None
        self._image_label_base_pos = QPoint(0, 0)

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
        self._image_label_base_pos = QPoint(0, 0)
        self.image_label.move(self._image_label_base_pos)
        self._start_idle_animation()

    def load_image(self, file_path):
        """从文件路径加载图片。"""
        pixmap = QPixmap(file_path)
        if not pixmap.isNull():
            self.set_pixmap(pixmap)

    def _start_idle_animation(self):
        """启动待机动画（呼吸 + 眨眼）。"""
        self._stop_idle_animation()
        self._idle_animator = build_idle_animator(
            self, self.image_label, self._image_label_base_pos
        )
        self._idle_animator.start()

    def _stop_idle_animation(self):
        """停止待机动画并清理资源。"""
        if self._idle_animator is not None:
            try:
                self._idle_animator.stop()
            except Exception:
                pass
            self._idle_animator = None
        # 清掉 image_label 上的 OpacityEffect，避免下次启动时叠加
        effect = self.image_label.graphicsEffect()
        if effect is not None:
            self.image_label.setGraphicsEffect(None)
        self.image_label.setOpacity(1.0) if hasattr(self.image_label, "setOpacity") else None
        self.image_label.move(self._image_label_base_pos)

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
            # 拖拽时暂停呼吸动画避免抖动，眨眼可以继续（它改透明度不影响 pos）
            self._pause_breathing_during_drag()
            event.accept()

    def mouseMoveEvent(self, event):
        if self._dragging and event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._drag_position)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton and self._dragging:
            self._dragging = False
            self._persist_position()
            self._resume_breathing_after_drag()
            event.accept()

    def moveEvent(self, event):
        """拖动过程中也实时夹紧，避免拖出屏幕。"""
        super().moveEvent(event)
        if self._dragging:
            screen = QApplication.primaryScreen().geometry()
            x, y = self._clamp_to_screen(self.x(), self.y(), self.width(), self.height(), screen)
            if (x, y) != (self.x(), self.y()):
                self.move(x, y)

    def closeEvent(self, event):
        """窗口关闭时清理动画，避免后台线程残留。"""
        self._stop_idle_animation()
        super().closeEvent(event)

    def _pause_breathing_during_drag(self):
        """拖拽开始：暂停呼吸动画（label 回到基准位置），眨眼保留。"""
        if self._idle_animator is None:
            return
        # group 索引 0 是 breathing
        breathing = self._idle_animator.animationAt(0)
        if breathing is not None:
            breathing.pause()
            self.image_label.move(self._image_label_base_pos)

    def _resume_breathing_after_drag(self):
        """拖拽结束：恢复呼吸动画。"""
        if self._idle_animator is None:
            return
        breathing = self._idle_animator.animationAt(0)
        if breathing is not None:
            breathing.resume()

    def _persist_position(self):
        """保存当前窗口位置到磁盘。"""
        try:
            position_store.save_position(self.x(), self.y())
        except Exception:
            pass
