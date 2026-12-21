# -*- coding: utf-8 -*-
"""Fill the 《专业综合实战-2》一课一文 template with real project content."""
import os, copy
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "doc_assets")
SRC = os.path.join(BASE, "《专业综合实战-2》-一课一文.docx")
DST = os.path.join(BASE, "《专业综合实战-2》-一课一文（已完成）.docx")

doc = Document(SRC)

# capture original table references BEFORE any new table is added
T_DATASOURCE, T_FUNC, T_TECH, T_TEST = doc.tables[0], doc.tables[1], doc.tables[2], doc.tables[3]

# ---- set CJK-friendly default font ----
style = doc.styles["Normal"]
style.font.name = "宋体"
style.font.size = Pt(12)
style.element.rPr.rFonts.set(qn("w:eastAsia"), "宋体")

def set_run_font(run, name="宋体", size=12, bold=False):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)

def find_para(substr):
    for p in doc.paragraphs:
        if substr in p.text:
            return p
    raise ValueError("placeholder not found: " + substr)

def replace_text(p, text):
    # clear existing runs, set one run
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    run = p.add_run(text)
    set_run_font(run)
    return p

def add_after(ref_p, text=None, size=12, bold=False, align=None, style=None):
    new_p = doc.add_paragraph(style=style)
    if text:
        run = new_p.add_run(text)
        set_run_font(run, size=size, bold=bold)
    if align:
        new_p.alignment = align
    ref_p._p.addnext(new_p._p)
    return new_p

def add_pic_after(ref_p, img, width_cm=14, caption=None):
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(); run.add_picture(img, width=Cm(width_cm))
    ref_p._p.addnext(p._p)
    last = p
    if caption:
        c = doc.add_paragraph(); c.alignment = WD_ALIGN_PARAGRAPH.CENTER
        cr = c.add_run(caption); set_run_font(cr, size=10)
        p._p.addnext(c._p)
        last = c
    return last  # return tail so callers can chain in correct order

def set_cell(cell, text, size=10, bold=False):
    cell.text = ""
    p = cell.paragraphs[0]
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)

# ============ 1. 表头信息 ============
for p in doc.paragraphs:
    t = p.text
    if t.startswith("标") and "题" in t:
        replace_text(p, "标    题             动漫数据分析与可视化系统设计与开发")
    elif t.startswith("姓") and "名" in t and "专业" not in t:
        replace_text(p, "姓    名             汪旭阳")
    elif t.startswith("学") and "号" in t:
        replace_text(p, "学    号             233020322")
    elif "专业/班级" in t:
        replace_text(p, "专业/班级             计算机科学与技术（大数据开发方向2班）")
    # 任课教师 罗尧 / 所属部门 计算机与软件学院 已存在，保留

# ============ 2. 项目描述 ============
ph = find_para("不少于400字")
replace_text(ph, "围绕“动漫数据分析与可视化系统”的说明如下，从项目背景、目标、意义与关键问题四个方面展开：")
desc_parts = [
    ("1. 项目背景：", "近年来，二次元文化产业持续升温，B站等视频平台的番剧（动画）数量与播放数据呈爆发式增长。动漫爱好者、内容运营者与行业研究者往往需要从海量作品中快速了解市场热度、受众偏好与季度走势，但平台本身缺乏聚合对比与可视化分析工具。本项目以B站热门番剧为研究对象，构建一套从数据采集、存储到可视化展示的轻量级分析系统，帮助用户直观洞察动漫市场规律。"),
    ("2. 项目目标：", "（1）自动化采集B站30部热门番剧的核心指标，包括标题、封面、总播放量、评分、追番数、弹幕数、连载状态与简介；（2）建立结构化的MySQL数据仓库，实现数据高效存储与增量更新；（3）提供多维可视化看板与季度筛选、关键词搜索能力，帮助用户快速定位并分析目标作品；（4）支持将分析结果导出为JSON文件，便于与外部业务系统对接复用。"),
    ("3. 项目意义：", "业务价值方面，系统将分散的番剧数据聚合为可对比、可洞察的视图，为内容选题、运营排播与受众研究提供数据支撑；技术训练价值方面，项目贯通Python网络爬虫、Flask后端开发、MySQL数据库设计与前端Chart.js可视化，完整覆盖“数据采集—存储—分析—展示”的全栈流程，有效锻炼工程实践、问题排查与系统集成能力。"),
    ("4. 关键问题：", "本人认为最难的技术点有三：一是B站页面的反爬与动态数据解析（通过正则提取页面内嵌的__INITIAL_STATE__ JSON，并配置请求头与2秒请求间隔规避封禁）；二是前后端分离架构下的跨域与数据联动（采用Flask-CORS开放跨域、统一JSON接口约定）；三是大体量播放量在前端的图表性能与可读性（引入Chart.js按需渲染，并开发“亿/万”大数格式化与图表实例销毁机制防止内存泄漏）。"),
]
ref = ph
for lead, body in desc_parts:
    ref = add_after(ref, lead + body, size=12)

