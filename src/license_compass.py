#!/usr/bin/env python3
"""License Compass — 常见开源许可证的查询、对比与选择工具。

零第三方依赖，仅使用 Python 标准库（Python 3.8+）。
输出仅供学习与工程参考，不构成法律意见。
"""

from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from typing import Any


LICENSES: dict[str, dict[str, Any]] = {
    "MIT": {
        "spdx": "MIT",
        "name": "MIT License",
        "group": "宽松型（Permissive）",
        "summary": "最短、最宽松的许可证之一，保留版权声明即可自由使用。",
        "commercial_use": "允许",
        "modification": "允许",
        "distribution": "允许",
        "private_use": "允许",
        "patent_grant": "无明确条款",
        "source_disclosure": "不要求",
        "same_license": "不要求",
        "network_trigger": "否",
        "closed_derivative": "允许",
        "conditions": [
            "保留原版权声明与许可声明",
            "软件按“原样”提供，不附带任何担保",
        ],
        "limitations": [
            "未明确授予专利权",
            "未授予商标使用权",
        ],
    },
    "Apache-2.0": {
        "spdx": "Apache-2.0",
        "name": "Apache License 2.0",
        "group": "宽松型（Permissive）",
        "summary": "宽松许可，含明确专利授权和专利报复条款，适合企业协作。",
        "commercial_use": "允许",
        "modification": "允许",
        "distribution": "允许",
        "private_use": "允许",
        "patent_grant": "明确授予（含专利报复条款）",
        "source_disclosure": "不要求",
        "same_license": "不要求",
        "network_trigger": "否",
        "closed_derivative": "允许",
        "conditions": [
            "保留版权、许可与 NOTICE 声明（如有）",
            "在修改过的文件中标明改动",
            "若提起诉讼主张专利侵权，专利授权终止",
        ],
        "limitations": [
            "未授予商标使用权",
            "与 GPL-2.0 不兼容",
        ],
    },
    "BSD-3-Clause": {
        "spdx": "BSD-3-Clause",
        "name": "BSD 3-Clause License",
        "group": "宽松型（Permissive）",
        "summary": "宽松许可，禁止使用作者名义为衍生产品背书。",
        "commercial_use": "允许",
        "modification": "允许",
        "distribution": "允许",
        "private_use": "允许",
        "patent_grant": "无明确条款",
        "source_disclosure": "不要求",
        "same_license": "不要求",
        "network_trigger": "否",
        "closed_derivative": "允许",
        "conditions": [
            "保留版权声明、条件列表与免责声明",
            "不得用作者或贡献者名义为衍生产品背书",
        ],
        "limitations": [
            "未明确授予专利权",
            "未授予商标使用权",
        ],
    },
    "Unlicense": {
        "spdx": "Unlicense",
        "name": "The Unlicense",
        "group": "公有领域贡献（Public Domain）",
        "summary": "放弃版权、将作品贡献至公有领域的声明式许可证。",
        "commercial_use": "允许",
        "modification": "允许",
        "distribution": "允许",
        "private_use": "允许",
        "patent_grant": "无明确条款",
        "source_disclosure": "不要求",
        "same_license": "不要求",
        "network_trigger": "否",
        "closed_derivative": "允许",
        "conditions": [
            "无强制义务（建议保留原始声明以便追溯）",
        ],
        "limitations": [
            "仅放弃版权，不含明确的专利授权",
            "部分司法辖区对公有领域放弃的效力存在不确定性",
        ],
    },
    "GPL-3.0": {
        "spdx": "GPL-3.0",
        "name": "GNU General Public License v3.0",
        "group": "强著佐权（Strong Copyleft）",
        "summary": "强著佐权：分发衍生作品时须整体以 GPL-3.0 开源并提供源码。",
        "commercial_use": "允许",
        "modification": "允许",
        "distribution": "允许",
        "private_use": "允许",
        "patent_grant": "明确授予",
        "source_disclosure": "分发时须提供完整对应源码",
        "same_license": "是（整体衍生作品）",
        "network_trigger": "否（网络服务本身不触发，AGPL 才触发）",
        "closed_derivative": "不允许（整体衍生作品须开源）",
        "conditions": [
            "分发时提供完整对应源码",
            "衍生作品须整体以 GPL-3.0 发布",
            "保留版权与许可声明，标明修改",
            "不得附加进一步的限制条款",
        ],
        "limitations": [
            "与 GPL-2.0-only 不兼容",
            "对希望闭源分发的商业项目不友好",
        ],
    },
    "AGPL-3.0": {
        "spdx": "AGPL-3.0",
        "name": "GNU Affero General Public License v3.0",
        "group": "强著佐权（含网络条款）",
        "summary": "在 GPL-3.0 基础上增加网络条款：SaaS 方式提供服务也须开放源码。",
        "commercial_use": "允许",
        "modification": "允许",
        "distribution": "允许",
        "private_use": "允许",
        "patent_grant": "明确授予",
        "source_disclosure": "分发或通过网络提供服务时须提供完整对应源码",
        "same_license": "是（整体衍生作品及网络服务）",
        "network_trigger": "是",
        "closed_derivative": "不允许（整体衍生作品及网络服务须开源）",
        "conditions": [
            "分发时提供完整对应源码",
            "衍生作品须整体以 AGPL-3.0 发布并保留声明",
            "用户通过网络与本软件交互时，须向其提供对应源码",
        ],
        "limitations": [
            "条款严格，部分企业禁止使用 AGPL 组件",
            "与 GPL-2.0-only 不兼容",
        ],
    },
    "LGPL-3.0": {
        "spdx": "LGPL-3.0",
        "name": "GNU Lesser General Public License v3.0",
        "group": "弱著佐权（Weak Copyleft）",
        "summary": "适合库：允许专有软件链接使用，修改库本身须开源。",
        "commercial_use": "允许",
        "modification": "允许",
        "distribution": "允许",
        "private_use": "允许",
        "patent_grant": "明确授予",
        "source_disclosure": "修改库时须提供库的源码",
        "same_license": "是（仅修改的库部分）",
        "network_trigger": "否",
        "closed_derivative": "有限允许（以库的形式使用并遵守链接与替换要求）",
        "conditions": [
            "修改库时须以 LGPL-3.0 公开修改部分",
            "允许用户替换或重新链接该库",
            "保留版权与许可声明",
        ],
        "limitations": [
            "静态链接或内联需额外注意合规",
            "与 GPL-2.0-only 不兼容",
        ],
    },
    "MPL-2.0": {
        "spdx": "MPL-2.0",
        "name": "Mozilla Public License 2.0",
        "group": "弱著佐权（文件级）",
        "summary": "文件级著佐权：修改的 MPL 文件须开源，可与专有代码共存。",
        "commercial_use": "允许",
        "modification": "允许",
        "distribution": "允许",
        "private_use": "允许",
        "patent_grant": "明确授予",
        "source_disclosure": "须提供修改过的 MPL 文件源码",
        "same_license": "是（仅修改的 MPL 文件）",
        "network_trigger": "否",
        "closed_derivative": "有限允许（修改的 MPL 文件须开源，更大作品可使用其他条款）",
        "conditions": [
            "修改过的 MPL 文件须继续以 MPL-2.0 发布并提供源码",
            "保留版权与许可声明",
            "以源码形式分发时须告知如何获取",
        ],
        "limitations": [
            "专利报复条款",
            "不得移除版权声明",
        ],
    },
}


