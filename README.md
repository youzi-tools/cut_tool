# 长截图切割工具

一个用 Python 编写的长截图切割程序，可以把一张长截图按照固定宽高裁剪成多张图片。程序只做像素裁剪，不缩放、不重采样，尽量保持原图画质。

## 功能特点

- 按固定宽高切割长截图。
- 支持 `9:16`、`iPhone 15` 等常用尺寸预设。
- 支持自定义宽度、高度。
- 支持单张图片和批量目录处理。
- 批量处理时，每张长截图会输出到独立的同名文件夹。
- 支持相邻切片设置重叠高度。
- 最后一张不足完整高度时，可以从底部向上补足成完整高度。
- 默认输出 PNG，避免 JPG 二次压缩导致画质进一步损失。
- 可在输出前自动清理旧切片，避免新旧结果混在一起。

## 项目结构

```text
cut_tool/
├── main.py             # 程序入口，只负责调用主流程
├── settings.py         # 固定配置 data
├── constants.py        # 常量、输出格式、设备尺寸预设
├── data_runner.py      # 解析 data 配置并调用切割逻辑
├── image_splitter.py   # 图片裁剪、保存、清理旧切片
├── requirements.txt    # Python 依赖
└── data/
    ├── input/          # 建议放输入长截图
    └── output/         # 默认输出目录
```

## 安装依赖

项目依赖 Pillow：

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

如果不用项目里的虚拟环境，也可以使用：

```powershell
pip install -r requirements.txt
```

## 使用方法

1. 把长截图放到 `data/input/` 目录。
2. 修改 `settings.py` 里的 `data` 配置。
3. 运行程序：

```powershell
.\.venv\Scripts\python.exe main.py
```

运行完成后，切片会保存到 `data["output_dir"]` 指定的目录。

## 配置说明

配置文件在 `settings.py`：

```python
data: dict[str, object] = {
    "auto_scan_input": True,
    "batch": True,
    "input_path": "data/input",
    "recursive": False,
    "output_dir": "data/output",
    "create_name_folder": True,
    "width": 1080,
    "height": 1920,
    "overlap": 200,
    "output_format": "auto",
    "prefix": None,
    "keep_tail": True,
    "clear_old_tiles": True,
}
```

字段说明：

| 字段 | 说明 |
| --- | --- |
| `auto_scan_input` | 是否自动扫描 `input_path` 目录下的图片并批量处理。 |
| `batch` | 旧配置兼容项。未设置 `auto_scan_input` 时，`batch=True` 也会触发目录扫描。 |
| `input_path` | 输入路径。单张时填写图片路径，批量时填写图片目录。 |
| `input_paths` | 可选，指定多个图片路径。填写后优先于 `input_path`。 |
| `recursive` | 批量扫描目录时是否递归扫描子目录。 |
| `output_dir` | 输出目录。不存在时程序会自动创建。 |
| `create_name_folder` | 是否为每张原图创建同名输出文件夹。 |
| `preset` | 尺寸预设，例如 `"9:16"`、`"iphone15"`。 |
| `width` | 自定义切片宽度，单位像素。 |
| `height` | 自定义切片高度，单位像素。 |
| `overlap` | 相邻上下切片的重叠高度，单位像素。 |
| `output_format` | 输出格式。`auto` 会尽量避免二次有损压缩。 |
| `prefix` | 输出文件名前缀。`None` 表示使用原图文件名。 |
| `keep_tail` | `True` 时最后不足完整高度的切片会向上补足。 |
| `clear_old_tiles` | `True` 时输出前清理当前前缀的旧切片。 |

## 批量处理

如果要批量处理 `data/input/` 目录下的所有图片，可以这样配置：

```python
data = {
    "auto_scan_input": True,
    "batch": True,
    "input_path": "data/input",
    "recursive": False,
    "output_dir": "data/output",
    "create_name_folder": True,
    "width": 1080,
    "height": 1920,
    "overlap": 0,
    "output_format": "auto",
    "prefix": None,
    "keep_tail": True,
    "clear_old_tiles": True,
}
```

输出目录会按原图文件名分类：

```text
data/output/
├── 长截图1/
│   ├── 长截图1_r001_c001.png
│   └── 长截图1_r002_c001.png
└── 长截图2/
    ├── 长截图2_r001_c001.png
    └── 长截图2_r002_c001.png
```

如果只想指定几张图片处理，可以使用 `input_paths`：

```python
data = {
    "input_paths": [
        "data/input/长截图1.jpg",
        "data/input/长截图2.jpg",
    ],
    "output_dir": "data/output",
    "create_name_folder": True,
    "width": 1080,
    "height": 1920,
    "overlap": 0,
    "output_format": "auto",
    "prefix": None,
    "keep_tail": True,
    "clear_old_tiles": True,
}
```

## 单张处理

如果只处理一张图片，可以这样配置：

```python
data = {
    "auto_scan_input": False,
    "batch": False,
    "input_path": "data/input/测试图片.jpg",
    "output_dir": "data/output",
    "create_name_folder": True,
    "width": 1080,
    "height": 1920,
    "overlap": 0,
    "output_format": "auto",
    "prefix": None,
    "keep_tail": True,
    "clear_old_tiles": True,
}
```

此时输出会进入：

```text
data/output/测试图片/
```

## 尺寸预设

当前内置预设在 `constants.py`：

```python
DEVICE_PRESETS = {
    "9:16": (1080, 1920),
    "9：16": (1080, 1920),
    "iphone15": (1179, 2556),
    "iphone15-pro": (1179, 2556),
    "iphone15-plus": (1290, 2796),
    "iphone15-pro-max": (1290, 2796),
}
```

使用预设时，可以这样配置：

```python
data = {
    "auto_scan_input": False,
    "batch": False,
    "input_path": "data/input/测试图片.jpg",
    "output_dir": "data/output",
    "create_name_folder": True,
    "preset": "9:16",
    "overlap": 0,
    "output_format": "auto",
    "prefix": None,
    "keep_tail": True,
    "clear_old_tiles": True,
}
```

如果同时设置了 `preset` 和 `width` / `height`，程序会优先使用手动填写的 `width` / `height`。

## 输出文件命名

输出文件名格式：

```text
原图文件名_r001_c001.png
原图文件名_r002_c001.png
原图文件名_r003_c001.png
```

其中：

- `r001` 表示第 1 行切片。
- `c001` 表示第 1 列切片。
- 普通长截图通常只有 1 列。

## 关于最后一张切片

当最后剩余高度不足完整切片高度时，程序不会拉伸图片，也不会补白，而是从原图底部向上裁剪出一张完整高度的图片。

例如切片高度是 `1920`，最后只剩 `500` 像素时，最后一张会从底部往上取满 `1920` 像素。因此最后一张会和上一张有一部分重叠，但画质和尺寸都是稳定的。
