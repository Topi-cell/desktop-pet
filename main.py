"""桌面宠物 - 主程序入口"""
import sys
import os

# 提前导入 onnxruntime，确保后端在 rembg 之前初始化
import onnxruntime

# 设置 Qt 平台插件路径
try:
    import PyQt5
    pyqt5_dir = os.path.dirname(PyQt5.__file__)
    qt_plugins_path = os.path.join(pyqt5_dir, "Qt5", "plugins")
    if os.path.exists(qt_plugins_path):
        os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = qt_plugins_path
except ImportError:
    pass

from PyQt5.QtWidgets import QApplication, QFileDialog
from pet_window import PetWindow
from tray_icon import TrayIcon
from image_processor import remove_background, resize_image, pil_to_pixmap


def select_image():
    """弹出文件选择对话框，让用户选择一张图片。"""
    file_path, _ = QFileDialog.getOpenFileName(
        None,
        "选择宠物图片",
        "",
        "图片文件 (*.png *.jpg *.jpeg *.bmp *.gif)",
    )
    return file_path


def process_image(file_path):
    """处理图片：去除背景并缩放。"""
    try:
        image = remove_background(file_path)
        image = resize_image(image, (200, 200))
        pixmap = pil_to_pixmap(image)
        return pixmap
    except Exception as e:
        print(f"图片处理失败: {e}")
        return None


def main():
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)

    pet_window = PetWindow()
    tray = TrayIcon(pet_window)
    tray.show()

    image_path = select_image()
    if image_path:
        pixmap = process_image(image_path)
        if pixmap:
            pet_window.set_pixmap(pixmap)

    pet_window.show()

    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
