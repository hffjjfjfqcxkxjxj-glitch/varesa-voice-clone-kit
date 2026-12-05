#!/usr/bin/env python3
"""抓取 BWIKI 瓦雷莎语音页的台词音频直链，输出 lines.json。

用法: python3 fetch_varesa_lines.py [输出文件]
数据来源: https://wiki.biligame.com/ys/瓦雷莎语音
页面结构: 标题在 font-weight:bold 的 div 里；每条台词紧跟着 4 个
.bikit-audio 元素 (data-src 属性, 冒号转义为 &#58;), 依次是 中/日/英/韩 四种配音,
页面里表格会出现两次, 按标题去重。每条输出 {title, cn, audios[4]}。
音频版权属于米哈游，本脚本只整理公开页面上的直链，供个人学习使用。
"""
import html as htmllib
import json, re, sys, urllib.request

PAGE = "https://wiki.biligame.com/ys/%E7%93%A6%E9%9B%B7%E8%8E%8E%E8%AF%AD%E9%9F%B3"

def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "lines.json"
    req = urllib.request.Request(PAGE, headers={"User-Agent": "Mozilla/5.0"})
    page = urllib.request.urlopen(req, timeout=60).read().decode("utf-8", "ignore")
    chunks = page.split('class="bikit-audio"')
    flat = []  # (title_or_empty, url) 按页面顺序
    for i, chunk in enumerate(chunks[1:], 1):
        m = re.search(r'data-src="([^"]+\.mp3)"', chunk)
        if not m:
            continue
        t = re.findall(r'font-weight:bold">([^<]+)</div>', chunks[i - 1])
        flat.append((t[-1].strip() if t else "", htmllib.unescape(m.group(1))))
    lines, cur = [], None
    for title, url in flat:
        if title:
            if cur and cur["title"] == title:
                cur = None  # 第二份表格的重复条目, 跳过整组
            else:
                cur = {"title": title, "audios": []}
                lines.append(cur)
        if cur is not None and url not in cur["audios"]:
            cur["audios"].append(url)
    for ln in lines:
        ln["cn"] = ln["audios"][0] if ln["audios"] else ""
    json.dump(lines, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{len(lines)} 条台词 -> {out}")
    for i, ln in enumerate(lines):
        print(i, ln["title"], f"({len(ln['audios'])} 个语种)")

if __name__ == "__main__":
    main()
