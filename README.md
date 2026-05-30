# PaperFormat

AI 驱动的 Word 论文格式化智能体。上传模板或选择内置标准，一键统一格式。

## 安装

```bash
pip install -e ".[dev]"
```

## 快速开始

### CLI 命令行

```bash
# 用模板格式化
paperfmt 论文.docx --template 模板.docx -o 输出.docx

# 用内置标准（国内毕业论文格式）
paperfmt 论文.docx --standard cn-thesis --json

# 仅预览差异（不改文件）
paperfmt 论文.docx --template 模板.docx --dry-run --json

# LLM 识别标题结构（需 DeepSeek API Key）
paperfmt 论文.docx --standard cn-thesis --api-key sk-xxx
```

### Web 可视化界面

```bash
paperfmt-web
# 浏览器打开 http://127.0.0.1:7860
```

### Python API

```python
from paperfmt import format_document

result = format_document(
    target="paper.docx",
    template="template.docx",
    output="formatted.docx",
)
print(result.to_json())
```

## 功能

- **模板对照**：上传格式模板 .docx，自动提取样式并应用到目标文档
- **内置标准**：APA7、MLA9、Chicago、国内毕业论文格式
- **LLM 结构识别**：接入 DeepSeek，自动识别正文中未用 Word 样式的标题
- **智能 Agent 设计**：确定性的输入输出，支持其他 Agent 通过子进程调用

## 技术栈

Python 3.10+ | python-docx | Click | Flask | OpenAI SDK | pytest

## License

MIT
