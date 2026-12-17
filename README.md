# 本地文档智能审查与摘要 Agent

基于 Python 的本地文档批量分析工具，结合 `jieba` 分词、停用词过滤、自定义词典与 `wordcloud` 词云可视化，自动提取 `.txt` / `.md` 文档的核心关键词并生成汇总报告。

## 功能特性

- 批量读取指定文件夹下的 `.txt` 和 `.md` 文档
- 支持加载自定义停用词表与专业词典
- 使用 jieba 精确模式分词，过滤停用词、单字符和纯数字
- 统计全局 Top 50 高频词及各文件 Top 10 关键词
- 自动生成中文词云 PNG、Top50 CSV 和 TXT 汇总报告
- 具备文件不存在、编码错误、无有效词汇等异常处理
- 自动查找 Windows / macOS / Linux 常见中文字体

## 项目结构

```text
document_agent/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── docs/
│   ├── doc1.txt
│   └── doc2.md
├── resources/
│   ├── stopwords.txt
│   └── user_dict.txt
└── output/
    ├── document_wordcloud.png
    ├── global_top50.csv
    ├── summary_report.txt
    └── wordcloud_preview.png