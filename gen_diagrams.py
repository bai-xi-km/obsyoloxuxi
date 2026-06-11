"""生成 OBS YOLO 架构设计图"""
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import os

DPI = 120
FONT = "Microsoft YaHei"  # Windows 中文字体

plt.rcParams["font.sans-serif"] = [FONT, "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False


def draw_architecture():
    """架构总览图 — 流水线框图"""
    fig, ax = plt.subplots(figsize=(10, 3.8))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("OBS YOLO 头部检测 — 架构总览", fontsize=14, fontweight="bold", pad=12)

    # 节点定义 (x, y, w, h, 颜色, 文本)
    nodes = [
        (2, 4, 14, 3.5, "#e74c3c",  "OBS Studio\n画面采集"),
        (19, 4, 14, 3.5, "#e67e22",  "虚拟摄像头\nVirtual Camera"),
        (36, 4, 14, 3.5, "#3498db",  "OpenCV\n读取帧"),
        (53, 4, 14, 3.5, "#2ecc71",  "YOLOv8\n人物检测"),
        (70, 4, 14, 3.5, "#1abc9c",  "头部裁剪\n正方形框"),
        (85, 4, 14, 3.5, "#9b59b6",  "窗口显示\nimshow"),
    ]

    for x, y, w, h, color, text in nodes:
        rect = mpatches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.2",
            facecolor=color, edgecolor="none", alpha=0.85
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=9, color="white", fontweight="bold", linespacing=1.5)

    # 箭头
    for i in range(len(nodes) - 1):
        x1 = nodes[i][0] + nodes[i][2]
        x2 = nodes[i + 1][0]
        yc = nodes[i][1] + nodes[i][3] / 2
        ax.annotate("", xy=(x2, yc), xytext=(x1, yc),
                    arrowprops=dict(arrowstyle="->", lw=2, color="#555"))

    # 回环箭头
    ax.annotate("", xy=(92, 4), xytext=(99, 4),
                arrowprops=dict(arrowstyle="->", lw=1.5, color="#888"))
    ax.text(99.5, 4, "OBS 窗口\n采集捕获", ha="left", va="center",
            fontsize=8, color="#888", fontweight="bold")

    out = os.path.join(OUTPUT, "architecture.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", pad_inches=0.3)
    plt.close(fig)
    print(f"[OK] {out}")


def draw_dataflow():
    """数据流图 — 详细流程"""
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 10)
    ax.axis("off")
    ax.set_title("OBS YOLO 头部检测 — 数据流", fontsize=14, fontweight="bold", pad=12)

    # 左侧：处理流程
    steps = [
        (3, 7.5, 28, 1.8, "#e74c3c",  "OBS 采集画面\n显示器/游戏/窗口"),
        (3, 5.0, 28, 1.8, "#e67e22",  "输出到虚拟摄像头\nobs_frontend_start_virtualcam"),
        (3, 2.5, 28, 1.8, "#3498db",  "OpenCV 读取帧\ncv2.VideoCapture(idx, DSHOW)"),
        (3, 0, 28, 1.8, "#2ecc71",    "YOLO 推理\nmodel(frame, conf=0.08)"),
    ]

    for x, y, w, h, color, text in steps:
        rect = mpatches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.15",
            facecolor=color, edgecolor="none", alpha=0.8
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=9, color="white", fontweight="bold", linespacing=1.5)

    for i in range(len(steps) - 1):
        y1 = steps[i][1]
        y2 = steps[i + 1][1] + steps[i + 1][3]
        xc = steps[i][0] + steps[i][2] / 2
        ax.annotate("", xy=(xc, y1 - 0.1), xytext=(xc, y2 + 0.1),
                    arrowprops=dict(arrowstyle="->", lw=2, color="#555"))

    # 右侧：数据处理
    boxes = [
        (52, 7.0, 20, 2.5, "#9b59b6", "BGR → RGB\ncvtColor"),
        (52, 4.0, 20, 2.5, "#1abc9c", "过滤 person 类\n仅保留置信度达标"),
        (75, 4.0, 22, 2.5, "#16a085", "全身框 → 头部框\n宽收缩15% + 高4%~34%\n强制正方形"),
        (52, 1.0, 20, 2.5, "#f39c12", "绘制检测框\nrectangle + putText"),
        (75, 1.0, 22, 2.5, "#e74c3c", "窗口显示\nimshow + waitKey"),
    ]

    for x, y, w, h, color, text in boxes:
        rect = mpatches.FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.15",
            facecolor=color, edgecolor="none", alpha=0.75
        )
        ax.add_patch(rect)
        ax.text(x + w / 2, y + h / 2, text, ha="center", va="center",
                fontsize=8.5, color="white", fontweight="bold", linespacing=1.4)

    # 从 YOLO 到右侧的连线
    for ry in [8.25, 7.25, 6.25, 4.5, 2.25]:
        ax.annotate("", xy=(52, ry), xytext=(31, ry),
                    arrowprops=dict(arrowstyle="->", lw=1.5, color="#888",
                                    connectionstyle="arc3,rad=0.1"))

    out = os.path.join(OUTPUT, "dataflow.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", pad_inches=0.3)
    plt.close(fig)
    print(f"[OK] {out}")


