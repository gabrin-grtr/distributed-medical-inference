"""
Generates high-impact presentation-specific figures for the PC3 slide deck.
Visual styling:
- Palette: Graphite (#18181b), Warm Slate (#334155), Amber/Orange (#ea580c), Emerald (#059669), Cobalt (#2563eb).
- Typography: Extra large fonts (12-16pt) for maximum slide legibility.
- Aspect ratio: Tailored for 16:9 slide cards.
"""

import os
import json
import matplotlib.pyplot as plt
import numpy as np

OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "presentation_figures"))
os.makedirs(OUTPUT_DIR, exist_ok=True)

DATA_PATH = os.path.abspath(os.path.join(os.path.dirname(__file__), "saturation_report.json"))

plt.rcParams['font.family'] = 'DejaVu Sans'

def generate_presentation_charts():
    if not os.path.exists(DATA_PATH):
        print(f"[!] File not found: {DATA_PATH}")
        return

    with open(DATA_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    comp = data["comparative_modes"]
    modes = ["SEQUENTIAL", "PARALLEL", "DISTRIBUTED", "PARALLEL_DISTRIBUTED"]
    short_labels = ["Sequential\n(Baseline)", "Parallel\n(Local Threads)", "Distributed\n(RabbitMQ AMQP)", "Parallel Dist.\n(Cluster Pool)"]

    tps_vals = [comp[m]["throughput_tps"] for m in modes]
    p50_lat  = [comp[m]["latency_p50_ms"] for m in modes]
    p90_lat  = [comp[m]["latency_p90_ms"] for m in modes]

    # -------------------------------------------------------------------------
    # 1. THROUGHPUT BAR CHART (Presentation Theme)
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.5, 4.4), dpi=300)
    fig.patch.set_facecolor('#ffffff')
    ax.set_facecolor('#fcfcfd')

    colors = ['#94a3b8', '#059669', '#d97706', '#ea580c']
    bars = ax.bar(short_labels, tps_vals, color=colors, width=0.48, edgecolor='#18181b', linewidth=1.4)

    for i, bar in enumerate(bars):
        h = bar.get_height()
        speedup = h / max(tps_vals[0], 0.01)
        speedup_text = "Baseline" if i == 0 else f"{speedup:.1f}x Faster"
        ax.annotate(f"{h:.1f} TPS\n({speedup_text})",
                    xy=(bar.get_x() + bar.get_width() / 2, h),
                    xytext=(0, 6), textcoords="offset points",
                    ha='center', va='bottom', fontsize=11, fontweight='bold', color='#18181b')

    ax.set_ylabel("Throughput (Transactions / Sec)", fontsize=11, fontweight='bold', color='#27272a')
    ax.set_ylim(0, max(tps_vals) * 1.35)
    ax.grid(axis='y', linestyle='--', alpha=0.4, color='#cbd5e1')
    ax.tick_params(axis='x', labelsize=10.5, colors='#18181b')
    ax.tick_params(axis='y', labelsize=10, colors='#18181b')
    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)
    for spine in ['bottom', 'left']:
        ax.spines[spine].set_linewidth(1.2)
        ax.spines[spine].set_color('#71717a')

    plt.tight_layout()
    p1 = os.path.join(OUTPUT_DIR, "pres_throughput.png")
    plt.savefig(p1, dpi=300)
    plt.close()
    print(f"[✓] Generated: {p1}")

    # -------------------------------------------------------------------------
    # 2. PARALLEL VS DISTRIBUTED LATENCY OVERHEAD COMPARISON
    # -------------------------------------------------------------------------
    fig, ax = plt.subplots(figsize=(7.5, 4.4), dpi=300)
    fig.patch.set_facecolor('#ffffff')
    ax.set_facecolor('#fcfcfd')

    eval_modes = ["Parallel (Local)", "Parallel Distributed"]
    p50_comparison = [comp["PARALLEL"]["latency_p50_ms"], comp["PARALLEL_DISTRIBUTED"]["latency_p50_ms"]]
    p90_comparison = [comp["PARALLEL"]["latency_p90_ms"], comp["PARALLEL_DISTRIBUTED"]["latency_p90_ms"]]

    x = np.arange(len(eval_modes))
    w = 0.32

    b1 = ax.bar(x - w/2, p50_comparison, w, label="P50 Median Latency", color='#059669', edgecolor='#18181b', linewidth=1.4)
    b2 = ax.bar(x + w/2, p90_comparison, w, label="P90 Tail Latency", color='#ea580c', edgecolor='#18181b', linewidth=1.4)

    for bar in b1:
        h = bar.get_height()
        ax.annotate(f"{h:.1f} ms", xy=(bar.get_x() + bar.get_width()/2, h),
                    xytext=(0, 5), textcoords="offset points",
                    ha='center', va='bottom', fontsize=10.5, fontweight='bold', color='#065f46')

    for bar in b2:
        h = bar.get_height()
        ax.annotate(f"{h:.0f} ms", xy=(bar.get_x() + bar.get_width()/2, h),
                    xytext=(0, 5), textcoords="offset points",
                    ha='center', va='bottom', fontsize=10.5, fontweight='bold', color='#9a3412')

    ax.set_ylabel("Response Latency (Milliseconds)", fontsize=11, fontweight='bold', color='#27272a')
    ax.set_xticks(x)
    ax.set_xticklabels(eval_modes, fontsize=11, fontweight='bold', color='#18181b')
    ax.set_ylim(0, max(p90_comparison) * 1.25)
    ax.grid(axis='y', linestyle='--', alpha=0.4, color='#cbd5e1')
    ax.legend(frameon=True, facecolor='#ffffff', edgecolor='#cbd5e1', fontsize=10.5)

    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)
    for spine in ['bottom', 'left']:
        ax.spines[spine].set_linewidth(1.2)
        ax.spines[spine].set_color('#71717a')

    plt.tight_layout()
    p2 = os.path.join(OUTPUT_DIR, "pres_latency_tradeoff.png")
    plt.savefig(p2, dpi=300)
    plt.close()
    print(f"[✓] Generated: {p2}")

if __name__ == "__main__":
    generate_presentation_charts()
