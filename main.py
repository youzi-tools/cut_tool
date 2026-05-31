from __future__ import annotations

from data_runner import split_image_by_data
from settings import data


def main() -> int:
    try:
        # 入口只负责读取 settings.py 里的 data，并把它交给业务层处理。
        saved_files = split_image_by_data(data)
    except Exception as exc:
        # 所有可预期错误都在这里统一打印，避免程序直接抛出英文堆栈。
        print(f"错误: {exc}")
        return 1

    # 输出本次保存结果，方便用户直接找到生成的图片。
    print(f"完成。已保存 {len(saved_files)} 个文件。")
    for path in saved_files:
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
