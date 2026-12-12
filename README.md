# Paper Daily - AI Research Paper Tracker 🔬📚

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Code Style: Black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

An intelligent, open-source Python tool that automates the tracking and recommendation of the latest AI research papers. Paper Daily fetches new papers daily from arXiv and OpenReview, processes them using advanced semantic analysis, and delivers personalized Top 10 recommendations to keep researchers up-to-date with cutting-edge developments.

## 论文日报

| 研究领域 | 每日推荐 | 年度榜 | 经典论文 |
| --- | --- | --- | --- |
| GPU 数据库 | [日报](https://liuweibupt.github.io/DBonGPU-paper-daily/index.html) | [Top 100](https://liuweibupt.github.io/DBonGPU-paper-daily/top100.html) | [经典论文](https://liuweibupt.github.io/DBonGPU-paper-daily/classics.html) |
| 计算机体系结构 | [日报](https://liuweibupt.github.io/DBonGPU-paper-daily/architecture/index.html) | [Top 100](https://liuweibupt.github.io/DBonGPU-paper-daily/architecture/top100.html) | [经典论文](https://liuweibupt.github.io/DBonGPU-paper-daily/architecture/classics.html) |

- GPU 数据库日报按主题相关度排列数据库主分类论文，以及其他分类中与数据库或硬件加速相关的数据系统论文。体系结构日报收录最近七天提交到 arXiv 的 cs.AR 论文，含交叉分类，按首次提交时间倒序。两栏先各自排除以往日报已收录的论文，再从符合条件的候选中选出最多 10 篇。arXiv 修订版视为同一篇。
- 体系结构年度榜覆盖最近 365 天的 cs.AR 投稿。根据主分类以及题名和摘要的体系结构主题匹配评分，同分时优先近期提交。经典论文按研究主题编选，附中文摘要、核心结论、创新点和原文入口。
- 两份日报和年度榜均保留可展开的英文原摘要。程序优先用 Codex 翻译摘要、提炼结论和贡献，其次尝试已配置的 OpenAI 兼容 API。体系结构页的本地英汉模型会保留摘要中的术语和数值，并标注机器翻译。模型源自 [OPUS-MT](https://aclanthology.org/2020.eamt-1.15/)，由 [Argos Translate](https://www.argosopentech.com/argospm/index/) 打包分发。

GitHub Actions 在北京时间 09:07 和 09:37 检查日报，实际启动时间可能因平台负载延后。定时任务以北京时间 09:00 为界，凌晨到达的任务只补前一天的缺报。两栏的 HTML 和 JSON 归档齐全时跳过抓取，零篇论文也算已生成。手动运行 Daily Paper Update 可重新生成当期日报并选择是否更新年度榜。日报提交到 main 后，GitHub Pages 自动发布。

```bash
python main.py --html --feed all             # 生成两份日报
python main.py --html --feed architecture    # 只生成体系结构日报
python main.py --top100 --feed architecture  # 更新体系结构年度榜
python main.py --classics --feed all          # 渲染两份经典论文选集
```

### 可选的服务器定时触发

需要准点发起抓取时，可在有 Git SSH 推送权限的 Linux 服务器上启用用户级 systemd 定时器。它在北京时间 09:00 检查远端 `main`，09:30 再查一次。缺报时只向专用分支 `codex/daily-trigger` 推送带时间戳的触发标记。GitHub Actions 从 `main` 检出代码并复查归档，沿用相同的抓取、翻译与发布流程。GitHub 自带的定时检查继续作为备用。

确认服务文件中的仓库地址和专用分支用途后，安装并启用定时器。首次缺报时脚本会创建远端触发分支。定时器启用了关机补跑，账户需启用 linger 才能在退出登录后继续运行。

```bash
install -D -m 755 scripts/trigger_daily_update.sh ~/.local/libexec/paper-daily-trigger
install -D -m 644 ops/systemd/paper-daily-trigger.service ~/.config/systemd/user/paper-daily-trigger.service
install -D -m 644 ops/systemd/paper-daily-trigger.timer ~/.config/systemd/user/paper-daily-trigger.timer
systemctl --user daemon-reload
systemctl --user enable --now paper-daily-trigger.timer
systemctl --user list-timers paper-daily-trigger.timer
```

### Codex 翻译

- 本机安装 Codex CLI 后，运行 `codex login` 或设置官方 OpenAI API 密钥 `CODEX_API_KEY`。生成日报和年度榜时会自动检测 Codex。需要指定 Codex 模型时设置 `PAPER_DAILY_CODEX_MODEL`，设置 `PAPER_DAILY_CODEX=0` 可停用 Codex。
- GitHub Actions 优先用仓库 secret `CODEX_API_KEY`。如果已有官方 `OPENAI_API_KEY`，且 `OPENAI_API_BASE` 为空或指向 `https://api.openai.com`，工作流会复用该密钥。已有密钥或接口来自第三方代理时，可单独设置官方 `CODEX_API_KEY`。在仓库的 Actions variables 中也可设置 `PAPER_DAILY_CODEX_MODEL` 和 `PAPER_DAILY_CODEX`。
- Codex 安装或调用失败时，日报生成会尝试已配置的 OpenAI 兼容 API，然后使用现有的本地回退方式。运行 `codex login status` 可检查本机登录。 [Codex 非交互模式](https://learn.chatgpt.com/docs/non-interactive-mode)

#### 在已登录 Codex 的服务器上定时补译

GitHub Actions 继续抓取论文。用户级 systemd 定时器于北京时间每小时的 15 分和 45 分检查远程 `main` 上两份最新日报，用服务器上已登录的 Codex 补译，再提交更新以触发 Pages 发布。论文与译文按 arXiv ID 和英文摘要精确匹配。定时器使用独立 Git 检出，遇到推送竞争时会从最新 `main` 重新应用仍匹配的译文。

在具有仓库 Git SSH 推送权限、且已通过 `codex login` 登录的账户中安装并启动：

```bash
install -D -m 755 scripts/run_scheduled_translation.sh ~/.local/libexec/paper-daily-codex
install -D -m 644 ops/systemd/paper-daily-codex.service ~/.config/systemd/user/paper-daily-codex.service
install -D -m 644 ops/systemd/paper-daily-codex.timer ~/.config/systemd/user/paper-daily-codex.timer
systemctl --user daemon-reload
systemctl --user enable --now paper-daily-codex.timer
systemctl --user start paper-daily-codex.service
```

可在 `~/.config/paper-daily/codex.env` 设置所需网络代理或 `PAPER_DAILY_CODEX_MODEL`。服务器账户启用 linger 后，定时器可在用户退出登录后运行。运行情况可通过 `systemctl --user list-timers paper-daily-codex.timer` 和 `journalctl --user -u paper-daily-codex.service` 查看。

## ✨ Features

- 🔍 **Automated Paper Fetching**: Daily collection from arXiv and OpenReview
- 🧠 **Semantic Analysis**: AI-powered paper evaluation using sentence transformers
- 📊 **Smart Recommendations**: Curated Top 10 list based on novelty, impact, and relevance
- 🖥️ **Multiple Interfaces**: Both command-line and web-based access
- 🔧 **Modular Architecture**: Easy to extend and customize for specific research domains
- 📈 **Configurable Scoring**: Customizable recommendation algorithms
- 📝 **Comprehensive Logging**: Full audit trail of all operations
- 🎯 **Category Filtering**: Focus on specific AI/ML research areas

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- pip package manager

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/nysa-liu/paper-daily.git
   cd paper-daily
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run basic functionality test**
   ```bash
   python test_basic.py
   ```

### Basic Usage

```bash
# Get today's paper recommendations
python main.py

# View help and all options
python main.py --help

# Get papers for a specific date
python main.py --date 2025-05-28

# Launch interactive CLI mode
python main.py --cli

# Start web interface (requires streamlit)
python main.py --web
```

## 📋 Advanced Usage

### Command Line Options

```bash
python main.py [OPTIONS]

Options:
  --web          Launch web interface using Streamlit
  --cli          Use interactive command line interface
  --config TEXT  Specify custom config file path (default: config.json)
  --date TEXT    Fetch papers for specific date (YYYY-MM-DD format)
  --help         Show help message and exit
```

### Configuration

Edit `config.json` to customize:

```json
{
    "arxiv": {
        "categories": ["cs.AI", "cs.LG", "cs.CL", "cs.CV"],
        "max_results": 100
    },
    "analysis": {
        "top_k": 10,
        "similarity_threshold": 0.7
    },
    "embedding": {
        "model_name": "all-MiniLM-L6-v2"
    }
}
```

## 🏗️ Project Architecture

```
paper-daily/
├── src/                         # Source code directory
│   ├── data_acquisition/        # Data fetching modules
│   │   ├── arxiv_fetcher.py     # arXiv API integration
│   │   └── openreview_fetcher.py # OpenReview API integration
│   ├── parsing/                 # Paper processing modules
│   │   ├── pdf_parser.py        # PDF text extraction
│   │   └── text_cleaner.py      # Text preprocessing
│   ├── embedding/               # Semantic analysis modules
│   │   ├── embedder.py          # Sentence transformer embeddings
│   │   └── vector_index.py      # Vector similarity search
│   ├── analysis/                # Recommendation engine
│   │   ├── rule_filter.py       # Rule-based filtering
│   │   ├── llm_evaluator.py     # LLM-based evaluation
│   │   └── recommender.py       # Recommendation algorithms
│   ├── display/                 # User interfaces
│   │   ├── cli_display.py       # Command line interface
│   │   └── web_display.py       # Web interface (Streamlit)
│   └── utils/                   # Utility modules
│       ├── config_manager.py    # Configuration management
│       ├── logger.py            # Logging system
│       └── db_manager.py        # Database operations
├── tests/                       # Unit tests
├── data/                        # Data storage (gitignored)
├── docs/                        # Documentation
├── config.json                  # Configuration file
├── requirements.txt             # Python dependencies
└── main.py                      # Main application entry point
```

## 🔧 Core Components

### Data Acquisition
- **ArxivFetcher**: Fetches latest papers from arXiv API with category filtering
- **OpenReviewFetcher**: Integrates with OpenReview for conference submissions
- **Scheduler**: Manages daily automated fetching tasks

### Semantic Analysis
- **Embedder**: Generates semantic embeddings using sentence transformers
- **VectorIndex**: Manages similarity search with FAISS indexing
- **TextCleaner**: Preprocesses and cleans paper content

### Recommendation Engine
- **RuleFilter**: Applies configurable filtering rules
- **LLMEvaluator**: Uses large language models for paper scoring
- **Recommender**: Combines multiple signals for final ranking

### User Interfaces
- **CLI Display**: Rich command-line interface with interactive mode
- **Web Display**: Modern web interface using Streamlit

## 🧪 Testing

Run the comprehensive test suite:

```bash
# Basic functionality test
python test_basic.py

# Unit tests (when implemented)
python -m pytest tests/

# Test specific components
python -c "from src.data_acquisition.arxiv_fetcher import ArxivFetcher; print('✓ ArxivFetcher working')"
```

## 📊 Sample Output

```
📚 TOP 10 AI PAPER RECOMMENDATIONS
Generated on: 2025-05-29 21:00:00
================================================================================

1. A Novel Approach to Deep Learning
   Score: 0.892 | Source: ARXIV | ID: 2405.12345
   Authors: John Doe, Jane Smith
   Abstract: This paper presents a novel approach to deep learning that achieves...
   Why recommended: Novel approach, Performance improvements, Core AI research
   Links: arXiv: https://arxiv.org/abs/2405.12345 | PDF: https://arxiv.org/pdf/2405.12345

2. Efficient Transformer Architecture
   Score: 0.847 | Source: ARXIV | ID: 2405.12346
   ...
```

## 🛠️ Development

### Setting up Development Environment

```bash
# Clone and setup
git clone https://github.com/nysa-liu/paper-daily.git
cd paper-daily

# Install development dependencies
pip install -r requirements.txt
pip install black flake8 pytest

# Run code formatting
black src/ tests/

# Run linting
flake8 src/ tests/
```

### Adding New Features

1. **New Data Sources**: Extend `data_acquisition/` with new fetcher classes
2. **Custom Embeddings**: Modify `embedding/embedder.py` for new models
3. **Recommendation Algorithms**: Add new strategies in `analysis/`
4. **UI Components**: Extend `display/` modules for new interfaces

## 🤝 Contributing

We welcome contributions! Please see our contributing guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Guidelines

- Follow PEP 8 code style
- Add type hints to all functions
- Write comprehensive docstrings
- Include unit tests for new features
- Update documentation as needed

## 📚 Documentation

- [Development Guide](dev_guide.md) - Detailed architecture and development instructions
- [Setup Complete Guide](SETUP_COMPLETE.md) - Project setup summary
- [API Reference](docs/api_reference.md) - Detailed API documentation (coming soon)

## 🔮 Roadmap

### Version 1.0 (Current)
- ✅ Core paper fetching from arXiv
- ✅ Basic semantic analysis
- ✅ CLI interface
- ✅ Configuration management

### Version 1.1 (Next)
- [ ] OpenReview integration
- [ ] PDF parsing functionality
- [ ] Streamlit web interface
- [ ] Database persistence

### Version 2.0 (Future)
- [ ] User personalization
- [ ] Multi-language support
- [ ] Advanced LLM evaluation
- [ ] Real-time notifications

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [arXiv](https://arxiv.org/) for providing open access to research papers
- [OpenReview](https://openreview.net/) for conference paper access
- [Sentence Transformers](https://www.sbert.net/) for semantic embeddings
- [Streamlit](https://streamlit.io/) for rapid web app development

## 📞 Support

- 📧 Email: [nysa_liu@163.com](nysa_liu@163.com)
- 🐛 Issues: [GitHub Issues](https://github.com/nysa-liu/paper-daily/issues)

---

**Made with ❤️ for the AI research community** 