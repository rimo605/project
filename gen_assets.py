# -*- coding: utf-8 -*-
"""Generate charts and diagrams (PNG) for the 一课一文 document."""
import os, json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from PIL import Image

FONT = "C:/Windows/Fonts/simhei.ttf"
plt.rcParams["font.family"] = "SimHei"
plt.rcParams["axes.unicode_minus"] = False

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "anime_stats_core", "data")
OUT = os.path.join(BASE, "doc_assets")
os.makedirs(OUT, exist_ok=True)

def load(name):
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        return json.load(f)

anime = load("anime_data.json")
daily = load("daily_summary.json")
weekly = load("weekly_summary.json")
season = load("season_summary.json")

# ---------- 1. 播放量 TOP10 横向柱状图 ----------
top = sorted(anime, key=lambda x: x["total_plays"], reverse=True)[:10]
names = [a["name"] for a in top][::-1]
plays = [a["total_plays"] / 1e8 for a in top][::-1]  # 亿
fig, ax = plt.subplots(figsize=(8, 4.6))
colors = plt.cm.Blues(range(40, 240, 20))[::-1]
bars = ax.barh(names, plays, color=colors)
ax.set_xlabel("总播放量（亿次）")
ax.set_title("B站番剧播放量 TOP10", fontsize=14, fontweight="bold")
ax.bar_label(bars, fmt="%.2f亿", padding=3, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart_top10.png"), dpi=150)
plt.close(fig)

# ---------- 2. 季度播放量对比柱状图 ----------
seasons = ["春季", "夏季", "秋季", "冬季"]
vals = [next(s["total_plays"] for s in season if s["season"] == x) / 1e8 for x in seasons]
cnts = [next(s["count"] for s in season if s["season"] == x) for x in seasons]
fig, ax = plt.subplots(figsize=(7, 4.4))
bars = ax.bar(seasons, vals, color=["#4A90E2", "#F5A623", "#7ED321", "#BD10E0"])
ax.set_ylabel("总播放量（亿次）")
ax.set_title("各季度番剧总播放量对比", fontsize=14, fontweight="bold")
ax.bar_label(bars, labels=[f"{v:.2f}亿\n({c}部)" for v, c in zip(vals, cnts)], padding=3, fontsize=9)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart_season.png"), dpi=150)
plt.close(fig)

# ---------- 3. 每日播放趋势折线图 ----------
dates = [d["date"][5:] for d in daily]  # MM-DD
dvals = [d["total_plays"] / 1e8 for d in daily]
fig, ax = plt.subplots(figsize=(8, 4.2))
ax.plot(dates, dvals, marker="o", color="#E0405E", linewidth=2)
ax.set_ylabel("当日总播放量（亿次）")
ax.set_title("每日番剧总播放量趋势（最近7天）", fontsize=14, fontweight="bold")
ax.grid(alpha=0.3)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout()
fig.savefig(os.path.join(OUT, "chart_daily.png"), dpi=150)
plt.close(fig)

print("charts done")

# ================= DIAGRAMS =================
def new_fig(w, h):
    fig = plt.figure(figsize=(w, h))
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off")
    return fig, ax

def box(ax, x, y, w, h, text, fc="#EAF2FB", ec="#4A90E2"):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.02",
                       fc=fc, ec=ec, lw=1.6)
    ax.add_patch(p)
    ax.text(x + w/2, y + h/2, text, ha="center", va="center", fontsize=10,
            fontweight="bold", color="#1f3b5c")
    return p

def arrow(ax, x1, y1, x2, y2, color="#555"):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2),
                  arrowstyle="-|>", mutation_scale=14, lw=1.4, color=color))

# ---------- 4. 系统架构图 ----------
fig, ax = new_fig(9, 6.9)
ax.set_xlim(0, 9); ax.set_ylim(0, 6.9)
box(ax, 3.4, 5.5, 2.2, 0.7, "用户浏览器\n(前端展示层)")
box(ax, 3.0, 4.0, 3.0, 0.9, "Flask RESTful API\napp.py (后端服务层)")
box(ax, 3.0, 2.5, 3.0, 0.9, "MySQL 数据库\nanime_stats (存储层)")
box(ax, 3.0, 1.0, 3.0, 0.9, "Python 爬虫\nspider.py (数据采集层)")
box(ax, 0.3, 1.05, 2.2, 0.8, "B站番剧详情页\n(数据源)")
arrow(ax, 4.5, 5.5, 4.5, 4.95)
ax.text(4.65, 5.2, "HTTP 请求(页面/接口)", fontsize=8, color="#555")
arrow(ax, 4.5, 4.0, 4.5, 3.45)
ax.text(4.65, 3.7, "SQL 查询", fontsize=8, color="#555")
arrow(ax, 4.5, 1.9, 4.5, 2.45)
ax.text(4.65, 2.15, "入库", fontsize=8, color="#555")
arrow(ax, 2.5, 1.45, 2.95, 1.45)
ax.text(2.35, 1.6, "解析抓取", fontsize=8, color="#555")
# 返回 JSON / 页面 (Flask -> 浏览器)
ax.add_patch(FancyArrowPatch((6.0, 4.45), (5.65, 5.8), arrowstyle="-|>",
              mutation_scale=14, lw=1.4, color="#E0405E",
              connectionstyle="arc3,rad=-0.25"))
