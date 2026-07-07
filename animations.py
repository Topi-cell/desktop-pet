"""桌面宠物 - 待机动画定义。"""
from PyQt5.QtCore import (
    QPropertyAnimation,
    QEasingCurve,
    QPoint,
    QParallelAnimationGroup,
    QSequentialAnimationGroup,
)
from PyQt5.QtWidgets import QGraphicsOpacityEffect


# PyQt5 没暴露 QAbstractAnimation.Infinite / Alternate 枚举，用整数值。
_INFINITE = -1
_ALTERNATE = 2


def create_breathing_animation(target, base_pos, amplitude=4, duration=2000):
    """呼吸动画：垂直方向上下浮动，循环播放。

    Args:
        target: 要应用动画的 QObject（建议用 image_label，避免影响窗口拖拽）。
        base_pos: 浮动中心点 QPoint。
        amplitude: 浮动像素幅度（向上 + 向下）。
        duration: 单次起伏周期（毫秒）。

    Returns:
        QPropertyAnimation
    """
    animation = QPropertyAnimation(target, b"pos")
    animation.setDuration(duration)
    animation.setStartValue(base_pos)
    animation.setEndValue(QPoint(base_pos.x(), base_pos.y() - amplitude))
    animation.setEasingCurve(QEasingCurve.InOutSine)
    animation.setLoopCount(_INFINITE)
    animation.setDirection(_ALTERNATE)
    return animation


def create_blink_animation(target, base_opacity=1.0, duration=4000, blink_duration=140):
    """眨眼动画：长时间维持透明，短暂下沉模拟眨眼。

    使用 QGraphicsOpacityEffect 改透明度，避免改变几何尺寸导致中心错位。

    Args:
        target: 要应用动画的 QWidget。
        base_opacity: 常态透明度（0.0 ~ 1.0）。
        duration: 两次眨眼之间的间隔（毫秒）。
        blink_duration: 单次眨眼持续时间（毫秒）。

    Returns:
        QSequentialAnimationGroup
    """
    effect = QGraphicsOpacityEffect(target)
    effect.setOpacity(base_opacity)
    target.setGraphicsEffect(effect)

    stay = QPropertyAnimation(effect, b"opacity")
    stay.setDuration(max(0, duration - blink_duration))
    stay.setStartValue(base_opacity)
    stay.setEndValue(base_opacity)

    blink = QPropertyAnimation(effect, b"opacity")
    blink.setDuration(blink_duration)
    blink.setKeyValues([
        (0.0, base_opacity),
        (0.5, 0.35),
        (1.0, base_opacity),
    ])
    blink.setEasingCurve(QEasingCurve.InOutQuad)

    group = QSequentialAnimationGroup()
    group.addAnimation(stay)
    group.addAnimation(blink)
    group.setLoopCount(_INFINITE)
    return group


def build_idle_animator(pet_window, image_label, base_pos):
    """组装呼吸 + 眨眼的并行待机动画。

    Args:
        pet_window: 主窗口，仅用于生命周期归属（owner）。
        image_label: 显示图片的 QLabel，呼吸动画作用于它。
        base_pos: image_label 的初始位置 QPoint。

    Returns:
        QParallelAnimationGroup：调用 .start() 后自动循环。
    """
    breathing = create_breathing_animation(image_label, base_pos)
    blinking = create_blink_animation(image_label)

    group = QParallelAnimationGroup(pet_window)
    group.addAnimation(breathing)
    group.addAnimation(blinking)
    return group