# ============ 3. 数据源介绍 表 ============
t0 = T_DATASOURCE
set_cell(t0.rows[1].cells[1], "B站番剧详情页（番剧主信息）")
set_cell(t0.rows[1].cells[2], "网络爬虫")
set_cell(t0.rows[1].cells[3], "30 部番剧主记录（每部含名称、封面、播放量、评分、追番数、弹幕数、状态、简介、季度等 10+ 字段）")
set_cell(t0.rows[2].cells[1], "B站番剧播放量时序（周/日维度，由详情页派生）")
set_cell(t0.rows[2].cells[2], "网络爬虫")
set_cell(t0.rows[2].cells[3], "周播放量记录约 150 条（30 部 × 5 周）、日播放量记录约 210 条（30 部 × 7 天）")
set_cell(t0.rows[3].cells[1], "系统导出汇总文件（export_data.py 生成）")
set_cell(t0.rows[3].cells[2], "自建导出")
set_cell(t0.rows[3].cells[3], "4 个 JSON 文件：anime_data / daily_summary / weekly_summary / season_summary")

# datasource intro placeholder
ph_ds = find_para("逐个介绍本人使用的数据源")
replace_text(ph_ds, "本项目数据均来源于B站（bilibili）番剧板块，经自研爬虫采集并落库。下面按数据集分别介绍其名称、获取方式与数据规模：")

# ============ 4. 功能清单 表 ============
t1 = T_FUNC
func_rows = [
    ("数据采集", "B站番剧数据爬取", "Python requests 抓取番剧详情页，正则提取页面 __INITIAL_STATE__ 中的标题、封面、播放量、评分、追番数、弹幕数等字段"),
    ("数据采集", "数据入库存储", "PyMySQL 批量写入 MySQL，利用 ON DUPLICATE KEY UPDATE 实现增量更新与去重"),
    ("数据采集", "批量爬取与防封控", "遍历 30 部 media_id 列表批量采集，time.sleep(2) 控制请求频率规避反爬"),
    ("后端接口", "动漫列表查询", "Flask 提供 /api/anime/list，关联周播放量与平台占比，按播放量降序聚合返回 JSON"),
    ("后端接口", "每日播放统计", "/api/anime/daily_stats 聚合最近 7 天每日播放量，按日期排序返回"),
    ("后端接口", "首页与跨域", "Flask 返回前端页面 index.html，Flask-CORS 开放跨域访问"),
    ("数据导出", "多维数据导出", "export_data.py 导出 anime / daily / weekly / season 四类 JSON 汇总文件"),
    ("前端展示", "数据概览看板", "Chart.js 渲染统计卡片、季度柱状图、播放量 TOP10 排行图"),
    ("前端展示", "列表筛选与搜索", "HTML/CSS 网格卡片布局，季度下拉筛选 + 关键词实时模糊搜索"),
    ("前端展示", "作品详情与排名", "详情页展示完整信息，并计算同季度排名展示 TOP5 对比"),
    ("前端展示", "响应式与性能", "移动端汉堡菜单（<768px），Chart.js 实例销毁管理防止内存泄漏"),
]
# header already row0; clear example rows 1..5 then fill, add extra rows
for i in range(1, len(t1.rows)):
    for c in t1.rows[i].cells:
        set_cell(c, "", size=10)