_EXTRA_ALIASES: dict[str, str] = {
    "apache": "Apache-2.0",
    "apache2": "Apache-2.0",
    "apache-2": "Apache-2.0",
    "apache2.0": "Apache-2.0",
    "bsd": "BSD-3-Clause",
    "bsd3": "BSD-3-Clause",
    "bsd-3": "BSD-3-Clause",
    "gpl": "GPL-3.0",
    "gpl3": "GPL-3.0",
    "gpl-3": "GPL-3.0",
    "gplv3": "GPL-3.0",
    "agpl": "AGPL-3.0",
    "agpl3": "AGPL-3.0",
    "agpl-3": "AGPL-3.0",
    "agplv3": "AGPL-3.0",
    "lgpl": "LGPL-3.0",
    "lgpl3": "LGPL-3.0",
    "lgpl-3": "LGPL-3.0",
    "lgplv3": "LGPL-3.0",
    "mpl": "MPL-2.0",
    "mpl2": "MPL-2.0",
    "mpl-2": "MPL-2.0",
    "mpl2.0": "MPL-2.0",
}


def _build_alias_map() -> dict[str, str]:
    aliases: dict[str, str] = {key.lower(): key for key in LICENSES}
    aliases.update(_EXTRA_ALIASES)
    return aliases


