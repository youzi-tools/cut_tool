from __future__ import annotations

from pathlib import Path
from typing import Any, Mapping

from constants import BASE_DIR, DEVICE_PRESETS, SUPPORTED_FORMATS
from image_splitter import split_image


def resolve_path(value: object, key: str) -> Path:
    """读取路径配置，并把相对路径转换成项目内的绝对路径。"""
    if value is None or str(value).strip() == "":
        raise ValueError(f"请在 data 中设置 {key}")

    path = Path(str(value)).expanduser()
    if not path.is_absolute():
        # 相对路径统一以项目根目录为基准，而不是以命令执行目录为基准。
        path = BASE_DIR / path
    return path


def read_int(config: Mapping[str, Any], key: str, default: int | None = None) -> int | None:
    """从 data 中读取整数配置。"""
    value = config.get(key, default)
    if value is None:
        return None

    try:
        return int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError(f"data['{key}'] 必须是整数") from exc


def read_bool(config: Mapping[str, Any], key: str, default: bool) -> bool:
    """从 data 中读取布尔配置，同时兼容 true/false 这类字符串写法。"""
    value = config.get(key, default)
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        # 兼容常见的字符串布尔值，方便从外部配置迁移过来。
        normalized = value.strip().lower()
        if normalized in {"true", "1", "yes", "y", "on"}:
            return True
        if normalized in {"false", "0", "no", "n", "off"}:
            return False
    return bool(value)


def read_tile_size(config: Mapping[str, Any]) -> tuple[int, int]:
    """读取最终切片尺寸。width/height 会覆盖 preset 里的默认值。"""
    preset = config.get("preset")
    width = read_int(config, "width")
    height = read_int(config, "height")

    if preset:
        # preset 负责提供常用尺寸，例如 9:16 或 iphone15。
        preset_name = str(preset)
        if preset_name not in DEVICE_PRESETS:
            choices = ", ".join(sorted(DEVICE_PRESETS))
            raise ValueError(f"未知预设: {preset_name}。可用预设: {choices}")

        preset_width, preset_height = DEVICE_PRESETS[preset_name]
        # 如果用户同时写了 width/height，就优先使用用户写的值。
        width = width or preset_width
        height = height or preset_height

    # 没有 preset 时，必须手动提供 width 和 height。
    if width is None or height is None:
        raise ValueError("请在 data 中设置 preset，或同时设置 width 和 height")
    if width <= 0:
        raise ValueError("data['width'] 必须大于 0")
    if height <= 0:
        raise ValueError("data['height'] 必须大于 0")

    return width, height


def split_image_by_data(config: Mapping[str, Any]) -> list[Path]:
    """把 settings.py 里的 data 配置转换成 split_image() 需要的参数。"""
    # 路径类配置。
    input_path = resolve_path(config.get("input_path"), "input_path")
    output_dir = resolve_path(config.get("output_dir"), "output_dir")

    # 尺寸类配置。
    tile_width, tile_height = read_tile_size(config)
    overlap = read_int(config, "overlap", 0) or 0

    # 输出类配置。
    output_format = str(config.get("output_format", "auto")).lower()
    prefix_value = config.get("prefix")
    prefix = None if prefix_value is None else str(prefix_value)

    # 行为开关。
    keep_tail = read_bool(config, "keep_tail", True)
    clear_old = read_bool(config, "clear_old_tiles", False)

    if overlap < 0:
        raise ValueError("data['overlap'] 必须大于等于 0")
    if output_format not in SUPPORTED_FORMATS:
        choices = ", ".join(sorted(SUPPORTED_FORMATS))
        raise ValueError(f"未知输出格式: {output_format}。可用格式: {choices}")

    return split_image(
        input_path=input_path,
        output_dir=output_dir,
        tile_width=tile_width,
        tile_height=tile_height,
        overlap=overlap,
        output_format=output_format,
        prefix=prefix,
        keep_tail=keep_tail,
        clear_old=clear_old,
    )
