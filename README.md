<p align="center">
  <img src="https://img.shields.io/badge/PaperLens-v1.0.0-blue.svg" alt="Version">
  <img src="https://img.shields.io/badge/Python-3.8+-green.svg" alt="Python">
  <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License">
  <img src="https://img.shields.io/badge/Dependencies-0-red.svg" alt="Zero Dependencies">
</p>

<p align="center">
  <a href="#-简体中文">简体中文</a> | 
  <a href="#-繁體中文">繁體中文</a> | 
  <a href="#-english">English</a>
</p>

---

# 📄 简体中文

## 🎉 项目介绍

**PaperLens** 是一款**零依赖**的轻量级科研文献智能分析引擎，专为研究人员、学者和学生设计。它能够自动解析、分析和总结学术论文，帮助您快速理解文献内容、提取关键信息。

### 💡 核心价值

- ⚡ **零依赖**：纯Python实现，无需安装任何外部库
- 🚀 **开箱即用**：安装后即可使用，无需复杂配置
- 🌐 **多格式支持**：支持PDF、TXT、Markdown、BibTeX格式
- 📊 **智能分析**：自动提取关键词、生成摘要、评估论文质量
- 📝 **多格式报告**：支持Markdown、JSON、HTML、纯文本输出

### 🎯 解决的痛点

- 🔍 **文献阅读效率低**：快速获取论文核心内容，节省阅读时间
- 📋 **信息提取繁琐**：自动提取关键词、引用、图表信息
- 📊 **论文质量评估难**：提供多维度质量评分和改进建议
- 🔄 **批量处理困难**：支持批量分析多篇论文

### ✨ 自研差异化亮点

| 特性 | PaperLens | 其他工具 |
|------|-----------|----------|
| 依赖数量 | 0 | 5-20+ |
| 安装复杂度 | pip install | 需配置环境 |
| PDF解析 | 内置轻量解析 | 需外部库 |
| 质量评估 | ✅ 多维度评分 | ❌ 无 |
| 批量处理 | ✅ 原生支持 | ⚠️ 需脚本 |
| 离线使用 | ✅ 完全支持 | ❌ 需联网 |

---

## ✨ 核心特性

### 📄 文献解析
- **PDF解析**：内置轻量级PDF解析器，无需外部依赖
- **文本解析**：支持TXT、Markdown格式
- **BibTeX解析**：解析参考文献数据库
- **元数据提取**：自动提取标题、作者、DOI、arXiv ID等

### 🔍 智能提取
- **关键词提取**：基于TF-IDF算法，自动识别核心关键词
- **引用提取**：支持APA、IEEE、中国标准等多种引用格式
- **图表提取**：自动识别论文中的图表及其标题
- **实体提取**：提取邮箱、URL、DOI等命名实体

### 📝 摘要生成
- **抽取式摘要**：基于TextRank算法生成摘要
- **关键点提取**：自动识别论文核心观点
- **结构化输出**：按章节组织摘要内容

### 📊 质量评估
- **完整性评分**：评估元数据完整性
- **清晰度评分**：评估文本可读性
- **引用质量**：评估引用数量和规范性
- **结构评分**：评估论文结构完整性

### 📋 报告生成
- **Markdown报告**：适合文档和博客
- **JSON报告**：适合程序处理
- **HTML报告**：适合网页展示
- **纯文本报告**：适合快速查看

---

## 🚀 快速开始

### 环境要求
- Python 3.8 或更高版本
- 无需任何外部依赖

### 安装

```bash
pip install paperlens
```

### 基本使用

```bash
# 分析单篇论文
paperlens analyze paper.pdf

# 指定输出格式
paperlens analyze paper.pdf --format json --output report.json

# 快速分析
paperlens quick paper.pdf

# 批量分析
paperlens batch *.pdf --output-dir ./reports

# 比较多篇论文
paperlens compare paper1.pdf paper2.pdf paper3.pdf

# 查看支持的格式
paperlens formats
```

### Python API

```python
from paperlens import PaperAnalyzer

# 创建分析器
analyzer = PaperAnalyzer()

# 分析论文
result = analyzer.analyze("paper.pdf")

# 获取结果
print(f"标题: {result.paper.metadata.title}")
print(f"关键词: {result.keywords}")
print(f"摘要: {result.summary.summary}")
print(f"质量评分: {result.quality.overall_score}")
```

---

## 📖 详细使用指南

### 命令行参数

#### `analyze` 命令