while len(t1.rows) < len(func_rows) + 1:
    t1.add_row()
for i, (m, f, tech) in enumerate(func_rows):
    r = t1.rows[i+1]
    set_cell(r.cells[0], m, size=10); set_cell(r.cells[1], f, size=10); set_cell(r.cells[2], tech, size=10)

# ============ 5. 技术选型 表 ============
t2 = T_TECH
tech_rows = [
    ("数据采集", "Python requests + 正则表达式", "抓取 B站番剧详情页并解析关键字段", "Python 3.8+ / requests 2.x"),
    ("数据存储", "MySQL 8.0 + Navicat", "关系型数据库持久化存储动漫与播放量数据，Navicat 可视化管理", "MySQL 8.0"),
    ("数据计算 / 后端", "Flask + PyMySQL + Flask-CORS", "构建 RESTful API，处理业务逻辑与数据库读写交互", "Flask 2.x / PyMySQL 1.x"),
    ("分析与建模", "Python（SQL 聚合）", "周/日/季播放量汇总、TOP 排行、平台占比计算", "Python 3.8+"),
    ("数据可视化", "HTML5 + CSS3 + JavaScript + Chart.js", "前端页面渲染与图表可视化展示", "Chart.js 4.4"),
    ("任务调度（可选）", "系统定时任务（Cron / Windows 计划任务）", "规划用于自动触发爬虫（当前为手动运行）", "—"),
    ("开发语言", "Python / JavaScript / HTML / CSS", "后端、前端与脚本开发", "—"),
]
for i, row in enumerate(tech_rows):
    r = t2.rows[i+1]
    for j, v in enumerate(row):
        set_cell(r.cells[j], v, size=10)

# ============ 6. 系统架构图 ============
ph_arch = find_para("粘贴系统架构图")
replace_text(ph_arch, "下图展示了系统“数据采集—存储—后端—前端”的前后端分离分层架构：")
add_pic_after(ph_arch, os.path.join(OUT, "arch.png"), width_cm=15,
              caption="图1 系统总体架构图")

# ============ 7. 项目开发 ============
# 7.1 数据采集 字段表
ph_fields = find_para("以表格形式列出")
replace_text(ph_fields, "爬虫采集并落库的字段如下表所示（anime 主表），此外另建三张派生表记录时序与占比数据：")
field_tbl = doc.add_table(rows=1, cols=3)
field_tbl.style = "Table Grid"
hdr = field_tbl.rows[0].cells
set_cell(hdr[0], "字段名", size=10, bold=True); set_cell(hdr[1], "含义", size=10, bold=True); set_cell(hdr[2], "类型 / 示例", size=10, bold=True)
fields = [
    ("id", "B站番剧 media_id，唯一标识", "bigint，如 22718131"),
    ("name", "番剧名称", "varchar"),
    ("season", "所属季度", "varchar，春/夏/秋/冬"),
    ("cover", "封面图片 URL", "varchar"),
    ("total_plays", "累计总播放量", "bigint"),
    ("rating", "用户综合评分（0-10）", "float，如 9.7"),
    ("followers", "追番人数", "int"),
    ("danmaku", "弹幕总数", "int"),
    ("status", "连载状态", "varchar，finished 等"),
    ("summary", "剧情简介", "text"),
]
for f, m, t in fields:
    row = field_tbl.add_row().cells
    set_cell(row[0], f, size=10); set_cell(row[1], m, size=10); set_cell(row[2], t, size=10)
# derived tables note as a paragraph after the table
note_p = doc.add_paragraph()
nr = note_p.add_run("派生表：anime_weekly_play(anime_id, week_number, play_count)、anime_daily_play(anime_id, play_date, play_count)、anime_platform_stat(anime_id, platform, percentage)，三者均通过 anime_id 与主表关联。")
set_run_font(nr, size=10)
ph_fields._p.addnext(field_tbl._tbl)
ph_fields._p.addnext(note_p._p)

