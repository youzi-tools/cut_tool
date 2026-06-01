from __future__ import annotations


data: dict[str, object] = {
    # True 表示自动扫描 input_path 目录下的图片并批量处理。
    # False 表示只处理 input_path 指定的单张图片。
    "auto_scan_input": True,
    # 兼容旧配置：没有设置 auto_scan_input 时，batch=True 也会触发目录扫描。
    "batch": True,
    # 输入路径。批量处理时可以写目录，单张处理时写具体图片路径。
    # 相对路径会从当前脚本所在目录开始解析。
    "input_path": "data/input",
    # 也可以直接指定多个文件路径；填写后会优先使用 input_paths。
    # "input_paths": [
    #     "data/input/截图1.jpg",
    #     "data/input/截图2.jpg",
    # ],
    # 批量扫描目录时是否递归扫描子目录。
    "recursive": False,
    # 输出根目录。每张图会输出到 output_dir/原图文件名/ 文件夹。
    "output_dir": "data/output",
    # True 表示每张图片放入以原图文件名命名的独立文件夹，便于分类管理。
    "create_name_folder": True,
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