_ALIASES = _build_alias_map()


DIMENSIONS: list[tuple[str, str]] = [
    ("group", "许可证类型"),
    ("commercial_use", "商业使用"),
    ("modification", "修改"),
    ("distribution", "分发"),
    ("private_use", "私有使用"),
    ("patent_grant", "专利授权"),
    ("source_disclosure", "源码公开义务"),
    ("same_license", "衍生作品是否须采用相同许可证"),
    ("network_trigger", "网络服务是否触发生效"),
    ("closed_derivative", "闭源分发修改版"),
]


def get_license(key: str) -> dict[str, Any]:
    """按 SPDX 标识或常见别名查找许可证（不区分大小写）。"""
    canonical = _ALIASES.get(str(key).strip().lower())
    if canonical is None:
        available = "、".join(LICENSES)
        raise ValueError(f"未知许可证 “{key}”。可用：{available}")
    return LICENSES[canonical]


def _recommendation(spdx: str, reason: str) -> dict[str, str]:
    return {"spdx": spdx, "name": LICENSES[spdx]["name"], "reason": reason}


def recommend(
    *,
    closed: bool = False,
    patent: bool = False,
    keep_open: bool = False,
    network: bool = False,
    library: bool = False,
) -> list[dict[str, str]]:
    """根据需求返回按推荐优先级从高到低排序的许可证列表。"""
    if closed and keep_open:
        raise ValueError(
            "--closed 与 --keep-open 含义冲突：不能既要求衍生作品可闭源，又要求其必须继续开源"
        )

    patent_note = "；含明确专利授权" if patent else ""

    if keep_open:
        if network:
            entries = [
                (
                    "AGPL-3.0",
                    "最贴合网络服务场景：用户通过网络交互时也须向其提供对应源代码，"
                    "防止他人以 SaaS 方式规避开源义务" + patent_note,
                ),
                (
                    "GPL-3.0",
                    "若项目实际上并不通过网络提供服务，可选择 GPL-3.0；"
                    "它不含网络条款，单纯的网络服务使用不会触发源码公开义务" + patent_note,
                ),
            ]
        elif library:
            entries = [
                (
                    "LGPL-3.0",
                    "弱著佐权，适合作为库使用：允许专有软件链接调用，修改库本身才须开源"
                    + patent_note,
                ),
                (
                    "MPL-2.0",
                    "文件级著佐权：只要求公开修改过的 MPL 文件源码，更易与闭源代码共存"
                    + patent_note,
                ),
                (
                    "GPL-3.0",
                    "保护最强，但链接使用该库的软件整体也可能须以 GPL 开源，商业友好度较低"
                    + patent_note,
                ),
            ]
        else:
            entries = [
                (
                    "GPL-3.0",
                    "强著佐权：分发修改后的衍生作品时须整体以 GPL-3.0 开源并提供源码"
                    + patent_note,
                ),
                (
                    "MPL-2.0",
                    "若只想在文件级别保留开源义务、允许与闭源代码共存，可选 MPL-2.0"
                    + patent_note,
                ),
                (
                    "AGPL-3.0",
                    "若未来可能以网络服务方式提供，可考虑更严格的 AGPL-3.0" + patent_note,
                ),
            ]
        return [_recommendation(spdx, reason) for spdx, reason in entries]

    entries: list[tuple[str, str]] = []
    if patent:
        entries.append(
            ("Apache-2.0", "宽松且含明确专利授权与专利报复条款，可用于闭源商业分发")
        )
        if not closed:
            entries.append(
                (
                    "MPL-2.0",
                    "文件级著佐权且含专利授权：未修改的 MPL 文件可与闭源代码共存，"
                    "修改的 MPL 文件须开源",
                )
            )
        entries += [
            ("MIT", "最宽松、最简短，但没有明确的专利授权条款，专利风险需自行评估"),
            ("BSD-3-Clause", "宽松且禁止背书，同样没有明确的专利授权条款"),
            ("Unlicense", "放弃版权、进入公有领域；无专利授权，部分司法辖区效力存疑"),
        ]
    else:
        entries += [
            (
                "MIT",
                "条款最短、最宽松，任何人可商用、修改、闭源分发，只需保留版权声明",
            ),
            (
                "Apache-2.0",
                "同为宽松许可，额外提供明确专利授权和专利报复条款，适合企业协作",
            ),
        ]
        if not closed:
            entries.append(
                (
                    "MPL-2.0",
                    "文件级弱著佐权：修改的 MPL 文件须开源，其余代码可闭源，"
                    "适合希望核心部分回馈社区的项目",
                )
            )
            if library:
                entries.append(
                    (
                        "LGPL-3.0",
                        "库场景的弱著佐权选择：允许专有软件链接，但修改库本身须开源",
                    )
                )
        entries += [
            ("BSD-3-Clause", "宽松许可，额外禁止使用作者名义为产品背书"),
            ("Unlicense", "直接放弃版权、贡献至公有领域；认可度因法域而异，且无专利条款"),
        ]
        if closed and library:
            entries += [
                (
                    "LGPL-3.0",
                    "若可接受“修改库本身须开源”，库场景也可考虑 LGPL-3.0",
                ),
                (
                    "MPL-2.0",
                    "若可接受“修改的 MPL 文件须开源”，可考虑文件级的 MPL-2.0",
                ),
            ]

    return [_recommendation(spdx, reason) for spdx, reason in entries]


