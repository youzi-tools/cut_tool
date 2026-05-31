from __future__ import annotations


data: dict[str, object] = {
    # 输入图片路径。相对路径会从当前脚本所在目录开始解析。
    "input_path": "data/input/测试图片.jpg",
    # 输出目录。程序会自动创建目录。
    "output_dir": "data/output",
    # 常用手机截图尺寸预设。"9:16": (1080, 1920)。
    # "preset": "9:16",
    # 如果不想用预设，可以注释掉 preset，然后手动设置 width 和 height。
    "width": 1080,
    "height": 1920,
    # 相邻上下切片的重叠高度，单位像素。
    "overlap": 200,
    # auto: 原图是无损格式就保留，否则输出 png，避免 jpg 二次压缩。
    "output_format": "auto",
    # 输出文件名前缀。None 表示使用原图文件名。
    "prefix": None,
    # True 表示最后剩余高度不足时，向上补足为完整高度。
    "keep_tail": True,
    # True 表示输出前清理当前前缀的旧切片，避免目录里残留上次结果。
    "clear_old_tiles": True,
}
