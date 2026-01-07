# IntrinsicPy

一个基于 Python 的价值投资分析工具库，集成 AKShare 获取金融数据，提供财务指标计算、估值模型和策略筛选功能。

## 功能特性

- **数据驱动层**: 封装 AKShare API，支持本地 SQLite 缓存
- **核心分析层**: 财务指标计算、PE/PB Band、DCF 估值模型
- **策略筛选层**: 可扩展的策略框架，内置高质量增长策略

## 安装

```bash
pip install -e .
```

## 快速开始

```python
from intrinsic_py.data import StockDataFetcher
from intrinsic_py.core.indicators import calculate_average_roe, calculate_cagr
from intrinsic_py.strategies import HighQualityGrowthStrategy

# 获取数据
fetcher = StockDataFetcher()
stocks = fetcher.get_stock_list()

# 使用策略筛选
strategy = HighQualityGrowthStrategy()
selected = strategy.screen(stocks)
```

## 项目结构

```
intrinsic_py/
├── data/           # 数据驱动层 (AKShare 封装 + 缓存)
├── core/           # 核心分析层 (指标计算 + 估值模型)
├── strategies/     # 策略筛选层
└── utils/          # 工具函数
```

## License

MIT
