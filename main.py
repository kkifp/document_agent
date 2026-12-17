import re
import csv
from pathlib import Path
from collections import Counter
from matplotlib.font_manager import FontProperties

import jieba
from wordcloud import WordCloud
import matplotlib.pyplot as plt


def load_stopwords(stopwords_file):
    """加载停用词；文件不存在时使用默认停用词。"""
    default_stopwords = {
        "的", "了", "和", "在", "是", "我", "你", "他", "我们", "他们",
        "为", "以", "等", "并", "对", "与", "这", "那", "一个", "进行",
        "可以", "以及", "通过", "使用", "其中", "如果", "因为", "所以"
    }

    if stopwords_file and Path(stopwords_file).exists():
        with open(stopwords_file, "r", encoding="utf-8") as f:
            stopwords = {line.strip().lower() for line in f if line.strip()}
        print(f"已加载停用词：{len(stopwords)} 个")
        return stopwords

    print("未找到停用词文件，使用默认停用词。")
    return default_stopwords


def load_user_dict(user_dict):
    """加载 jieba 自定义词典。"""
    if user_dict and Path(user_dict).exists():
        jieba.load_userdict(str(user_dict))
        print(f"已加载自定义词典：{user_dict}")
    else:
        print("未找到自定义词典，跳过加载。")


def read_text(file_path):
    """兼容 UTF-8 和 GBK 读取文本。"""
    for encoding in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return file_path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError(f"无法解码文件：{file_path}")


def clean_text(text):
    """简单清洗：只保留中文、英文、数字，其他替换为空格。"""
    return re.sub(r"[^\u4e00-\u9fa5a-zA-Z0-9]+", " ", text)


def tokenize_text(text, stopwords):
    """jieba 精确模式分词，过滤停用词、单字符和纯数字。"""
    words = jieba.lcut(text)
    result = []
    for word in words:
        word = word.strip().lower()
        if len(word) > 1 and not word.isdigit() and word not in stopwords:
            result.append(word)
    return result


def find_chinese_font():
    """自动查找常见中文字体。"""
    candidates = [
        Path("C:/Windows/Fonts/msyh.ttc"),
        Path("C:/Windows/Fonts/simhei.ttf"),
        Path("/System/Library/Fonts/Supplemental/Arial Unicode.ttf"),
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc"),
    ]
    for font in candidates:
        if font.exists():
            return str(font)
    raise FileNotFoundError(
        "未找到中文字体。请把 msyh.ttc 放到 resources/fonts/ 下，"
        "或修改 main 中的 font_path。"
    )


def analyze_documents(folder_path, font_path, stopwords_file=None,
                      user_dict=None, output_dir="output"):
    folder = Path(folder_path)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)

    if not folder.exists():
        raise FileNotFoundError(f"文档目录不存在：{folder}")

    load_user_dict(user_dict)
    stopwords = load_stopwords(stopwords_file)

    files = sorted([
        p for p in folder.iterdir()
        if p.is_file() and p.suffix.lower() in {".txt", ".md"}
    ])

    if not files:
        print("目录中没有 .txt 或 .md 文件。")
        return

    all_words = []
    per_file_top = {}

    for file_path in files:
        try:
            text = read_text(file_path)
            text = clean_text(text)
            words = tokenize_text(text, stopwords)

            if not words:
                print(f"文件 {file_path.name} 未提取到有效词汇，已跳过。")
                continue

            all_words.extend(words)
            file_counter = Counter(words)
            per_file_top[file_path.name] = file_counter.most_common(10)

            print(f"成功处理文件：{file_path.name}，有效词数：{len(words)}")

        except Exception as e:
            print(f"处理文件 {file_path.name} 时发生错误：{e}")

    if not all_words:
        print("未提取到任何有效词汇，请检查文档内容和停用词表。")
        return

    word_counts = Counter(all_words)
    top_50_words = word_counts.most_common(50)
    print("\nTop 50 高频词：")
    for i, (word, count) in enumerate(top_50_words, 1):
        print(f"{i:02d}. {word}\t{count}")

    # 生成词云
    wordcloud = WordCloud(
        font_path=font_path,
        width=1000,
        height=800,
        background_color="white",
        max_words=50,
        collocations=False
    )
    wordcloud.generate_from_frequencies(dict(top_50_words))

    image_path = output / "document_wordcloud.png"
    wordcloud.to_file(str(image_path))
    print(f"\n词云已保存至：{image_path}")

    # 保存全局 Top50 CSV
    csv_path = output / "global_top50.csv"
    with open(csv_path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["排名", "关键词", "词频"])
        for i, (word, count) in enumerate(top_50_words, 1):
            writer.writerow([i, word, count])
    print(f"全局 Top50 CSV 已保存至：{csv_path}")

    # 保存汇总报告
    report_lines = [
        "本地文档智能审查与摘要 - 汇总报告",
        f"文档目录：{folder}",
        "",
        "一、全局 Top50 高频词",
    ]
    for i, (word, count) in enumerate(top_50_words, 1):
        report_lines.append(f"{i:02d}. {word}\t{count}")

    report_lines.append("")
    report_lines.append("二、各文件核心关键词 Top10")
    for filename, items in per_file_top.items():
        report_lines.append(f"\n[{filename}]")
        for i, (word, count) in enumerate(items, 1):
            report_lines.append(f"{i:02d}. {word}\t{count}")

    report_path = output / "summary_report.txt"
    report_path.write_text("\n".join(report_lines), encoding="utf-8")
    print(f"汇总报告已保存至：{report_path}")

    # 展示词云：如不想弹窗，可注释掉 plt.show()
    font_prop = FontProperties(fname=font_path)
    plt.figure(figsize=(10, 8))
    plt.imshow(wordcloud, interpolation="bilinear")
    plt.axis("off")
    plt.title("本地文档高频词云分析", fontproperties=font_prop)
    plt.tight_layout()
    plt.savefig(output / "wordcloud_preview.png", dpi=150)
    plt.show()
    plt.close()


if __name__ == "__main__":
    BASE_DIR = Path(__file__).resolve().parent

    # 优先使用项目内字体；没有则自动查找系统字体
    local_font = BASE_DIR / "resources" / "fonts" / "msyh.ttc"
    font_path = str(local_font) if local_font.exists() else find_chinese_font()

    analyze_documents(
        folder_path=BASE_DIR / "docs",
        font_path=font_path,
        stopwords_file=BASE_DIR / "resources" / "stopwords.txt",
        user_dict=BASE_DIR / "resources" / "user_dict.txt",
        output_dir=BASE_DIR / "output"
    )