# ---------------------------------------------------------------------------
# 终端渲染（按显示宽度对齐，兼容中文双宽字符）
# ---------------------------------------------------------------------------


def display_width(text: str) -> int:
    """返回字符串在等宽终端中的显示宽度。"""
    return sum(
        2 if unicodedata.east_asian_width(ch) in ("W", "F") else 1 for ch in text
    )


def _pad(text: str, width: int) -> str:
    return text + " " * max(0, width - display_width(text))


def render_table(headers: list[str], rows: list[list[str]]) -> str:
    widths = [display_width(h) for h in headers]
    for row in rows:
        if len(row) != len(headers):
            raise ValueError("表格行的列数与表头不一致")
        for index, cell in enumerate(row):
            widths[index] = max(widths[index], display_width(cell))

    def fmt(cells: list[str]) -> str:
        line = " | ".join(_pad(cell, widths[i]) for i, cell in enumerate(cells))
        return line.rstrip()

    separator = "-+-".join("-" * width for width in widths)
    return "\n".join([fmt(headers), separator, *(fmt(row) for row in rows)])


def render_license_list() -> str:
    rows = [
        [lic["spdx"], lic["name"], lic["group"], lic["summary"]]
        for lic in LICENSES.values()
    ]
    return render_table(["SPDX", "名称", "类型", "简介"], rows)