def draw_algorithm():
    """算法细节图 — 头部框转换"""
    fig, axes = plt.subplots(1, 3, figsize=(9, 3.5), gridspec_kw={"wspace": 0.4})
    fig.suptitle("头部框算法 — 全身检测 → 头部正方形", fontsize=13, fontweight="bold", y=1.02)

    # 阶段1: 全身检测框
    ax1 = axes[0]
    ax1.set_xlim(0, 10)
    ax1.set_ylim(0, 12)
    ax1.set_aspect("equal")
    ax1.axis("off")
    ax1.set_title("① YOLO 全身检测", fontsize=10, pad=6)

    body = mpatches.FancyBboxPatch(
        (2, 1), 6, 10, boxstyle="round,pad=0.1",
        facecolor="#3498db", edgecolor="#2980b9", alpha=0.3, lw=2
    )
    ax1.add_patch(body)
    ax1.text(5, 6, "person\n全身框", ha="center", va="center",
             fontsize=9, color="#2980b9", fontweight="bold")

    # 阶段2: 头部区域估算
    ax2 = axes[1]
    ax2.set_xlim(0, 10)
    ax2.set_ylim(0, 12)
    ax2.set_aspect("equal")
    ax2.axis("off")
    ax2.set_title("② 估算头部区域", fontsize=10, pad=6)

    body2 = mpatches.FancyBboxPatch(
        (2, 1), 6, 10, boxstyle="round,pad=0.1",
        facecolor="#bdc3c7", edgecolor="#95a5a6", alpha=0.2, lw=1
    )
    ax2.add_patch(body2)
    ax2.text(5, 6, "全身框\n(参考)", ha="center", va="center",
             fontsize=8, color="#95a5a6")

    # 头部框
    head = mpatches.FancyBboxPatch(
        (2.9, 9.5), 4.2, 2.4, boxstyle="round,pad=0.08",
        facecolor="#2ecc71", edgecolor="#27ae60", alpha=0.5, lw=2.5
    )
    ax2.add_patch(head)
    ax2.text(5, 10.7, "头部\nh=ph×0.30\nw=pw×0.70", ha="center", va="center",
             fontsize=8, color="#27ae60", fontweight="bold")

    # 标注线
    ax2.annotate("", xy=(2.9, 9.5), xytext=(2.9, 11.9),
                 arrowprops=dict(arrowstyle="<->", lw=1, color="#e74c3c"))
    ax2.text(2.2, 10.7, "ph*0.30", ha="right", va="center",
             fontsize=7.5, color="#e74c3c")

    # 阶段3: 正方形输出
    ax3 = axes[2]
    ax3.set_xlim(0, 10)
    ax3.set_ylim(0, 12)
    ax3.set_aspect("equal")
    ax3.axis("off")
    ax3.set_title("③ 强制正方形", fontsize=10, pad=6)

    # 矩形虚线
    rect_r = mpatches.FancyBboxPatch(
        (2.9, 9.5), 4.2, 2.4, boxstyle="round,pad=0.08",
        facecolor="none", edgecolor="#95a5a6", alpha=0.5, lw=1, linestyle="--"
    )
    ax3.add_patch(rect_r)

    # 正方形实线
    size = 2.4  # max(w, h) = 4.2 vs 2.4, so take 4.2... wait that's width=4.2 vs height=2.4
    # Actually the square side = max(4.2, 2.4) = 4.2, centered
    cx, cy = 5, 10.7
    sq = mpatches.FancyBboxPatch(
        (cx - 2.1, cy - 2.1), 4.2, 4.2, boxstyle="round,pad=0.08",
        facecolor="#e74c3c", edgecolor="#c0392b", alpha=0.3, lw=2.5
    )
    ax3.add_patch(sq)
    ax3.text(5, 10.7, "正方形\nside = max(w, h)", ha="center", va="center",
             fontsize=8, color="#c0392b", fontweight="bold")

    out = os.path.join(OUTPUT, "algorithm.png")
    fig.savefig(out, dpi=DPI, bbox_inches="tight", pad_inches=0.3)
    plt.close(fig)
    print(f"[OK] {out}")


if __name__ == "__main__":
    OUTPUT = os.path.dirname(os.path.abspath(__file__))
    draw_architecture()
    draw_dataflow()
    draw_algorithm()
    print("全部图片生成完成")
