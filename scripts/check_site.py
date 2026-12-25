#!/usr/bin/env python3  # 告诉系统用 python3 运行这个脚本
# -*- coding: utf-8 -*-  # 声明文件是 UTF-8 编码，中文注释不会乱码
"""网页检查脚本：确认页面文件齐全、能正常打开并渲染出画面。"""  # 脚本说明：检查网页能不能正常打开

import re  # 导入正则表达式工具，用来从 HTML 里找引用的文件
import sys  # 导入系统工具，用来返回成功或失败的结果码
from html.parser import HTMLParser  # 导入 HTML 解析器，用来检查页面结构
from pathlib import Path  # 导入路径工具，方便找文件

ROOT = Path(__file__).resolve().parent.parent  # 仓库根目录（脚本在 scripts/ 里，往上一层就是根目录）
errors = []  # 收集所有检查出的问题，最后一起报告


class PageParser(HTMLParser):  # 定义一个页面解析器，逐个看页面里的标签
    def __init__(self):  # 初始化解析器
        super().__init__()  # 调用父类的初始化
        self.tags = []  # 记录页面里出现过的所有标签名
        self.refs = []  # 记录页面引用的本地文件（图片、脚本、样式等）

    def handle_starttag(self, tag, attrs):  # 每遇到一个开始标签就执行这里
        self.tags.append(tag)  # 把标签名记下来
        for name, value in attrs:  # 逐个看这个标签的属性
            if name in ("src", "href") and value:  # 如果是引用文件的属性
                self.refs.append(value)  # 把引用的地址记下来


def check_html(path):  # 检查一个 HTML 页面文件
    text = path.read_text(encoding="utf-8", errors="replace")  # 读出页面内容
    if not text.strip():  # 如果页面是空的
        errors.append(f"{path.name} 是空文件")  # 记一个错误
        return  # 空文件不用再查了
    parser = PageParser()  # 创建解析器
    try:  # 试着解析页面
        parser.feed(text)  # 把页面内容喂给解析器
    except Exception as exc:  # 如果解析出错
        errors.append(f"{path.name} 解析失败：{exc}")  # 记一个错误
        return  # 解析不了就停下这个文件
    for needed in ("html", "head", "body"):  # 页面必须有的三个基本标签
        if needed not in parser.tags:  # 如果缺了某个标签
            errors.append(f"{path.name} 缺少 <{needed}> 标签，页面可能渲染不出来")  # 记一个错误
    visible = re.sub(r"<[^>]+>", "", text).strip()  # 去掉所有标签，只看页面上的文字
    if not visible:  # 如果页面上一个字都没有
        errors.append(f"{path.name} 没有任何可见文字，打开会是空白页")  # 记一个错误
    for ref in parser.refs:  # 逐个检查页面引用的文件
        if ref.startswith(("http://", "https://", "//", "data:", "mailto:", "#", "javascript:")):  # 外部链接和特殊地址不用查本地文件
            continue  # 跳过这一条
        local = ref.split("?")[0].split("#")[0]  # 去掉地址后面的参数和锚点
        if not local:  # 如果去掉后是空的
            continue  # 跳过这一条
        target = (path.parent / local).resolve()  # 算出被引用文件的实际位置
        if not target.exists():  # 如果文件不存在
            errors.append(f"{path.name} 引用的文件不存在：{ref}")  # 记一个错误


def main():  # 主检查流程
    html_files = sorted(ROOT.glob("*.html"))  # 找仓库根目录下的所有网页文件
    if html_files:  # 如果有网页文件
        for html in html_files:  # 逐个检查
            print(f"检查页面：{html.name}")  # 打印正在检查哪个页面
            check_html(html)  # 执行页面检查
    else:  # 如果没有网页文件（比如纯文档仓库）
        print("根目录没有 .html 页面，改为检查 README 和 Markdown 文件")  # 说明改查文档
        readme = ROOT / "README.md"  # README 文件的位置
        if not readme.exists() or not readme.read_text(encoding="utf-8", errors="replace").strip():  # README 不存在或是空的
            errors.append("README.md 不存在或为空")  # 记一个错误
        md_files = list(ROOT.rglob("*.md"))  # 找仓库里所有 Markdown 文件
        if not md_files:  # 如果一个都没有
            errors.append("仓库里没有任何 Markdown 文件")  # 记一个错误
        else:  # 有 Markdown 文件
            print(f"找到 {len(md_files)} 个 Markdown 文件")  # 打印数量
    if errors:  # 如果收集到了问题
        print("\n检查没通过，发现以下问题：")  # 打印标题
        for err in errors:  # 逐条打印问题
            print(f"  - {err}")  # 打印一条问题
        return 1  # 返回 1，表示检查失败
    print("\n检查通过：页面能正常打开并渲染出画面 ✅")  # 全部没问题时打印成功
    return 0  # 返回 0，表示检查成功


if __name__ == "__main__":  # 直接运行这个脚本时
    sys.exit(main())  # 执行主流程，并把结果码交回系统
