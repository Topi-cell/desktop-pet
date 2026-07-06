"""桌面宠物 - 图片处理模块"""
import ssl
from PIL import Image
from rembg import remove

# 禁用 SSL 证书验证（解决 GitHub 下载模型的 SSL 问题）
ssl._create_default_https_context = ssl._create_unverified_context


def remove_background(image_path):
    """去除图片背景，返回透明 PNG 的 PIL Image 对象。
    
    Args:
        image_path: 图片文件路径
        
    Returns:
        PIL.Image: 去除背景后的透明图片
        
    Raises:
        FileNotFoundError: 图片文件不存在
        Exception: rembg 处理失败
    """
    try:
        input_image = Image.open(image_path)
        # 确保是 RGB 模式
        if input_image.mode != 'RGB':
            input_image = input_image.convert('RGB')
        
        # 使用 rembg 去除背景
        output_image = remove(input_image)
        return output_image
    except Exception as e:
        raise Exception(f"背景去除失败：{e}")


def resize_image(image, target_size=(200, 200)):
    """缩放图片到目标尺寸，保持比例，居中放置在透明画布上。
    
    Args:
        image: PIL Image 对象
        target_size: 目标尺寸 (宽，高)
        
    Returns:
        PIL.Image: 缩放后的图片，放置在透明画布中央
    """
    # 计算缩放比例，保持宽高比
    image.thumbnail(target_size, Image.Resampling.LANCZOS)
    
    # 创建透明画布
    canvas = Image.new('RGBA', target_size, (0, 0, 0, 0))
    
    # 计算居中位置
    offset_x = (target_size[0] - image.width) // 2
    offset_y = (target_size[1] - image.height) // 2
    
    # 粘贴图片到画布中央
    canvas.paste(image, (offset_x, offset_y), image if image.mode == 'RGBA' else None)
    
    return canvas


def pil_to_pixmap(pil_image):
    """将 PIL Image 转换为 QPixmap。
    
    Args:
        pil_image: PIL Image 对象
        
    Returns:
        QPixmap: Qt 图片对象
    """
    from PyQt5.QtGui import QPixmap, QImage
    from PyQt5.QtCore import Qt
    
    # 确保是 RGBA 模式
    if pil_image.mode != 'RGBA':
        pil_image = pil_image.convert('RGBA')
    
    # 转换为 QImage
    data = pil_image.tobytes()
    qimage = QImage(data, pil_image.width, pil_image.height, QImage.Format_RGBA8888)
    
    # 转换为 QPixmap
    pixmap = QPixmap.fromImage(qimage)
    return pixmap