```bash
paperlens analyze <file> [选项]

选项:
  -f, --format FORMAT      输出格式 (markdown/json/html/txt)
  -o, --output FILE        输出文件路径
  --max-keywords N         最大关键词数量 (默认: 15)
  --max-summary-sentences N 摘要最大句数 (默认: 10)
  --no-quality             跳过质量评估
  --no-toc                 跳过目录生成
```

#### `batch` 命令

```bash
paperlens batch <files...> [选项]

选项:
  -o, --output-dir DIR     输出目录 (默认: ./paperlens_output)
  -f, --format FORMAT      输出格式 (默认: markdown)
```

### 配置文件

创建 `paperlens.json` 配置文件：

```json
{
  "output_format": "markdown",
  "output_dir": "./paperlens_output",
  "max_keywords": 15,
  "max_summary_sentences": 10,
  "include_quality_score": true,
  "language": "auto"
}
```

### 高级用法

```python
from paperlens import PaperAnalyzer, PaperLensConfig
from paperlens.report import ReportGenerator, ReportConfig

# 自定义配置
config = PaperLensConfig(
    max_keywords=20,
    max_summary_sentences=15,
    include_quality_score=True,
)

# 创建分析器
analyzer = PaperAnalyzer(config)

# 分析论文
result = analyzer.analyze("paper.pdf")

# 生成HTML报告
report_config = ReportConfig(format="html")
generator = ReportGenerator(report_config)
report = generator.generate(result, "report.html")

# 比较多篇论文
comparison = analyzer.compare_papers(["paper1.pdf", "paper2.pdf"])
print(f"共同关键词: {comparison['common_keywords']}")
```

---

## 💡 设计思路与迭代规划

### 设计理念

1. **零依赖优先**：确保在任何Python环境中都能运行
2. **本地优先**：所有处理在本地完成，保护隐私
3. **简单易用**：CLI和API设计简洁直观
4. **可扩展**：模块化设计，易于添加新功能

### 技术选型

- **TF-IDF算法**：关键词提取，无需训练模型
- **TextRank算法**：摘要生成，基于图排序
- **正则表达式**：信息提取，轻量高效

### 后续迭代计划

- [ ] 支持更多文件格式（DOCX、LaTeX）
- [ ] 添加LLM集成支持（可选）
- [ ] 支持更多语言（日语、韩语等）
- [ ] 添加Web界面
- [ ] 支持数据库存储

---

## 📦 打包与部署指南

### 从源码安装

```bash
git clone https://github.com/gitstq/PaperLens.git
cd PaperLens
pip install -e .
```

### 构建发布包

```bash
pip install build
python -m build
```

### 运行测试

```bash
pip install pytest
pytest tests/
```

---

## 🤝 贡献指南

我们欢迎所有形式的贡献！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建 Pull Request

### 提交规范

- `feat`: 新功能
- `fix`: 修复问题
- `docs`: 文档更新
- `refactor`: 代码重构
- `test`: 测试相关

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

# 📄 繁體中文

## 🎉 專案介紹

**PaperLens** 是一款**零依賴**的輕量級科研文獻智慧分析引擎，專為研究人員、學者和學生設計。它能夠自動解析、分析和總結學術論文，幫助您快速理解文獻內容、提取關鍵資訊。

### 💡 核心價值

- ⚡ **零依賴**：純Python實現，無需安裝任何外部函式庫
- 🚀 **開箱即用**：安裝後即可使用，無需複雜配置
- 🌐 **多格式支援**：支援PDF、TXT、Markdown、BibTeX格式
- 📊 **智慧分析**：自動提取關鍵詞、生成摘要、評估論文品質
- 📝 **多格式報告**：支援Markdown、JSON、HTML、純文字輸出

### 🎯 解決的痛點

- 🔍 **文獻閱讀效率低**：快速獲取論文核心內容，節省閱讀時間
- 📋 **資訊提取繁瑣**：自動提取關鍵詞、引用、圖表資訊
- 📊 **論文品質評估難**：提供多維度品質評分和改進建議
- 🔄 **批次處理困難**：支援批次分析多篇論文

---

## ✨ 核心特性

### 📄 文獻解析
- **PDF解析**：內建輕量級PDF解析器，無需外部依賴
- **文字解析**：支援TXT、Markdown格式
- **BibTeX解析**：解析參考文獻資料庫
- **元資料提取**：自動提取標題、作者、DOI、arXiv ID等

