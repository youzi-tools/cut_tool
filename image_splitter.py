from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Iterable

from PIL import Image, ImageOps

from constants import LOSSLESS_FORMATS, SUPPORTED_FORMATS


def iter_boxes(
    image_width: int,
    image_height: int,
    tile_width: int,
    tile_height: int,
    overlap: int,
    keep_tail: bool,
) -> Iterable[tuple[int, int, int, int, int, int]]:
    """生成每一张切片的裁剪区域。

    返回值里的坐标顺序是 row, column, left, top, right, bottom。
    Pillow 的 crop 使用左上角和右下角坐标，右下角不包含在裁剪范围内。
    """
    if overlap >= tile_height:
        raise ValueError("重叠高度必须小于切片高度")

    # 每次向下移动的距离。overlap 越大，下一张图和上一张图重叠越多。
    step_y = tile_height - overlap

    # 图片宽度超过切片宽度时，会按列继续切；普通长截图一般只有 1 列。
    column_count = math.ceil(image_width / tile_width)

    # 先只计算每一行的 top 坐标，后面再组合左右坐标。
    row_starts: list[int] = []

    if keep_tail:
        if image_height <= tile_height:
            # 原图高度不足一个切片时，只能从顶部开始切一张。
            row_starts = [0]
        else:
            # 第一张永远从顶部开始。
            top = 0
            row_starts.append(top)

            # 不断向下移动，直到下一张会覆盖到图片底部。
            while top + tile_height < image_height:
                # 正常情况下，下一张从当前 top 加 step_y 开始。
                next_top = top + step_y

                # 如果剩余高度不足完整切片，就把最后一张向上推。
                # 这样最后一张的 bottom 正好贴住原图底部，并保持完整高度。
                if next_top + tile_height >= image_height:
                    next_top = image_height - tile_height

                # 防止极端尺寸或重叠设置导致坐标重复，从而死循环。
                if next_top == row_starts[-1]:
                    break

                # 保存这一行的起始位置，并继续计算下一行。
                row_starts.append(next_top)
                top = next_top
    else:
        # keep_tail 为 False 时，只保留完整切片，不补最后不足高度的部分。
        top = 0
        while top + tile_height <= image_height:
            row_starts.append(top)
            top += step_y

    for row, top in enumerate(row_starts, start=1):
        # bottom 不能超过原图高度；正常完整切片时等于 top + tile_height。
        bottom = min(top + tile_height, image_height)

        for column in range(column_count):
            # 按列计算横向裁剪范围。
            left = column * tile_width
            right = min(left + tile_width, image_width)

            # left 已经超出图片宽度时，不再继续生成后面的列。
            if left >= image_width:
                break

            # 不保留尾图时，右侧不足完整宽度的切片也会被跳过。
            if not keep_tail and right - left < tile_width:
                continue

            # 交给 split_image() 真正执行 crop。
            yield row, column + 1, left, top, right, bottom


def choose_output_format(input_format: str | None, requested_format: str) -> str:
    """根据用户配置和原图格式，决定最终输出格式。"""
    if requested_format != "auto":
        # 用户明确指定格式时，直接尊重用户配置。
        return requested_format

    normalized = (input_format or "").lower()
    if normalized in LOSSLESS_FORMATS:
        # 原图是无损格式时，auto 模式沿用原格式。
        return normalized

    # JPG 等有损格式默认转 PNG，避免二次压缩造成更明显的画质损失。
    return "png"


def save_tile(image: Image.Image, output_path: Path, output_format: str) -> None:
    """保存单张切片，并尽量避免额外画质损失。"""
    save_kwargs: dict[str, object] = {}
    pillow_format = output_format.upper()

    if output_format in {"jpg", "jpeg"}:
        # JPEG 使用最高质量并关闭色度抽样，尽量减少重新保存带来的损失。
        pillow_format = "JPEG"
        save_kwargs.update({"quality": 100, "subsampling": 0})
        if image.mode in {"RGBA", "LA", "P"}:
            # JPEG 不支持透明通道或调色板模式，需要转成 RGB。
            image = image.convert("RGB")
    elif output_format == "png":
        # PNG 是无损格式；compress_level=0 让保存更快，也不会改变像素。
        save_kwargs.update({"compress_level": 0})

    image.save(output_path, format=pillow_format, **save_kwargs)


def clear_old_tiles(output_dir: Path, prefix: str) -> None:
    """清理当前前缀生成过的旧切片，避免新旧结果混在一起。"""
    if not output_dir.exists():
        return

    # 只匹配本程序生成的文件名，例如: 测试图片_r001_c001.png。
    suffixes = "|".join(re.escape(item) for item in SUPPORTED_FORMATS if item != "auto")
    pattern = re.compile(
        rf"^{re.escape(prefix)}_r\d{{3}}_c\d{{3}}\.(?:{suffixes})$",
        re.IGNORECASE,
    )

    for path in output_dir.iterdir():
        # 只删除匹配当前前缀的文件，不碰用户放在输出目录里的其他内容。
        if path.is_file() and pattern.match(path.name):
            path.unlink()


def split_image(
    input_path: Path,
    output_dir: Path,
    tile_width: int,
    tile_height: int,
    overlap: int = 0,
    output_format: str = "auto",
    prefix: str | None = None,
    keep_tail: bool = True,
    clear_old: bool = False,
) -> list[Path]:
    """按指定尺寸切割图片，并返回所有生成文件的路径。"""
    if not input_path.exists():
        raise FileNotFoundError(f"输入图片不存在: {input_path}")
    if not input_path.is_file():
        raise IsADirectoryError(f"输入路径不是文件: {input_path}")

    # 输出目录不存在时自动创建。
    output_dir.mkdir(parents=True, exist_ok=True)
    saved_files: list[Path] = []

    with Image.open(input_path) as original:
        # 根据 EXIF 自动校正方向，避免手机图片方向看起来不对。
        image = ImageOps.exif_transpose(original)

        # 提前加载像素数据，后续 crop 时不再依赖底层文件句柄。
        image.load()

        # 确定实际输出格式和扩展名。
        chosen_format = choose_output_format(original.format, output_format)
        extension = "jpg" if chosen_format == "jpeg" else chosen_format

        # 默认用原图文件名作为输出文件名前缀。
        name_prefix = prefix or input_path.stem

        if clear_old:
            clear_old_tiles(output_dir, name_prefix)

        # 遍历所有裁剪区域，每个区域保存为一张图片。
        for row, column, left, top, right, bottom in iter_boxes(
            image.width,
            image.height,
            tile_width,
            tile_height,
            overlap,
            keep_tail,
        ):
            # crop 只是截取原图像素，不会缩放或重采样。
            tile = image.crop((left, top, right, bottom))

            # 文件名包含行列编号，排序后就是原图从上到下、从左到右的顺序。
            output_path = output_dir / f"{name_prefix}_r{row:03d}_c{column:03d}.{extension}"
            save_tile(tile, output_path, chosen_format)
            saved_files.append(output_path)

    return saved_files
