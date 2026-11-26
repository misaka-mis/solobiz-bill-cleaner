# SoloBiz Bill Cleaner (开源 Lite 版)

> 创作者爱发电主页 / Afdian Creator Page：**https://afdian.com/a/dismuse**

零依赖、100% 本地离线运行的 **微信支付 / 支付宝 / 通用 CSV 账单清洗与去重工具**（提供 Python CLI + 免安装本地网页版 `web/index.html`）。

![Preview](docs/preview.png)

## 核心特性
- **零第三方依赖**：纯 Python 3.10+ 标准库实现，安全可控、不联网、不上传任何账单数据。
- **多格式自动识别**：自动跳过微信/支付宝账单头部说明行，兼容 `UTF-8-BOM` / `UTF-8` / `GBK` 编码。
- **自动去重与分类**：基于交易指纹（SHA-256）去重，并通过 `rules.default.json` 关键词自动归类支出。

## 快速开始
```bash
python -m solobiz_cleaner.cli -i examples/sample_wechat.csv -o cleaned.csv
```
或者直接用浏览器双击打开 `web/index.html`。

## Lite（开源） vs Pro（完整工具包）
| 功能 | Lite（本仓库 MIT 开源） | Pro v1.1（[爱发电主页](https://afdian.com/a/dismuse)） |
| :--- | :---: | :---: |
| 微信/支付宝 CSV 去重与分类 | ✅ | ✅ |
| 6 表联动 Excel / WPS 财务利润模板 | — | ✅ |
| 多币种汇率折算 + 月度损益图表 + 税费/时薪看板 | — | ✅ |

> 本项目由 AI 辅助研发，并已通过自动化单元测试验证。
