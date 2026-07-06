"""桌面宠物 - 动画定义模块"""
from PyQt5.QtCore import QPropertyAnimation, QEasingCurve, QPoint, QSequentialAnimationGroup


def create_breathing_animation(widget):
    """创建呼吸动画（上下浮动）。"""
    animation = QPropertyAnimation(widget, b"pos")
    animation.setDuration(2000)  # 2秒一个周期
    animation.setStartValue(widget.pos())
    animation.setEndValue(widget.pos() + QPoint(0, -5))  # 向上浮动5px
    animation.setEasingCurve(QEasingCurve.InOutSine)
    return animation


def create_blink_animation(widget):
    """创建眨眼动画（垂直压缩）。"""
    animation = QPropertyAnimation(widget, b"size")
    animation.setDuration(150)
    original_size = widget.size()
    animation.setStartValue(original_size)
    animation.setEndValue(original_size * 0.95)  # 压缩到95%
    animation.setEasingCurve(QEasingCurve.OutQuad)
    return animation