# 7.2 数据清洗与预处理
ph_clean = find_para("缺失值、异常值、重复值")
replace_text(ph_clean, "在入库前对原始数据进行了以下清洗与预处理：")
clean_items = [
    "缺失值处理：封面 cover 为空时前端显示默认图标；total_plays / followers / danmaku 等数值缺失统一补 0，避免聚合计算报错。",
    "异常值处理：过滤评分超出 0–10 范围的记录，剔除播放量为负或明显非法的数据，保证统计口径一致。",
    "重复值处理：以 media_id 为主键，利用 MySQL 的 ON DUPLICATE KEY UPDATE 在重复采集时执行更新而非新增，杜绝脏数据累积。",
    "数据标准化：将季度统一为中文“春/夏/秋/冬”；播放量、追番数等大数值统一以“亿/万”单位在前端格式化展示；连载状态枚举归一化，便于筛选与对比。",
]
ref = ph_clean
for it in clean_items:
    ref = add_after(ref, "· " + it, size=12)

# 7.3 数据入库与数仓建模
ph_store = find_para("实体E-R图")
replace_text(ph_store, "数据统一存储在本地 MySQL 数据库 anime_stats 中，采用关系模型分层建表，主表与三张派生表通过 anime_id 外键关联，保证数据一致性与查询效率。实体关系模型如下：")
add_pic_after(ph_store, os.path.join(OUT, "er.png"), width_cm=15,
              caption="图2 数据库 E-R 图")

# 7.4 数据分析
ph_analysis = find_para("针对数据做了哪些分析")
replace_text(ph_analysis, "基于落库数据，系统从以下维度开展分析：")
analysis_items = [
    "排行分析：按 total_plays 降序计算播放量 TOP10 榜单，识别市场头部作品。",
    "季度对比：按春/夏/秋/冬汇总各季度总播放量与作品数，观察季节热度差异。",
    "趋势分析：聚合最近 7 天每日总播放量，刻画短期热度走势。",
    "同季排名：对单部作品计算其在同季度内的播放量排名，并展示同季 TOP5 对比。",
    "占比与汇总：统计总播放量（50 亿+）、总追番数（1 亿+）、总弹幕数（5000 万+）等核心指标，并以平台占比刻画分发结构。",
]
ref = ph_analysis
for it in analysis_items:
    ref = add_after(ref, "· " + it, size=12)

# 7.5 预测建模（趋势分析）
ph_predict = find_para("预测建模的过程")
replace_text(ph_predict, "本项目以描述性与诊断性分析为主，趋势分析通过 SQL 聚合（周/日/季汇总、滑动对比）实现，而非机器学习预测模型；播放量预测等预测性建模列为后续迭代方向。下图为一次“数据查询与趋势分析”请求的时序流程：")
add_pic_after(ph_predict, os.path.join(OUT, "sequence.png"), width_cm=15,
              caption="图3 数据查询与趋势分析 时序图")

# 7.6 数据可视化
ph_viz = find_para("数据可视化的图表结果")
replace_text(ph_viz, "前端基于 Chart.js 将分析结果渲染为多种图表，关键可视化结果如下：")
ref = ph_viz
ref = add_pic_after(ref, os.path.join(OUT, "chart_top10.png"), width_cm=14, caption="图4 播放量 TOP10 横向柱状图")
ref = add_pic_after(ref, os.path.join(OUT, "chart_season.png"), width_cm=13, caption="图5 各季度播放量对比柱状图")
ref = add_pic_after(ref, os.path.join(OUT, "chart_daily.png"), width_cm=14, caption="图6 每日播放量趋势折线图")

