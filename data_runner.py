from __future__ import annotations

from collections.abc import Iterable
from pathlib import Path
from typing import Any, Mapping

from constants import BASE_DIR, DEVICE_PRESETS, IMAGE_EXTENSIONS, SUPPORTED_FORMATS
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


def is_image_file(path: Path) -> bool:
    """判断路径是否是批量模式支持的图片文件。"""
    return path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS


def collect_image_files(input_dir: Path, recursive: bool) -> list[Path]:
    """从输入目录中收集待处理图片。"""
    if not input_dir.exists():
        raise FileNotFoundError(f"输入目录不存在: {input_dir}")
    if not input_dir.is_dir():
        raise NotADirectoryError(f"输入路径不是目录: {input_dir}")

    # recursive=True 时扫描所有子目录；否则只扫描当前目录。
    candidates = input_dir.rglob("*") if recursive else input_dir.iterdir()
    image_files = sorted(path for path in candidates if is_image_file(path))
    if not image_files:
        raise ValueError(f"输入目录中没有找到支持的图片文件: {input_dir}")
    return image_files


def normalize_path_values(value: object, key: str) -> list[object]:
    """把 input_paths 配置统一整理成列表。"""
    if value is None:
        return []
    if isinstance(value, (str, Path)):
        return [value]
    if isinstance(value, Iterable):
        return list(value)
    raise ValueError(f"data['{key}'] 必须是路径字符串或路径列表")


def read_input_paths(config: Mapping[str, Any]) -> list[Path]:
    """读取输入图片列表，支持单张、文件列表和目录批量扫描。"""
    input_paths_value = config.get("input_paths")
    raw_input_paths = normalize_path_values(input_paths_value, "input_paths")
    if raw_input_paths:
        # 用户显式配置 input_paths 时，优先按列表处理。
        image_paths = [
            resolve_path(value, f"input_paths[{index}]")
            for index, value in enumerate(raw_input_paths)
        ]
        for path in image_paths:
            if not path.exists():
                raise FileNotFoundError(f"输入图片不存在: {path}")
            if not path.is_file():
                raise IsADirectoryError(f"input_paths 中的路径不是文件: {path}")
        return image_paths

    # auto_scan_input 是新的直观开关；batch 保留为旧配置兼容。
    batch = read_bool(config, "batch", False)
    auto_scan_input = read_bool(config, "auto_scan_input", batch)
    recursive = read_bool(config, "recursive", False)
    input_path = resolve_path(config.get("input_path"), "input_path")

    if input_path.is_dir():
        if not auto_scan_input:
            raise ValueError(
                "input_path 是目录时，请把 data['auto_scan_input'] 设置为 True"
            )
        return collect_image_files(input_path, recursive)

    if not input_path.exists():
        raise FileNotFoundError(f"输入图片不存在: {input_path}")
    if not input_path.is_file():
        raise IsADirectoryError(f"输入路径不是文件: {input_path}")
    return [input_path]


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
    input_paths = read_input_paths(config)
    output_dir = resolve_path(config.get("output_dir"), "output_dir")
    create_name_folder = read_bool(config, "create_name_folder", len(input_paths) > 1)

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

    saved_files: list[Path] = []
    for input_path in input_paths:
        # 批量分类管理：每张原图放进 output_dir/原图文件名/。
        image_output_dir = output_dir / input_path.stem if create_name_folder else output_dir
        saved_files.extend(
            split_image(
                input_path=input_path,
                output_dir=image_output_dir,
                tile_width=tile_width,
                tile_height=tile_height,
                overlap=overlap,
                output_format=output_format,
                prefix=prefix,
                keep_tail=keep_tail,
                clear_old=clear_old,
            )
        )

    return saved_files