ax.text(6.5, 5.1, "返回 JSON / 页面", fontsize=8, color="#E0405E")
ax.set_title("系统总体架构图", fontsize=15, fontweight="bold", color="#1f3b5c", y=0.99)
plt.savefig(os.path.join(OUT, "arch.png"), dpi=150)
plt.close(fig)

# ---------- 5. E-R 图 ----------
fig, ax = new_fig(9.5, 6.2)
ax.set_xlim(0, 9.5); ax.set_ylim(0, 6.2)
def entity(ax, x, y, title, attrs):
    w, h = 2.6, 0.5 + 0.32*len(attrs)
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.01",
                       fc="#FFF6E5", ec="#F5A623", lw=1.6)
    ax.add_patch(p)
    ax.text(x+w/2, y+h-0.28, title, ha="center", va="center",
            fontsize=10, fontweight="bold", color="#8a5a00")
    for i, a in enumerate(attrs):
        ax.text(x+0.12, y+h-0.55-0.32*i, a, ha="left", va="center", fontsize=8)
    return x+w/2, y+h/2

e1 = entity(ax, 0.5, 2.4, "anime (主表)",
            ["PK id (media_id)", "name 名称", "season 季度", "total_plays 播放量",
             "rating 评分", "followers 追番", "danmaku 弹幕", "status 状态", "cover/summary"])
e2 = entity(ax, 6.6, 4.2, "anime_weekly_play",
            ["FK anime_id", "week_number 周", "play_count 播放量"])
e3 = entity(ax, 6.6, 2.3, "anime_daily_play",
            ["FK anime_id", "play_date 日期", "play_count 播放量"])
e4 = entity(ax, 6.6, 0.4, "anime_platform_stat",
            ["FK anime_id", "platform 平台", "percentage 占比"])
cx, cy = e1
for (ex, ey) in [e2, e3, e4]:
    ax.add_patch(FancyArrowPatch((3.15, cy), (6.55, ey),
                  arrowstyle="-|>", mutation_scale=12, lw=1.3, color="#999"))
ax.text(4.6, 4.3, "1 : N", fontsize=9, color="#999")
ax.set_title("数据库 E-R 图（实体关系模型）", fontsize=15, fontweight="bold", color="#8a5a00", y=0.99)
plt.savefig(os.path.join(OUT, "er.png"), dpi=150)
plt.close(fig)

# ---------- 6. 趋势分析 时序图 (sequence) ----------
fig, ax = new_fig(9, 5)
ax.set_xlim(0, 9); ax.set_ylim(0, 5)
actors = [("用户/浏览器", 1.0), ("前端 JS", 3.0), ("Flask API", 5.0), ("MySQL", 7.0)]
for name, x in actors:
    ax.plot([x, x], [0.6, 4.4], color="#4A90E2", lw=1.4)
    ax.text(x, 4.6, name, ha="center", va="center", fontsize=9, fontweight="bold")
msgs = [
    (3.0, 1.0, 5.0, "① 发起查询/趋势分析请求 (AJAX)"),
    (5.0, 3.0, 7.0, "② 执行 SQL 聚合 (周/日/季汇总、TOP、占比)"),
    (7.0, 5.0, 5.0, "③ 返回查询结果集"),
    (5.0, 3.0, 3.0, "④ 封装 JSON 响应"),
    (3.0, 1.0, 3.0, "⑤ Chart.js 渲染可视化图表"),
]
ys = [4.0, 3.2, 2.6, 2.0, 1.2]
for (y, (x1, xa, x2, label)) in zip(ys, msgs):
    color = "#E0405E" if x1 == x2 else "#4A90E2"
    if x1 < x2:
        ax.add_patch(FancyArrowPatch((x1, y), (x2-0.05, y), arrowstyle="-|>",
                      mutation_scale=11, lw=1.2, color=color))
    elif x1 > x2:
        ax.add_patch(FancyArrowPatch((x1, y), (x2+0.05, y), arrowstyle="-|>",
                      mutation_scale=11, lw=1.2, color=color))
    else:
        ax.add_patch(FancyArrowPatch((x1, y), (x1, y-0.35), arrowstyle="-|>",
                      mutation_scale=11, lw=1.2, color=color))
    ax.text((x1+x2)/2 if x1 != x2 else x1+0.5, y+0.12, label, fontsize=8.2,
            ha="center" if x1 != x2 else "left", color="#333")
ax.set_title("数据查询与趋势分析 时序图", fontsize=14, fontweight="bold", color="#1f3b5c", y=0.99)
ax.axis("off")
plt.savefig(os.path.join(OUT, "sequence.png"), dpi=150)
plt.close(fig)

# ---------- crop/normalize PPT screenshots ----------
import zipfile, io
z = zipfile.ZipFile(os.path.join(BASE, "233020322-汪旭阳-答辩PPT.pptx"))
# verified real screenshots: image25=TOP10排行界面, image32=PowerShell运行app.py, image31=项目文件结构
shots = {
    "shot_ui_top10.png": "ppt/media/image25.png",
    "shot_run.png": "ppt/media/image32.png",
    "shot_structure.png": "ppt/media/image31.png",
}
for out_name, member in shots.items():
    img = Image.open(io.BytesIO(z.read(member))).convert("RGB")
    img.save(os.path.join(OUT, out_name))
print("screenshots extracted:", list(shots))
print("ALL ASSETS DONE")