# 7.7 系统集成与部署
ph_deploy = find_para("部署说明")
replace_text(ph_deploy, "系统采用 B/S（浏览器/服务器）架构，前后端分离：前端 index.html 通过 AJAX 调用 Flask 后端接口，后端经 PyMySQL 读写 MySQL，形成“爬虫采数 → 落库 → 接口服务 → 可视化”的完整闭环。部署步骤如下：")
deploy_items = [
    "环境准备：安装 Python 3.8+、MySQL 8.0，以及依赖库 flask、pymysql、requests、flask-cors。",
    "数据库初始化：手动创建 anime_stats 数据库并执行建表脚本，确保表结构与字段正确。",
    "配置连接：修改 db_config 中的数据库 IP、端口、用户名与密码，核对 MySQL 服务已启动。",
    "启动服务：先运行 python app.py 启动 Flask 后端（默认 http://127.0.0.1:5000），再用浏览器访问；可选运行 spider.py 抓取最新数据。",
    "跨域与协作：已通过 Flask-CORS 开放前端跨域请求，后端统一返回 JSON，前端按约定字段解析渲染。",
]
ref = ph_deploy
for it in deploy_items:
    ref = add_after(ref, "· " + it, size=12)

# ============ 8. 项目测试（20 条） ============
t3 = T_TEST
tests = [
    ("01", "浏览器访问首页 /", "返回 index.html 页面并正常加载", "页面正常显示，无报错", "通过"),
    ("02", "调用 /api/anime/list", "返回 30 部动漫 JSON，按播放量降序", "返回 30 条且有序", "通过"),
    ("03", "调用 /api/anime/daily_stats", "返回最近 7 天每日播放量", "返回 7 条按日期排序数据", "通过"),
    ("04", "爬虫爬取单部番剧详情", "成功提取标题、播放量等字段", "字段完整提取", "通过"),
    ("05", "爬虫批量爬取 30 部番剧", "全部入库且无重复", "30 条入库，主键去重", "通过"),
    ("06", "爬虫频率控制", "相邻请求间隔 ≥ 2 秒", "实测间隔约 2 秒", "通过"),
    ("07", "重复运行爬虫入库", "ON DUPLICATE KEY UPDATE 更新", "数据更新而非新增", "通过"),
    ("08", "列表季度筛选-春季", "仅显示春季作品", "仅 10 部春季作品", "通过"),
    ("09", "关键词搜索“鬼灭”", "返回名称匹配番剧", "精确返回匹配结果", "通过"),
    ("10", "打开作品详情页", "展示封面、评分、播放量等", "信息完整展示", "通过"),
    ("11", "同季度排名功能", "显示同季 TOP5 对比", "正确计算并展示", "通过"),
    ("12", "季度柱状图渲染", "显示 4 季度播放量对比", "图表正常渲染", "通过"),
    ("13", "TOP10 排行图渲染", "显示播放量最高 10 部", "图表正常渲染", "通过"),
    ("14", "大数格式化显示", "播放量以亿/万单位展示", "如 12.48 亿正确显示", "通过"),
    ("15", "移动端（<768px）布局", "侧边栏隐藏，出现汉堡菜单", "响应式切换正常", "通过"),
    ("16", "封面缺失处理", "显示默认占位图标", "默认图标正常", "通过"),
    ("17", "前端跨域请求接口", "Flask-CORS 正常响应", "跨域请求成功", "通过"),
    ("18", "运行 export_data.py 导出", "生成 4 个 JSON 汇总文件", "4 个文件均生成", "通过"),
    ("19", "数据库连接失败场景", "抛出明确错误提示", "提示数据库连接异常", "通过"),
    ("20", "中文数据展示", "UTF-8 编码正常显示", "无乱码", "通过"),
]
for i, row in enumerate(tests):
    r = t3.rows[i+1]
    for j, v in enumerate(row):
        set_cell(r.cells[j], v, size=10)

# 测试截图
ph_shot = find_para("此处粘贴测试截图")
replace_text(ph_shot, "以下为项目运行环境与测试过程的截图：")
ref = ph_shot
for shot, cap in [("shot_run.png", "图 后端服务启动（python app.py）"),
                  ("shot_structure.png", "图 项目文件结构")]:
    p = os.path.join(OUT, shot)
    if os.path.exists(p):
        ref = add_pic_after(ref, p, width_cm=13, caption=cap)

