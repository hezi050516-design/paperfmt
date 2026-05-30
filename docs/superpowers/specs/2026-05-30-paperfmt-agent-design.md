# PaperFormat Agent 设计规格书

## 概述

**PaperFormat**（CLI 命令：`paperfmt`）是一个 AI 驱动的 Word (.docx) 论文格式
化智能体。它接收目标文档和可选的模板 .docx 文件，从模板（或内置标准）中提取格
式规则，应用到目标文档上，输出格式化后的文档。设计为供其他智能体通过 CLI 调用，
具有确定性的输入输出，无交互式提示。

## 需求总览

| 维度 | 选择 |
|------|------|
| 核心功能 | 自动格式化 Word (.docx) 论文 |
| 格式标准 | APA、MLA、Chicago、国内学术标准、自定义规则 |
| 交互方式 | CLI（供其他智能体通过子进程调用） |
| LLM 后端 | DeepSeek API |
| 开发语言 | Python 3.11+ |

## 架构

```
                          CLI 入口 (click)
                     paperfmt <target> [options]
                              |
          ┌───────────────────┼───────────────────┐
          v                   v                   v
     模板分析器             内置标准              LLM 模块
   (python-docx)         (预置规则)          (DeepSeek API)
          │                   │                   │
          └───────────────────┼───────────────────┘
                              v
                         规则引擎
                     (合并 + 优先级)
                              │
                              v
                        格式执行器
                       (python-docx)
                              │
                              v
                        输出 .docx
```

### 模块说明

1. **CLI 入口** (`click`)：解析命令行参数、调度子模块、处理退出码
2. **模板分析器**：读取模板 .docx，提取所有样式（字体、段落、页面布局）生成规则集
3. **内置标准**：预置的格式规则文件，支持 APA7、MLA9、Chicago、国内毕业论文格式；
   以 .docx 参考模板或 JSON 规则文件形式存储
4. **LLM 模块** (DeepSeek)：仅在需要语义理解时调用——标题层级识别、图表标注定位、
   引用段落检测、以及解析用户用自然语言描述的格式要求
5. **规则引擎**：合并多来源规则，优先级为：
   用户显式指定 > 模板 > 内置标准 > LLM 建议
6. **格式执行器** (python-docx)：将合并后的规则逐项应用到目标文档，生成输出文件

## CLI 接口设计

面向智能体间调用设计——无交互式提示、结构化退出码、可选的 JSON 输出。

```
paperfmt [OPTIONS] TARGET.docx

选项：
  --template FILE.docx    参考模板文件，从中提取格式规则
  --standard NAME         内置标准：apa7, mla9, chicago, cn-thesis
  -o, --output FILE.docx  输出路径（默认：TARGET_formatted.docx）
  --json                  以结构化 JSON 输出到 stdout
  --dry-run               仅分析并报告差异，不修改文档
  --accept-all            格式化前先接受所有修订
  --clean                 清理多余空段落和空白
  --help                  显示帮助
```

### 退出码

| 码 | 含义 |
|----|------|
| 0 | 成功 |
| 1 | 格式规则部分应用（存在未匹配项） |
| 2 | 文件错误（无法打开、已损坏、格式不支持） |
| 3 | LLM 不可用（已降级为纯规则模式） |

### JSON 输出格式

```json
{
  "success": true,
  "exit_code": 0,
  "output_path": "formatted.docx",
  "applied_rules": 47,
  "unmatched_items": [],
  "warnings": [
    "第 12 段的标题层级无法确定"
  ],
  "differences": {
    "页面": ["页边距：2.54cm -> 3.17cm"],
    "字体": 12,
    "段落": 23
  }
}
```

### Python API（供直接导入使用）

```python
from paperfmt import format_document, analyze_document

# 格式化
result = format_document(
    target="paper.docx",
    template="template.docx",
    output="formatted.docx",
)

# 仅分析
diff = analyze_document(target="paper.docx", template="template.docx")
```

## 格式化能力

| 类别 | 具体项 | 提取方式 |
|------|--------|----------|
| 页面 | 页边距、纸张大小、分栏、页眉页脚 | python-docx 读模板 |
| 字体与段落 | 字体/字号/颜色、行距、段前段后、首行缩进、对齐 | python-docx 样式提取 |
| 标题层级 | 标题 1~9 的编号、字体、间距 | 样式提取 + LLM 识别未标记的标题 |
| 列表 | 有序/无序列表缩进、符号样式 | 样式提取 |
| 图表标注 | 表/图 caption 位置与格式 | LLM 识别 + 样式应用 |
| 目录 | 根据标题层级自动生成/更新 | python-docx 原生支持 |

### 使用 LLM 的场景

- 识别正文中未用 Word 标题样式标记的标题
- 识别正文中的图表标注
- 定位引用/参考文献段落
- 解析用户用自然语言描述的自定义格式要求

### 不使用 LLM 的场景

所有确定性操作：页面设置、字体应用、段落间距、基于样式的格式化、目录生成。

## 错误处理

| 场景 | 行为 |
|------|------|
| .docx 损坏或无法打开 | 退出码 2，stderr 输出错误信息 |
| 模板与目标文档格式不兼容 | 尽最大努力匹配，JSON 报告中列出未匹配项 |
| 文档包含修订/批注 | `--accept-all` 先接受所有修订 |
| 表格、图片、公式 | 内容保持不变，仅调整位置和标注 |
| 空段落/多余空白 | `--clean` 自动清理 |
| 样式冲突 | 优先级：显式指定 > 模板 > 内置标准 > LLM |
| DeepSeek API 不可用 | 降级为纯规则模式，退出码 3 并附警告 |

## 技术选型

| 组件 | 选型 |
|------|------|
| 文档处理 | `python-docx` |
| CLI 框架 | `click` |
| LLM 调用 | `openai` SDK（兼容 DeepSeek 端点） |
| 测试 | `pytest` |
| 打包 | `pyproject.toml` (PEP 621)，`pip install paperfmt` |

## 测试策略

### 测试固件

- 预置的已知格式测试 .docx 文件
- 带有明确样式的参考模板 .docx
- 预期输出 .docx 用于黄金文件对比

### 测试类别

1. **模板提取测试**：验证从模板中正确读取样式
2. **格式应用测试**：应用规则到源文件，逐段比对预期输出
3. **LLM 集成测试**：Mock DeepSeek 响应，验证结构识别正确性
4. **CLI 集成测试**：用各种参数组合调用 `paperfmt`
5. **错误处理测试**：损坏文件、缺失模板、API 错误

### 运行测试

```bash
pytest tests/
```

## 范围边界

### 本期在范围

- 仅 .docx 格式
- 结构性格式化（不涉及内容改写或语法检查）
- 基于模板和内置标准的格式化
- 适合其他智能体通过子进程调用的 CLI 接口

### 本期不在范围

- .pdf、.odt、LaTeX 格式
- 内容改写或语法检查
- 协同编辑 / 生成修订记录
- GUI 或 Web 界面
