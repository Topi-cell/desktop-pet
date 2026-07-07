"""桌面宠物 - 窗口位置持久化"""
import json
import os


_CONFIG_DIR = os.path.join(os.path.expanduser("~"), ".desktop_pet")
_CONFIG_FILE = os.path.join(_CONFIG_DIR, "window_pos.json")


def _ensure_dir():
    os.makedirs(_CONFIG_DIR, exist_ok=True)


def save_position(x, y):
    """保存窗口位置。"""
    _ensure_dir()
    try:
        with open(_CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump({"x": int(x), "y": int(y)}, f)
    except OSError:
        pass


def load_position():
    """读取上次保存的位置；不存在返回 None。"""
    if not os.path.exists(_CONFIG_FILE):
        return None
    try:
        with open(_CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return int(data["x"]), int(data["y"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