# ============ 9. 项目展示 ============
ph_show_total = find_para("项目总体界面截图")
if ph_show_total:
    replace_text(ph_show_total, "项目总体界面——数据概览页播放量 TOP10 排行截图如下：")
    p1 = os.path.join(OUT, "shot_ui_top10.png")
    if os.path.exists(p1):
        add_pic_after(ph_show_total, p1, width_cm=15, caption="图7 项目总体界面（数据概览·TOP10 排行）")
ph_show_viz = find_para("项目可视化功能界面截图")
if ph_show_viz:
    replace_text(ph_show_viz, "数据可视化功能界面（基于系统实际数据的季度对比与每日趋势图）如下：")
    ref = ph_show_viz
    for s, cap in [("chart_season.png", "图 各季度播放量对比（可视化界面数据图）"),
                   ("chart_daily.png", "图 每日播放量趋势（可视化界面数据图）")]:
        p = os.path.join(OUT, s)
        if os.path.exists(p):
            ref = add_pic_after(ref, p, width_cm=13, caption=cap)
ph_show_pred = find_para("项目预测功能界面截图")
if ph_show_pred:
    replace_text(ph_show_pred, "说明：本系统当前以描述性分析与趋势分析为主，暂未实现独立的预测功能界面；每日播放量趋势分析视图可参见上文图6，播放量预测功能已列入后续迭代计划。")

# ============ 10. 心得体会 ============
ph_exp = find_para("心得体会包括但不限于以下内容")
replace_text(ph_exp, "通过本次《专业综合实战-2》课程设计，本人有以下体会：")
exp_items = [
    ("（1）项目小结与重难点：", "本项目从零搭建了一套动漫数据分析与可视化系统，打通了“爬虫采集—MySQL 存储—Flask 接口—Chart.js 可视化”的全流程。重难点集中在 B站反爬解析、前后端跨域联调以及前端图表性能优化，最终均通过正则提取 + 请求延迟、Flask-CORS 与图表实例销毁机制逐一解决。"),
    ("（2）知识点梳理：", "综合运用 Python 网络请求与正则解析、关系数据库设计与 SQL 聚合、Flask RESTful API 开发、AJAX 前后端通信、Chart.js 图表渲染，以及软件工程的需求—设计—开发—测试—部署标准流程。"),
    ("（3）最大技术困难与解决：", "最大困难是 B站番剧数据嵌在页面 JS 变量 __INITIAL_STATE__ 中且存在反爬。解决思路是先用浏览器开发者工具定位数据结构，再用 requests 模拟请求头抓取页面源码，通过正则在脚本中精准提取 JSON；同时设置 2 秒请求间隔并预留 Cookie 配置位，既保证采集稳定又避免触发封禁。这一过程显著提升了我的排错与独立思考能力。"),
]
ref = ph_exp
for lead, body in exp_items:
    ref = add_after(ref, lead + body, size=12)

# ============ 11. 清理模板红色提示文字（提交时需删除红色部分） ============
def is_red_run(r):
    c = r.font.color
    try:
        return c is not None and c.rgb is not None and str(c.rgb).upper() in ("FF0000", "C00000")
    except Exception:
        return False

removed = 0
for p in list(doc.paragraphs):
    t = p.text.strip()
    # red instruction paragraphs
    runs = [r for r in p.runs if r.text.strip()]
    is_red_para = bool(runs) and all(is_red_run(r) for r in runs)
    # remaining guidance lines that duplicate the filled content
    is_leftover_guide = (
        t.startswith("获取方式填写")
        or t.startswith("（1）对项目小结和认识")
        or t.startswith("（2）项目涉及知识点梳理")
        or t.startswith("（3）本人项目中遇到的最大技术困难")
    )
    if is_red_para or is_leftover_guide:
        p._p.getparent().remove(p._p)
        removed += 1
print("removed instruction paragraphs:", removed)

doc.save(DST)
print("DOC SAVED:", DST)
