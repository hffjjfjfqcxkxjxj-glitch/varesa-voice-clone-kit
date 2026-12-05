#!/usr/bin/env python3
"""按选材原则下载瓦雷莎台词并拼成 MiniMax 克隆样本 (varesa-sample.mp3)。

选材原则（实测三版迭代得出的结论）:
  1. 只用自然说话的剧情/日常台词 —— 战斗喊招、受击、倒下等极端情绪会把音色带偏；
  2. 不做响度归一化 (loudnorm) —— 保留原声动态与气息，处理过反而失真；
  3. 段与段之间留 0.5 秒静音，干净拼接，不做淡入淡出混叠；
  4. 总时长控制在 5 分钟内 (MiniMax 样本上限)，3~4.5 分钟最佳。

依赖: ffmpeg / ffprobe。先运行 fetch_varesa_lines.py 生成 lines.json。
用法: python3 build_sample.py [lines.json] [输出 mp3]
"""
import json, subprocess, sys, urllib.request, os

# 定版样本所用的 9 段台词标题（自然对话类）
PICKS = ["初次见面…", "关于瓦雷莎自己·吃饱和力气", "关于瓦雷莎自己·英雄故事",
         "有什么想要分享…", "感兴趣的见闻…", "想要了解瓦雷莎·其一",
         "想要了解瓦雷莎·其三", "瓦雷莎的爱好…", "瓦雷莎的烦恼…"]
MAX_SECONDS = 290

def dur(path):
    return float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", path]).decode().strip())

def main():
    lines_file = sys.argv[1] if len(sys.argv) > 1 else "lines.json"
    out = sys.argv[2] if len(sys.argv) > 2 else "varesa-sample.mp3"
    lines = json.load(open(lines_file, encoding="utf-8"))
    by_title = {ln["title"]: ln["cn"] for ln in lines}
    os.makedirs("samples", exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi",
                    "-i", "anullsrc=r=44100:cl=stereo", "-t", "0.5",
                    "samples/silence.wav"], check=True)
    files, total = [], 0.0
    for t in PICKS:
        if t not in by_title:
            print(f"跳过(未找到): {t}"); continue
        fn = f"samples/{len(files):02d}.mp3"
        urllib.request.urlretrieve(by_title[t], fn)
        d = dur(fn); total += d
        files.append(fn); print(f"{fn} {t} {d:.1f}s")
        if total > MAX_SECONDS:
            break
    inputs = []
    for f in files:
        inputs += ["-i", f, "-i", "samples/silence.wav"]
    cnt = len(files) * 2 - 1
    fc = "".join(f"[{i}:a]" for i in range(cnt)) + f"concat=n={cnt}:v=0:a=1[a]"
    subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs +
                   ["-filter_complex", fc, "-map", "[a]", out], check=True)
    print(f"完成: {out} 总时长 {dur(out):.1f}s")

if __name__ == "__main__":
    main()
