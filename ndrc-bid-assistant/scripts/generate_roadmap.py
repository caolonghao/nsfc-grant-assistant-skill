#!/usr/bin/env python3
# /// script
# requires-python = ">=3.10"
# dependencies = ["matplotlib"]
# ///
"""Generate a simple NDRC project roadmap figure.

Examples:
    uv run scripts/generate_roadmap.py --title "项目实施路线图" --nodes "政策依据,建设内容,实施路径,验收指标,运营绩效" --output roadmap.png
    uv run scripts/generate_roadmap.py --config roadmap.json --output roadmap.png
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

plt = None
FancyBboxPatch = None


def load_matplotlib(parser: argparse.ArgumentParser) -> None:
    global plt, FancyBboxPatch
    if plt is not None and FancyBboxPatch is not None:
        return

    try:
        import matplotlib

        matplotlib.use("Agg")
        import matplotlib.pyplot as pyplot
        from matplotlib.patches import FancyBboxPatch as FancyBboxPatchClass
    except ImportError:
        parser.error("matplotlib is required for plotting. Run with: uv run scripts/generate_roadmap.py")

    plt = pyplot
    FancyBboxPatch = FancyBboxPatchClass


def parse_figsize(value: str) -> tuple[float, float]:
    parts = value.split(",")
    if len(parts) != 2:
        raise argparse.ArgumentTypeError("must be WIDTH,HEIGHT")
    try:
        width, height = (float(part) for part in parts)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("must be WIDTH,HEIGHT") from exc
    if width <= 0 or height <= 0:
        raise argparse.ArgumentTypeError("must use positive width and height")
    return width, height


def read_config(path: Path, parser: argparse.ArgumentParser) -> dict:
    try:
        content = path.read_text(encoding="utf-8")
    except OSError as exc:
        parser.error(f"cannot read config file {path}: {exc.strerror or exc}")

    try:
        config = json.loads(content)
    except json.JSONDecodeError as exc:
        parser.error(f"invalid JSON in config file {path}: {exc.msg} at line {exc.lineno} column {exc.colno}")

    if not isinstance(config, dict):
        parser.error("config file must contain a JSON object")

    levels = config.get("levels")
    if not levels:
        parser.error("config must include non-empty levels")

    return config


def setup_chinese_font() -> None:
    import matplotlib.font_manager as fm

    candidates = [
        "PingFang SC",
        "Microsoft YaHei",
        "SimHei",
        "Noto Sans CJK SC",
        "Source Han Sans SC",
        "WenQuanYi Micro Hei",
        "STHeiti",
    ]
    available = {font.name for font in fm.fontManager.ttflist}
    for font in candidates:
        if font in available:
            plt.rcParams["font.sans-serif"] = [font] + plt.rcParams["font.sans-serif"]
            plt.rcParams["axes.unicode_minus"] = False
            return


def draw_flowchart(
    nodes: list[str],
    title: str,
    output: Path,
    dpi: int,
    figsize: tuple[float, float],
) -> None:
    assert plt is not None
    assert FancyBboxPatch is not None
    setup_chinese_font()

    colors = ["#2F5597", "#5B9BD5", "#70AD47", "#FFC000", "#ED7D31", "#7F7F7F"]
    fig, ax = plt.subplots(figsize=figsize)
    ax.set_xlim(-0.6, len(nodes) - 0.4)
    ax.set_ylim(-1.0, 1.0)
    ax.axis("off")
    ax.set_title(title, fontsize=16, fontweight="bold", pad=18)

    box_width = 0.68
    box_height = 0.46

    for index, node in enumerate(nodes):
        color = colors[index % len(colors)]
        box = FancyBboxPatch(
            (index - box_width / 2, -box_height / 2),
            box_width,
            box_height,
            boxstyle="round,pad=0.04",
            facecolor=color,
            edgecolor="white",
            linewidth=2,
            alpha=0.95,
        )
        ax.add_patch(box)
        ax.text(
            index,
            0,
            node,
            ha="center",
            va="center",
            fontsize=10,
            color="white",
            fontweight="bold",
            wrap=True,
        )

        if index < len(nodes) - 1:
            ax.annotate(
                "",
                xy=(index + 1 - box_width / 2 - 0.05, 0),
                xytext=(index + box_width / 2 + 0.05, 0),
                arrowprops={"arrowstyle": "->", "color": "#333333", "lw": 1.8},
            )

    plt.tight_layout()
    plt.savefig(output, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved to {output} ({dpi} DPI)")


def draw_hierarchical(config: dict, output: Path, dpi: int) -> None:
    assert plt is not None
    assert FancyBboxPatch is not None
    setup_chinese_font()

    title = config.get("title", "项目实施路线图")
    levels = config.get("levels", [])
    if not levels:
        raise ValueError("Config must include non-empty levels")

    max_items = max(len(level.get("items", [])) for level in levels)
    fig, ax = plt.subplots(figsize=(max(8, max_items * 2.5), max(4, len(levels) * 1.8)))
    ax.set_xlim(-0.8, max_items - 0.2)
    ax.set_ylim(-0.6, len(levels) - 0.4)
    ax.axis("off")
    ax.invert_yaxis()
    ax.set_title(title, fontsize=16, fontweight="bold", pad=18)

    colors = ["#2F5597", "#70AD47", "#FFC000", "#ED7D31", "#5B9BD5"]

    for level_index, level in enumerate(levels):
        items = level.get("items", [])
        start_x = (max_items - len(items)) / 2
        ax.text(
            -0.35,
            level_index,
            level.get("label", ""),
            ha="right",
            va="center",
            fontsize=11,
            fontweight="bold",
            color="#333333",
        )

        for item_index, item in enumerate(items):
            x = start_x + item_index
            color = colors[level_index % len(colors)]
            box = FancyBboxPatch(
                (x - 0.42, level_index - 0.22),
                0.84,
                0.44,
                boxstyle="round,pad=0.04",
                facecolor=color,
                edgecolor="white",
                linewidth=2,
                alpha=0.9,
            )
            ax.add_patch(box)
            ax.text(x, level_index, item, ha="center", va="center", fontsize=9, color="white", fontweight="bold")

            if level_index < len(levels) - 1:
                next_items = levels[level_index + 1].get("items", [])
                next_start = (max_items - len(next_items)) / 2
                for next_index in range(len(next_items)):
                    nx = next_start + next_index
                    ax.annotate(
                        "",
                        xy=(nx, level_index + 1 - 0.24),
                        xytext=(x, level_index + 0.24),
                        arrowprops={"arrowstyle": "->", "color": "#999999", "lw": 0.8, "alpha": 0.45},
                    )

    plt.tight_layout()
    plt.savefig(output, dpi=dpi, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print(f"Saved to {output} ({dpi} DPI)")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate NDRC project roadmap figures")
    parser.add_argument("--title", default="项目实施路线图", help="Figure title")
    parser.add_argument("--nodes", help="Comma-separated node labels for a flowchart")
    parser.add_argument("--config", type=Path, help="JSON config file for hierarchical roadmap")
    parser.add_argument("--output", type=Path, default=Path("roadmap.png"), help="Output image path")
    parser.add_argument("--dpi", type=int, default=300, help="Resolution")
    parser.add_argument("--figsize", type=parse_figsize, default=(12.0, 6.0), help="Figure size as width,height")
    args = parser.parse_args()

    if args.config:
        config = read_config(args.config, parser)
        load_matplotlib(parser)
        draw_hierarchical(config, args.output, args.dpi)
        return

    nodes = [node.strip() for node in (args.nodes or "政策依据,建设内容,实施路径,验收指标,运营绩效").split(",")]
    load_matplotlib(parser)
    draw_flowchart(nodes, args.title, args.output, args.dpi, args.figsize)


if __name__ == "__main__":
    main()