### 🔍 智慧提取
- **關鍵詞提取**：基於TF-IDF演算法，自動識別核心關鍵詞
- **引用提取**：支援APA、IEEE、中國標準等多種引用格式
- **圖表提取**：自動識別論文中的圖表及其標題
- **實體提取**：提取郵箱、URL、DOI等命名實體

### 📝 摘要生成
- **抽取式摘要**：基於TextRank演算法生成摘要
- **關鍵點提取**：自動識別論文核心觀點
- **結構化輸出**：按章節組織摘要內容

### 📊 品質評估
- **完整性評分**：評估元資料完整性
- **清晰度評分**：評估文字可讀性
- **引用品質**：評估引用數量和規範性
- **結構評分**：評估論文結構完整性

---

## 🚀 快速開始

### 環境要求
- Python 3.8 或更高版本
- 無需任何外部依賴

### 安裝

```bash
pip install paperlens
```

### 基本使用

```bash
# 分析單篇論文
paperlens analyze paper.pdf

# 指定輸出格式
paperlens analyze paper.pdf --format json --output report.json

# 快速分析
paperlens quick paper.pdf

# 批次分析
paperlens batch *.pdf --output-dir ./reports
```

### Python API

```python
from paperlens import PaperAnalyzer

# 建立分析器
analyzer = PaperAnalyzer()

# 分析論文
result = analyzer.analyze("paper.pdf")

# 獲取結果
print(f"標題: {result.paper.metadata.title}")
print(f"關鍵詞: {result.keywords}")
print(f"摘要: {result.summary.summary}")
print(f"品質評分: {result.quality.overall_score}")
```

---

## 🤝 貢獻指南

我們歡迎所有形式的貢獻！