def render_license_detail(lic: dict[str, Any]) -> str:
    lines = [
        f"{lic['spdx']} — {lic['name']}",
        f"SPDX 标识: {lic['spdx']}",
        f"类型: {lic['group']}",
        f"简介: {lic['summary']}",
    ]
    for key, label in DIMENSIONS:
        if key == "group":
            continue  # 已在“类型”一行展示
        lines.append(f"{label}: {lic[key]}")
    lines.append("主要条件:")
    lines.extend(f"  - {item}" for item in lic["conditions"])
    lines.append("主要限制:")
    lines.extend(f"  - {item}" for item in lic["limitations"])
    return "\n".join(lines)


def render_comparison(licenses: list[dict[str, Any]]) -> str:
    headers = ["对比维度"] + [lic["spdx"] for lic in licenses]
    rows = [[label] + [str(lic[key]) for lic in licenses] for key, label in DIMENSIONS]
    return render_table(headers, rows)


def render_recommendations(recs: list[dict[str, str]]) -> str:
    lines = ["推荐结果（按优先级从高到低）："]
    for index, rec in enumerate(recs, 1):
        lines.append(f"{index}. {rec['spdx']} — {rec['name']}")
        lines.append(f"   理由：{rec['reason']}")
    lines.append("")
    lines.append("说明：以上为工程建议，不构成法律意见；正式商用请咨询专业律师。")
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# 命令行入口
# ---------------------------------------------------------------------------


def build_parser() -> argparse.ArgumentParser:
    json_option = argparse.ArgumentParser(add_help=False)
    json_option.add_argument("--json", action="store_true", help="以 JSON 格式输出结果")

    parser = argparse.ArgumentParser(
        prog="license_compass",
        description="License Compass — 常见开源许可证的查询、对比与选择工具",
    )
    sub = parser.add_subparsers(dest="command", required=True, metavar="<command>")

    sub.add_parser("list", parents=[json_option], help="列出所有内置许可证")

    p_show = sub.add_parser(
        "show", parents=[json_option], help="查看某个许可证的详细信息"
    )
    p_show.add_argument("license", help="SPDX 标识，例如 MIT、Apache-2.0")

    p_cmp = sub.add_parser(
        "compare", parents=[json_option], help="对比两个或多个许可证"
    )
    p_cmp.add_argument("licenses", nargs="+", help="要对比的许可证，至少两个")

    p_sug = sub.add_parser("suggest", parents=[json_option], help="根据需求给出许可证建议")
    p_sug.add_argument(
        "--closed", action="store_true", help="允许修改后的衍生作品闭源分发"
    )
    p_sug.add_argument(
        "--patent", action="store_true", help="希望许可证包含明确的专利授权"
    )
    p_sug.add_argument(
        "--keep-open", action="store_true", help="要求衍生作品继续开源（著佐权）"
    )
    p_sug.add_argument(
        "--network", action="store_true", help="项目以网络服务方式提供（配合 --keep-open）"
    )
    p_sug.add_argument(
        "--library", action="store_true", help="项目是可被第三方链接或嵌入的库"
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.command == "list":
            if args.json:
                payload = [
                    {k: lic[k] for k in ("spdx", "name", "group", "summary")}
                    for lic in LICENSES.values()
                ]
                print(json.dumps(payload, ensure_ascii=False, indent=2))
            else:
                print(render_license_list())
        elif args.command == "show":
            lic = get_license(args.license)
            if args.json:
                print(json.dumps(lic, ensure_ascii=False, indent=2))
            else:
                print(render_license_detail(lic))
        elif args.command == "compare":
            licenses = [get_license(item) for item in args.licenses]
            if len(licenses) < 2:
                raise ValueError("compare 至少需要两个许可证")
            if args.json:
                print(json.dumps(licenses, ensure_ascii=False, indent=2))
            else:
                print(render_comparison(licenses))
        elif args.command == "suggest":
            recs = recommend(
                closed=args.closed,
                patent=args.patent,
                keep_open=args.keep_open,
                network=args.network,
                library=args.library,
            )
            if args.json:
                print(json.dumps({"recommendations": recs}, ensure_ascii=False, indent=2))
            else:
                print(render_recommendations(recs))
    except ValueError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
