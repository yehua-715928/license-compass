# License Compass · 开源许可证罗盘

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)](https://www.python.org/)
[![Dependencies](https://img.shields.io/badge/dependencies-none-brightgreen.svg)](#依赖与合规)

> 一个帮助学生和开发者查询、对比、选择常见开源许可证的零依赖命令行小工具。

## 项目简介

给项目“上牌照”之前，很多人分不清 MIT、Apache-2.0、GPL-3.0 到底差在哪里。**License Compass** 把常见许可证的关键条款整理成结构化数据，用一条命令就能回答：

- 这个许可证能商用、能修改、能闭源分发吗？
- 有没有明确的专利授权？衍生作品要不要继续开源？
- 我的项目想要“允许闭源 + 专利保护”，应该选哪个？

本项目同时是“实验二：给自己的项目上牌照”的实践载体：仓库包含完整的 [LICENSE](LICENSE)、[README](README.md) 与 [合规判断报告](COMPLIANCE.md)。

## 功能特性

- `list`：列出内置的 8 种常见许可证（MIT、Apache-2.0、BSD-3-Clause、Unlicense、GPL-3.0、AGPL-3.0、LGPL-3.0、MPL-2.0）
- `show`：查看单个许可证的权限、条件、限制与专利条款
- `compare`：多许可证并排对比，自动按中文显示宽度对齐表格
- `suggest`：根据“能否闭源 / 是否重视专利 / 是否要求继续开源 / 是否为库或网络服务”给出排序建议与理由
- `--json`：所有子命令支持 JSON 输出，方便脚本集成
- 仅使用 Python 标准库，无需安装任何第三方依赖

## 快速开始

### 环境要求

- Python 3.8 及以上（在 Python 3.14 上开发并测试）
- 无需 `pip install`，克隆后即可运行

```bash
git clone https://github.com/<你的GitHub用户名>/license-compass.git
cd license-compass
```

### 运行示例

```bash
# 列出所有许可证
python src/license_compass.py list

# 查看 MIT 的详细条款
python src/license_compass.py show MIT

# 对比 MIT 与 Apache-2.0
python src/license_compass.py compare MIT Apache-2.0

# 场景推荐：允许衍生作品闭源，并希望有明确专利授权
python src/license_compass.py suggest --closed --patent

# 场景推荐：强著佐权 + 网络服务
python src/license_compass.py suggest --keep-open --network

# JSON 输出
python src/license_compass.py suggest --closed --patent --json
```

Windows 下如果 `python` 命令不可用，可以改用 `py src/license_compass.py ...`。

`suggest --closed --patent` 的输出类似：

```text
推荐结果（按优先级从高到低）：
1. Apache-2.0 — Apache License 2.0
   理由：宽松且含明确专利授权与专利报复条款，可用于闭源商业分发
2. MIT — MIT License
   理由：最宽松、最简短，但没有明确的专利授权条款，专利风险需自行评估
...
```

### `suggest` 参数说明

| 参数 | 含义 |
| --- | --- |
| `--closed` | 允许修改后的衍生作品以闭源方式分发 |
| `--patent` | 希望许可证包含明确的专利授权 |
| `--keep-open` | 要求衍生作品继续开源（著佐权）；与 `--closed` 互斥 |
| `--network` | 项目以网络服务方式提供（配合 `--keep-open` 时优先 AGPL-3.0） |
| `--library` | 项目是可被第三方链接或嵌入的库（配合 `--keep-open` 时优先 LGPL-3.0） |

以上建议仅为工程层面的参考，不构成法律意见。

## 项目结构

```text
.
├── LICENSE                  # MIT 许可证全文
├── README.md                # 项目说明（本文件）
├── COMPLIANCE.md            # 合规判断：许可证选择、依赖盘点与兼容性分析
├── src/
│   └── license_compass.py   # 命令行工具实现
└── tests/
    └── test_license_compass.py  # 22 个单元测试
```

## 运行测试

```bash
python -m unittest discover -s tests -v
```

测试覆盖许可证数据完整性、别名查找、各推荐场景、中文表格渲染以及命令行退出码与 JSON 输出。

## 许可证选择说明

本项目选择 **MIT License**（SPDX：`MIT`）。理由如下：

1. 这是一个面向学习与交流的小工具，希望任何人都能自由使用、修改、再发布，包括用于商业场景。
2. MIT 条款简短、法律成本低，与“保留版权声明即可”的定位匹配。
3. 项目定位为独立命令行工具而非库或网络服务，强著佐权（GPL/AGPL）对下游约束过强。
4. MIT 没有明确的专利授权条款，这一点已在 [COMPLIANCE.md](COMPLIANCE.md) 中作为已知风险记录；若项目后续涉及专利，可考虑迁移到 Apache-2.0。

如果你希望使用本项目代码，只需在副本或衍生作品中**保留原始版权声明与 MIT 许可声明**。完整条款见 [LICENSE](LICENSE)。

## 依赖与合规

- 本项目不依赖任何第三方 Python 包，运行时仅使用 Python 标准库（`argparse`、`json`、`sys`、`unicodedata`、`typing`）。
- 测试仅使用标准库 `unittest`。
- 关于依赖许可证盘点、与常见许可证的兼容性判断及后续引入依赖时的注意事项，详见 [COMPLIANCE.md](COMPLIANCE.md)。

## 贡献指南

欢迎提交 Issue 或 Pull Request：

1. Fork 本仓库并创建特性分支：`git checkout -b feat/your-feature`
2. 修改后运行全部测试：`python -m unittest discover -s tests -v`
3. 保持代码风格简单清晰，新增许可证数据时请注明依据的官方文本。
4. 提交 Pull Request 并说明改动内容与测试结果。

## 免责声明

本工具整理的信息仅供学习与工程参考，不构成法律意见。许可证条款以官方原文为准；涉及正式商用或复杂场景时，请咨询专业律师。

## License

[MIT](LICENSE) © 2026 2329407959