1. Fork 本倉庫
2. 建立特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交變更 (`git commit -m 'feat: Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 建立 Pull Request

---

## 📄 開源協議

本專案採用 [MIT License](LICENSE) 開源協議。

---

# 📄 English

## 🎉 Introduction

**PaperLens** is a **zero-dependency** lightweight scientific literature intelligent analysis engine, designed for researchers, scholars, and students. It can automatically parse, analyze, and summarize academic papers, helping you quickly understand literature content and extract key information.

### 💡 Core Value

- ⚡ **Zero Dependencies**: Pure Python implementation, no external libraries required
- 🚀 **Ready to Use**: Works out of the box, no complex configuration needed
- 🌐 **Multi-format Support**: Supports PDF, TXT, Markdown, BibTeX formats
- 📊 **Intelligent Analysis**: Automatic keyword extraction, summarization, quality assessment
- 📝 **Multi-format Reports**: Supports Markdown, JSON, HTML, plain text output

### 🎯 Problems Solved

- 🔍 **Low reading efficiency**: Quickly get core content, save reading time
- 📋 **Tedious information extraction**: Automatically extract keywords, citations, figures
- 📊 **Difficult quality assessment**: Multi-dimensional quality scoring and recommendations
- 🔄 **Difficult batch processing**: Native support for batch analysis

### ✨ Self-developed Highlights

| Feature | PaperLens | Other Tools |
|---------|-----------|-------------|
| Dependencies | 0 | 5-20+ |
| Installation | pip install | Environment setup |
| PDF Parsing | Built-in lightweight | External libs |
| Quality Assessment | ✅ Multi-dimensional | ❌ None |
| Batch Processing | ✅ Native support | ⚠️ Script needed |
| Offline Use | ✅ Fully supported | ❌ Network required |

---

## ✨ Core Features

### 📄 Literature Parsing
- **PDF Parsing**: Built-in lightweight PDF parser, no external dependencies
- **Text Parsing**: Supports TXT, Markdown formats
- **BibTeX Parsing**: Parse reference databases
- **Metadata Extraction**: Auto-extract title, authors, DOI, arXiv ID, etc.

### 🔍 Intelligent Extraction
- **Keyword Extraction**: TF-IDF based, automatically identify core keywords
- **Citation Extraction**: Support APA, IEEE, Chinese standards, and more
- **Figure Extraction**: Automatically identify figures and tables with captions
- **Entity Extraction**: Extract emails, URLs, DOIs, and other named entities

### 📝 Summarization
- **Extractive Summary**: TextRank algorithm-based summary generation
- **Key Points Extraction**: Automatically identify core arguments
- **Structured Output**: Organize summary by sections

### 📊 Quality Assessment
- **Completeness Score**: Evaluate metadata completeness
- **Clarity Score**: Evaluate text readability
- **Citation Quality**: Evaluate citation count and standards
- **Structure Score**: Evaluate paper structure completeness

### 📋 Report Generation
- **Markdown Report**: Suitable for documents and blogs
- **JSON Report**: Suitable for program processing
- **HTML Report**: Suitable for web display
- **Plain Text Report**: Suitable for quick viewing

---

## 🚀 Quick Start

### Requirements
- Python 3.8 or higher
- No external dependencies required

### Installation

```bash
pip install paperlens
```

### Basic Usage

```bash
# Analyze a single paper
paperlens analyze paper.pdf

# Specify output format
paperlens analyze paper.pdf --format json --output report.json

# Quick analysis
paperlens quick paper.pdf

# Batch analysis
paperlens batch *.pdf --output-dir ./reports

# Compare multiple papers
paperlens compare paper1.pdf paper2.pdf paper3.pdf

# Show supported formats
paperlens formats
```

### Python API

```python
from paperlens import PaperAnalyzer

# Create analyzer
analyzer = PaperAnalyzer()

# Analyze paper
result = analyzer.analyze("paper.pdf")

# Get results
print(f"Title: {result.paper.metadata.title}")
print(f"Keywords: {result.keywords}")
print(f"Summary: {result.summary.summary}")
print(f"Quality Score: {result.quality.overall_score}")
```

---

## 📖 Detailed Usage Guide

### Command Line Arguments

#### `analyze` Command

```bash
paperlens analyze <file> [options]

Options:
  -f, --format FORMAT      Output format (markdown/json/html/txt)
  -o, --output FILE        Output file path
  --max-keywords N         Maximum keywords (default: 15)
  --max-summary-sentences N Maximum summary sentences (default: 10)
  --no-quality             Skip quality assessment
  --no-toc                 Skip table of contents
```

#### `batch` Command

```bash
paperlens batch <files...> [options]

Options:
  -o, --output-dir DIR     Output directory (default: ./paperlens_output)
  -f, --format FORMAT      Output format (default: markdown)
```

### Configuration File

Create a `paperlens.json` configuration file:

```json
{
  "output_format": "markdown",
  "output_dir": "./paperlens_output",
  "max_keywords": 15,
  "max_summary_sentences": 10,
  "include_quality_score": true,
  "language": "auto"
}
```

### Advanced Usage

```python
from paperlens import PaperAnalyzer, PaperLensConfig
from paperlens.report import ReportGenerator, ReportConfig

# Custom configuration
config = PaperLensConfig(
    max_keywords=20,
    max_summary_sentences=15,
    include_quality_score=True,
)

# Create analyzer
analyzer = PaperAnalyzer(config)

# Analyze paper
result = analyzer.analyze("paper.pdf")

# Generate HTML report
report_config = ReportConfig(format="html")
generator = ReportGenerator(report_config)
report = generator.generate(result, "report.html")

# Compare multiple papers
comparison = analyzer.compare_papers(["paper1.pdf", "paper2.pdf"])
print(f"Common keywords: {comparison['common_keywords']}")
```

---

## 💡 Design Philosophy & Roadmap

### Design Philosophy

1. **Zero-dependency First**: Ensure it runs in any Python environment
2. **Local First**: All processing done locally, protecting privacy
3. **Simple & Intuitive**: Clean CLI and API design
4. **Extensible**: Modular design, easy to add new features

### Technology Choices

- **TF-IDF Algorithm**: Keyword extraction, no model training needed
- **TextRank Algorithm**: Summarization, graph-based ranking
- **Regular Expressions**: Information extraction, lightweight and efficient

### Roadmap

- [ ] Support more file formats (DOCX, LaTeX)
- [ ] Add LLM integration support (optional)
- [ ] Support more languages (Japanese, Korean, etc.)
- [ ] Add web interface
- [ ] Support database storage

---

## 📦 Packaging & Deployment

### Install from Source

```bash
git clone https://github.com/gitstq/PaperLens.git
cd PaperLens
pip install -e .
```

### Build Distribution

```bash
pip install build
python -m build
```

### Run Tests

```bash
pip install pytest
pytest tests/
```

---

## 🤝 Contributing

We welcome all forms of contributions!

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'feat: Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Create a Pull Request

### Commit Convention

- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation update
- `refactor`: Code refactoring
- `test`: Test related

---

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

<p align="center">
  Made with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>

<p align="center">
  <a href="https://github.com/gitstq/PaperLens">⭐ Star us on GitHub</a>
</p>
