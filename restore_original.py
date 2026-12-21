content = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>动漫播放量统计看板</title>
    <script src="https://cdn.jsdelivr.net/npm/chart.js@4.4.7/dist/chart.umd.min.js"></script>
    <style>
        :root {
            --sidebar-bg: #1a1c2b;
            --sidebar-width: 240px;
            --primary: #e8536c;
            --primary-light: #ff7b8a;
            --primary-dark: #c0394f;
            --accent: #6c5ce7;
            --accent-light: #8b7cf0;
            --bg: #f0f2f7;
            --card-bg: #ffffff;
            --text: #2d3436;
            --text-secondary: #636e72;
            --text-light: #999;
            --border: #e8ecf1;
            --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.06);
            --shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
            --shadow-lg: 0 12px 40px rgba(0, 0, 0, 0.12);
            --radius-sm: 8px;
            --radius: 14px;
            --radius-lg: 20px;
            --transition: 0.25s cubic-bezier(0.4, 0, 0.2, 1);
            --font: 'Segoe UI', 'PingFang SC', 'Microsoft YaHei', 'Helvetica Neue', sans-serif;
        }

        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: var(--font);
            background: var(--bg);
            color: var(--text);
            display: flex;
            min-height: 100vh;
            -webkit-font-smoothing: antialiased;
            -moz-osx-font-smoothing: grayscale;
            overflow-x: hidden;
        }

        /* ========== SIDEBAR ========== */
        .sidebar {
            width: var(--sidebar-width);
            background: var(--sidebar-bg);
            color: #c9cdd4;
            display: flex;
            flex-direction: column;
            position: fixed;
            top: 0;
            left: 0;
            height: 100vh;
            z-index: 100;
            box-shadow: 4px 0 30px rgba(0, 0, 0, 0.25);
            transition: transform var(--transition);
        }

        .sidebar.collapsed {
            transform: translateX(-100%);
        }

        .sidebar-logo {
            padding: 28px 24px;
            border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        }

        .sidebar-logo h1 {
            font-size: 20px;
            font-weight: 700;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
        }

        .sidebar-nav {
            flex: 1;
            padding: 20px 12px;
        }

        .nav-item {
            display: flex;
            align-items: center;
            padding: 12px 16px;
            margin-bottom: 4px;
            border-radius: 10px;
            cursor: pointer;
            transition: all var(--transition);
            position: relative;
            user-select: none;
        }

        .nav-item:hover {
            background: rgba(255, 255, 255, 0.06);
            color: #d0d5e0;
        }

        .nav-item.active {
            background: linear-gradient(135deg, rgba(232, 83, 108, 0.25), rgba(108, 92, 231, 0.2));
            color: #fff;
            font-weight: 600;
            box-shadow: 0 0 0 1px rgba(232, 83, 108, 0.35);
        }

        .nav-item.active::before {
            content: '';
            position: absolute;
            left: -6px;
            top: 50%;
            transform: translateY(-50%);
            width: 3px;
            height: 20px;
            background: linear-gradient(180deg, var(--primary), var(--accent));
            border-radius: 0 3px 3px 0;
        }

        .nav-item svg {
            width: 20px;
            height: 20px;
            margin-right: 12px;
            opacity: 0.8;
        }

        /* ========== MAIN CONTENT ========== */
        .main-content {
            flex: 1;
            margin-left: var(--sidebar-width);
            min-height: 100vh;
        }

        /* ========== HEADER ========== */
        .header {
            background: var(--card-bg);
            padding: 20px 30px;
            box-shadow: var(--shadow-sm);
            display: flex;
            align-items: center;
            justify-content: space-between;
        }

        .header-left h2 {
            font-size: 18px;
            color: var(--text);
        }

        .header-left p {
            font-size: 13px;
            color: var(--text-secondary);
            margin-top: 4px;
        }

        .header-right {
            display: flex;
            align-items: center;
            gap: 16px;
        }

        .search-box {
            position: relative;
        }

        .search-box input {
            width: 240px;
            padding: 10px 16px 10px 42px;
            border: 1px solid var(--border);
            border-radius: 25px;
            font-size: 13px;
            background: #f8f9fc;
            transition: all var(--transition);
            outline: none;
        }

        .search-box input:focus {
            border-color: var(--accent);
            box-shadow: 0 0 0 3px rgba(108, 92, 231, 0.1);
            background: #fff;
        }

        .search-box svg {
            position: absolute;
            left: 14px;
            top: 50%;
            transform: translateY(-50%);
            width: 16px;
            height: 16px;
            color: #999;
        }

        .header-avatar {
            width: 42px;
            height: 42px;
            border-radius: 50%;
            background: linear-gradient(135deg, var(--primary), var(--accent));
            display: flex;
            align-items: center;
            justify-content: center;
            color: #fff;
            font-weight: 600;
            cursor: pointer;
            box-shadow: 0 4px 12px rgba(232, 83, 108, 0.3);
        }

        /* ========== PAGE CONTENT ========== */
        .page-content {
            padding: 24px 30px;
        }

        .page {
            display: none;
        }

        .page.active {
            display: block;
        }

        /* ========== STAT CARDS ========== */
        .stat-cards {
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin-bottom: 24px;
        }

        .stat-card {
            background: var(--card-bg);
            border-radius: var(--radius);
            padding: 24px;
            box-shadow: var(--shadow-sm);
            transition: all var(--transition);
        }

        .stat-card:hover {
            transform: translateY(-2px);
            box-shadow: var(--shadow);
        }

        .card-icon {
            width: 48px;
            height: 48px;
            border-radius: 14px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 22px;
            margin-bottom: 16px;
        }

        .card-icon.blue {
            background: linear-gradient(135deg, #667eea, #764ba2);
        }

        .card-icon.pink {
            background: linear-gradient(135deg, #f093fb, #f5576c);
        }

        .card-icon.green {
            background: linear-gradient(135deg, #11998e, #38ef7d);
        }

        .card-icon.purple {
            background: linear-gradient(135deg, #4facfe, #00f2fe);
        }

        .card-value {
            font-size: 28px;
            font-weight: 700;
            color: var(--text);
            margin-bottom: 4px;
        }

        .card-label {
            font-size: 13px;
            color: var(--text-secondary);
            margin-bottom: 8px;
        }

        .card-change {
            font-size: 12px;
            color: var(--text-light);
        }

        .card-change.up {
            color: #00c896;
        }

        .card-change.down {
            color: #e8536c;
        }

        /* ========== CHARTS ROW ========== */
        .charts-row {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 20px;
            margin-bottom: 24px;
        }

        .chart-card {
            background: var(--card-bg);
            border-radius: var(--radius);
            padding: 24px;
            box-shadow: var(--shadow-sm);
        }

        .chart-card h3 {
            font-size: 15px;
            color: var(--text);
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 8px;
        }

        .chart-card h3 .dot {
            width: 8px;
            height: 8px;
            border-radius: 50%;
        }

        .chart-wrap {
            height: 280px;
        }

        /* ========== ANIME LIST ========== */
        .anime-list-section {
            background: var(--card-bg);
            border-radius: var(--radius);
            padding: 24px;
            box-shadow: var(--shadow-sm);
        }

        .section-header {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 20px;
        }

        .section-header h3 {
            font-size: 16px;
            color: var(--text);
        }

        .filter-select {
            padding: 8px 16px;
            border: 1px solid var(--border);
            border-radius: 8px;
            font-size: 13px;
            background: #fff;
            cursor: pointer;
            outline: none;
            transition: border-color var(--transition);
        }

        .filter-select:focus {
            border-color: var(--accent);
        }

        .anime-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
            gap: 16px;
        }

        .anime-card {
            background: #f8f9fc;
            border-radius: var(--radius-sm);
            overflow: hidden;
            cursor: pointer;
            transition: all var(--transition);
            border: 2px solid transparent;
        }

        .anime-card:hover {
            transform: translateY(-4px);
            box-shadow: var(--shadow);
            border-color: var(--accent);
        }

        .card-cover {
            height: 160px;
            background-size: cover;
            background-position: center;
            position: relative;
        }

        .card-cover::after {
            content: '';
            position: absolute;
            bottom: 0;
            left: 0;
            right: 0;
            height: 40px;
            background: linear-gradient(transparent, rgba(0, 0, 0, 0.6));
        }

        .card-content {
            padding: 16px;
        }

        .card-content h4 {
            font-size: 14px;
            color: var(--text);
            margin-bottom: 8px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }

        .card-meta {
            display: flex;
            align-items: center;
            gap: 8px;
            margin-bottom: 10px;
        }

        .tag {
            padding: 2px 8px;
            border-radius: 4px;
            font-size: 11px;
            font-weight: 500;
        }

        .tag.airing {
            background: rgba(0, 200, 150, 0.15);
            color: #00c896;
        }

        .tag.finished {
            background: rgba(108, 92, 231, 0.15);
            color: #6c5ce7;
        }

        .tag.upcoming {
            background: rgba(255, 193, 7, 0.15);
            color: #ffc107;
        }

        .season {
            font-size: 12px;
            color: var(--text-light);
        }

        .card-stats {
            display: flex;
            gap: 12px;
            font-size: 12px;
            color: var(--text-secondary);
        }

        /* ========== DETAIL PAGE ========== */
        .detail-page {
            max-width: 900px;
            margin: 0 auto;
        }

        .detail-header {
            display: flex;
            gap: 24px;
            background: var(--card-bg);
            border-radius: var(--radius);
            padding: 24px;
            box-shadow: var(--shadow-sm);
            margin-bottom: 24px;
        }

        .detail-cover {
            width: 180px;
            height: 250px;
            border-radius: var(--radius-sm);
            background-size: cover;
            background-position: center;
            flex-shrink: 0;
        }

        .detail-info {
            flex: 1;
        }

        .detail-info h2 {
            font-size: 24px;
            color: var(--text);
            margin-bottom: 12px;
        }

        .detail-meta {
            display: flex;
            gap: 12px;
            margin-bottom: 16px;
        }

        .detail-meta span {
            padding: 4px 12px;
            border-radius: 20px;
            font-size: 12px;
        }

        .detail-meta span:first-child {
            background: rgba(108, 92, 231, 0.15);
            color: #6c5ce7;
        }

        .detail-meta span:last-child {
            background: rgba(0, 200, 150, 0.15);
            color: #00c896;
        }

        .detail-stats {
            display: flex;
            gap: 24px;
            flex-wrap: wrap;
        }

        .detail-stat-item {
            text-align: center;
        }

        .detail-stat-item .value {
            font-size: 20px;
            font-weight: 700;
            color: var(--text);
        }

        .detail-stat-item .label {
            font-size: 12px;
            color: var(--text-secondary);
            margin-top: 4px;
        }

        .detail-actions {
            margin-top: 20px;
            display: flex;
            gap: 12px;
        }

        .btn {
            padding: 10px 24px;
            border-radius: 25px;
            font-size: 13px;
            font-weight: 500;
            cursor: pointer;
            border: none;
            transition: all var(--transition);
        }

        .btn-primary {
            background: linear-gradient(135deg, var(--primary), var(--primary-dark));
            color: #fff;
            box-shadow: 0 4px 12px rgba(232, 83, 108, 0.35);
        }

        .btn-primary:hover {
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(232, 83, 108, 0.45);
        }

        .btn-secondary {
            background: #f0f2f7;
            color: var(--text);
        }

        .btn-secondary:hover {
            background: #e8ecf1;
        }

        .detail-chart {
            background: var(--card-bg);
            border-radius: var(--radius);
            padding: 24px;
            box-shadow: var(--shadow-sm);
            margin-bottom: 24px;
        }

        /* ========== COMPARE PAGE ========== */
        .compare-page {
            max-width: 1000px;
            margin: 0 auto;
        }

        .compare-list {
            background: var(--card-bg);
            border-radius: var(--radius);
            padding: 24px;
            box-shadow: var(--shadow-sm);
            margin-bottom: 24px;
        }

        .compare-item {
            display: flex;
            align-items: center;
            gap: 12px;
            padding: 12px;
            background: #f8f9fc;
            border-radius: var(--radius-sm);
            margin-bottom: 8px;
        }

        .compare-item:last-child {
            margin-bottom: 0;
        }

        .compare-item span {
            flex: 1;
            font-size: 14px;
            color: var(--text);
        }

        .remove-btn {
            width: 28px;
            height: 28px;
            border-radius: 50%;
            border: none;
            background: #fff;
            color: #999;
            font-size: 18px;
            cursor: pointer;
            transition: all var(--transition);
        }

        .remove-btn:hover {
            background: #e8536c;
            color: #fff;
        }

        .compare-chart {
            background: var(--card-bg);
            border-radius: var(--radius);
            padding: 24px;
            box-shadow: var(--shadow-sm);
        }

        /* ========== ABOUT PAGE ========== */
        .about-page {
            max-width: 600px;
            margin: 0 auto;
        }

        .about-card {
            background: var(--card-bg);
            border-radius: var(--radius);
            padding: 32px;
            box-shadow: var(--shadow-sm);
        }

        .about-card h2 {
            font-size: 20px;
            color: var(--text);
            margin-bottom: 16px;
        }

        .about-card p {
            font-size: 14px;
            line-height: 1.8;
            color: var(--text-secondary);
        }

        /* ========== MOBILE MENU ========== */
        .mobile-menu-btn {
            display: none;
            position: fixed;
            top: 16px;
            left: 16px;
            width: 44px;
            height: 44px;
            border-radius: 12px;
            background: var(--card-bg);
            border: none;
            box-shadow: var(--shadow);
            font-size: 18px;
            cursor: pointer;
            z-index: 101;
        }

        .overlay {
            display: none;
            position: fixed;
            top: 0;
            left: 0;
            width: 100%;
            height: 100%;
            background: rgba(0, 0, 0, 0.5);
            z-index: 99;
        }

        /* ========== RESPONSIVE ========== */
        @media (max-width: 1200px) {
            .stat-cards {
                grid-template-columns: repeat(2, 1fr);
            }
        }

        @media (max-width: 768px) {
            .sidebar {
                transform: translateX(-100%);
            }

            .sidebar.collapsed {
                transform: translateX(0);
            }

            .main-content {
                margin-left: 0;
            }

            .mobile-menu-btn,
            .overlay {
                display: block;
            }

            .overlay.active {
                display: block;
            }

            .stat-cards {
                grid-template-columns: 1fr;
            }

            .charts-row {
                grid-template-columns: 1fr;
            }

            .detail-header {
                flex-direction: column;
            }

            .detail-cover {
                width: 100%;
                height: 200px;
            }

            .search-box input {
                width: 180px;
            }
        }
    </style>
</head>
<body>
    <!-- 移动端菜单按钮 -->
    <button class="mobile-menu-btn" onclick="toggleSidebar()" aria-label="菜单">☰</button>
    <div class="overlay" id="overlay" onclick="toggleSidebar()"></div>

    <!-- ==================== 侧边栏 ==================== -->
    <aside class="sidebar" id="sidebar">
        <div class="sidebar-logo">
            <h1>📊 动漫统计</h1>
        </div>
        <nav class="sidebar-nav">
            <div class="nav-item active" data-page="page-dashboard">
                <span>📈</span> 数据概览
            </div>
            <div class="nav-item" data-page="page-list">
                <span>🎬</span> 动漫列表
            </div>
            <div class="nav-item" data-page="page-detail">
                <span>🔍</span> 作品详情
            </div>
            <div class="nav-item" data-page="page-compare">
                <span>⚡</span> 趋势对比
            </div>
            <div class="nav-item" data-page="page-about">
                <span>ℹ️</span> 关于项目
            </div>
        </nav>
    </aside>

    <!-- ==================== 主内容区 ==================== -->
    <main class="main-content">
        <header class="header">
            <div class="header-left">
                <h2 id="pageTitle">数据概览</h2>
                <p id="pageSubtitle">实时监控动漫播放数据</p>
            </div>
            <div class="header-right">
                <div class="search-box">
                    <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                        <circle cx="11" cy="11" r="8"/>
                        <path d="m21 21-4.35-4.35"/>
                    </svg>
                    <input type="text" id="searchInput" placeholder="搜索动漫...">
                </div>
                <div class="header-avatar">A</div>
            </div>
        </header>

        <div class="page-content">
            <!-- ===== 页面：数据概览 Dashboard ===== -->
            <div class="page active" id="page-dashboard">
                <!-- 统计卡片 -->
                <div class="stat-cards">
                    <div class="stat-card">
                        <div class="card-icon blue">🎬</div>
                        <div class="card-value" id="totalPlays">--</div>
                        <div class="card-label">总播放量</div>
                        <div class="card-change up" id="totalPlaysChange">↑ 收录作品</div>
                    </div>
                    <div class="stat-card">
                        <div class="card-icon pink">🔥</div>
                        <div class="card-value" id="weekPlays">--</div>
                        <div class="card-label">本周播放量</div>
                        <div class="card-change up" id="weekPlaysChange">基于播出中作品估算</div>
                    </div>
                    <div class="stat-card">
                        <div class="card-icon green">📡</div>
                        <div class="card-value" id="airingCount">--</div>
                        <div class="card-label">当前播出中</div>
                        <div class="card-change" id="airingCountChange" style="color:#636e72;">--</div>
                    </div>
                    <div class="stat-card">
                        <div class="card-icon purple">⭐</div>
                        <div class="card-value" id="avgRating">--</div>
                        <div class="card-label">平均评分</div>
                        <div class="card-change up" id="avgRatingChange">↑ 社区评分</div>
                    </div>
                </div>

                <div class="charts-row">
                    <div class="chart-card">
                        <h3><span class="dot" style="background:#fb7299;"></span> 季度播放量排行</h3>
                        <div class="chart-wrap"><canvas id="chartGenre"></canvas></div>
                    </div>
                    <div class="chart-card">
                        <h3><span class="dot" style="background:#6c5ce7;"></span> 本周每日播放趋势</h3>
                        <div class="chart-wrap"><canvas id="chartWeekly"></canvas></div>
                    </div>
                </div>
            </div>

            <!-- ===== 页面：动漫列表 List ===== -->
            <div class="page" id="page-list">
                <div class="anime-list-section">
                    <div class="section-header">
                        <h3>🎬 动漫列表</h3>
                        <select class="filter-select" id="seasonFilter">
                            <option value="all">全部季度</option>
                        </select>
                    </div>
                    <div class="anime-list" id="animeList">
                        <p style="text-align:center;color:#999;padding:40px;">加载中...</p>
                    </div>
                </div>
            </div>

            <!-- ===== 页面：作品详情 Detail ===== -->
            <div class="page" id="page-detail">
                <div class="detail-page">
                    <div class="detail-header">
                        <div class="detail-cover" id="detailCover" style="background-image:url('')"></div>
                        <div class="detail-info">
                            <h2 id="detailTitle">请选择一部动漫</h2>
                            <div class="detail-meta">
                                <span id="detailSeason">--</span>
                                <span id="detailStatus">--</span>
                            </div>
                            <div class="detail-stats">
                                <div class="detail-stat-item">
                                    <div class="value" id="detailRating">--</div>
                                    <div class="label">评分</div>
                                </div>
                                <div class="detail-stat-item">
                                    <div class="value" id="detailTotal">--</div>
                                    <div class="label">总播放量</div>
                                </div>
                                <div class="detail-stat-item">
                                    <div class="value" id="detailFollowers">--</div>
                                    <div class="label">追番数</div>
                                </div>
                                <div class="detail-stat-item">
                                    <div class="value" id="detailDanmaku">--</div>
                                    <div class="label">弹幕数</div>
                                </div>
                            </div>
                            <div class="detail-actions">
                                <button class="btn btn-primary" id="btnAddCompare">+ 加入对比</button>
                                <button class="btn btn-secondary" onclick="document.getElementById('page-list').classList.add('active'); document.getElementById('page-detail').classList.remove('active');">返回列表</button>
                            </div>
                        </div>
                    </div>
                    
                    <div class="detail-chart">
                        <h3><span class="dot"></span> 每周播放量趋势</h3>
                        <div class="chart-wrap" style="height:350px;"><canvas id="chartDetail"></canvas></div>
                    </div>
                    
                    <div class="chart-card">
                        <h3>📝 同类排名对比</h3>
                        <div id="detailRankCompare" style="font-size:13px;color:var(--text-secondary);padding:10px 0;"></div>
                    </div>
                </div>
            </div>

            <!-- ===== 页面：趋势对比 Compare ===== -->
            <div class="page" id="page-compare">
                <div class="compare-page">
                    <div class="compare-list">
                        <h3 style="margin-bottom:16px;">📊 对比列表</h3>
                        <div id="compareList">
                            <p style="color:#999;text-align:center;padding:40px;">暂无对比作品</p>
                        </div>
                        <button class="btn btn-primary" id="btnStartCompare" style="display:none;margin-top:16px;width:100%;">开始对比</button>
                        <button class="btn btn-secondary" style="margin-top:8px;width:100%;" onclick="document.getElementById('page-dashboard').classList.add('active'); document.getElementById('page-compare').classList.remove('active');">返回概览</button>
                    </div>
                    
                    <div class="compare-chart">
                        <h3><span class="dot" style="background:#00c896;"></span> 播放量趋势对比</h3>
                        <div class="chart-wrap" style="height:350px;"><canvas id="chartCompare"></canvas></div>
                    </div>
                </div>
            </div>

            <!-- ===== 页面：关于项目 About ===== -->
            <div class="page" id="page-about">
                <div class="about-page">
                    <div class="about-card">
                        <h2>ℹ️ 关于项目</h2>
                        <p>
                            这是一个动漫播放量统计看板，展示B站热门动漫的播放数据和趋势分析。
                            <br><br>✅ <strong>功能包括：</strong>
                            <br>· 数据概览仪表盘，含统计卡片与图表
                            <br>· 完整动漫列表，支持搜索与季度筛选
                            <br>· 点击动漫查看详细播放趋势
                            <br>· 多动漫趋势对比分析
                        </p>
                        <p style="font-size:12px;color:#999;margin-top:16px;">
                            ⚠️ 数据来源于 Bilibili 公开 API，定期更新。<br>
                            当前版本 v2.0 · 数据实时性取决于爬虫运行频率
                        </p>
                    </div>
                </div>
            </div>
        </div>
    </main>

    <script>
        // ==================== 全局变量 ====================
        let animeData = [];
        let currentDetailAnime = null;
        let selectedCompareIds = new Set();
        let allCharts = {};

        // ==================== 数据加载 ====================
        function loadData() {
            fetch('http://127.0.0.1:5000/api/anime/list')
                .then(response => response.json())
                .then(data => {
                    animeData = data.map(item => ({
                        id: item.id,
                        name: item.name,
                        season: item.season,
                        cover: item.cover || `https://neeko-copilot.bytedance.net/api/text_to_image?prompt=anime%20cover%20art%20${encodeURIComponent(item.name)}&image_size=square`,
                        status: item.status || 'upcoming',
                        rating: item.rating || null,
                        followers: item.followers || 0,
                        danmaku: item.danmaku || 0,
                        weeklyPlays: item.weeklyPlays || [],
                        totalPlays: item.totalPlays || item.total_plays || 0,
                        rank: item.sort_rank || 0
                    }));
                    animeData.forEach((a, idx) => {
                        a.sort_rank = idx + 1;
                    });
                    renderDashboard();
                    renderAnimeList();
                    initSeasonFilter();
                })
                .catch(err => {
                    console.error('数据加载失败:', err);
                });
        }

        // ==================== 数字格式化 ====================
        function formatNumber(num) {
            if (num >= 100000000) {
                return (num / 100000000).toFixed(2) + '亿';
            } else if (num >= 10000) {
                return (num / 10000).toFixed(1) + '万';
            }
            return num.toLocaleString();
        }

        function formatCompact(num) {
            if (num >= 100000000) {
                return (num / 100000000).toFixed(1) + '亿';
            } else if (num >= 10000) {
                return (num / 10000).toFixed(0) + '万';
            }
            return num.toLocaleString();
        }

        // ==================== 图表销毁 ====================
        function destroyChart(key) {
            if (allCharts[key]) {
                allCharts[key].destroy();
                delete allCharts[key];
            }
        }

        function destroyAllCharts() {
            Object.keys(allCharts).forEach(key => {
                if (allCharts[key]) {
                    allCharts[key].destroy();
                }
            });
            allCharts = {};
        }

        // ==================== 获取每日播放量数据 ====================
        function fetchDailyData() {
            fetch('http://127.0.0.1:5000/api/anime/daily_stats')
                .then(response => response.json())
                .then(data => {
                    const days = data.map(item => item.date);
                    const dailyTotals = data.map(item => item.plays);
                    
                    const ctx2 = document.getElementById('chartWeekly').getContext('2d');
                    destroyChart('weekly');
                    allCharts['weekly'] = new Chart(ctx2, {
                        type: 'line',
                        data: {
                            labels: days,
                            datasets: [{
                                label: '日播放量',
                                data: dailyTotals,
                                borderColor: '#6c5ce7',
                                backgroundColor: 'rgba(108,92,231,0.08)',
                                fill: true,
                                tension: 0.4,
                                pointRadius: 5,
                                pointBackgroundColor: '#6c5ce7',
                                pointBorderColor: '#fff',
                                pointBorderWidth: 2,
                                borderWidth: 3,
                            }]
                        },
                        options: {
                            responsive: true,
                            maintainAspectRatio: false,
                            plugins: { legend: { display: false }, tooltip: { callbacks: { label: ctx => '播放量: ' + formatCompact(ctx.raw) } } },
                            scales: {
                                y: { ticks: { callback: v => formatNumber(v), font: { size: 11 } }, grid: { color: '#f0f0f5' } },
                                x: { grid: { display: false } }
                            }
                        }
                    });
                })
                .catch(error => {
                    console.error('获取每日数据失败:', error);
                    renderDailyChartFallback();
                });
        }

        function renderDailyChartFallback() {
            const today = new Date();
            const days = [];
            for (let i = 6; i >= 0; i--) {
                const d = new Date(today);
                d.setDate(d.getDate() - i);
                days.push(`${d.getMonth() + 1}月${d.getDate()}日`);
            }
            
            const dailyTotals = [28500, 27200, 31000, 33800, 29500, 31200, 34800];
            
            const ctx2 = document.getElementById('chartWeekly').getContext('2d');
            destroyChart('weekly');
            allCharts['weekly'] = new Chart(ctx2, {
                type: 'line',
                data: {
                    labels: days,
                    datasets: [{
                        label: '日播放量',
                        data: dailyTotals,
                        borderColor: '#6c5ce7',
                        backgroundColor: 'rgba(108,92,231,0.08)',
                        fill: true,
                        tension: 0.4,
                        pointRadius: 5,
                        pointBackgroundColor: '#6c5ce7',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2,
                        borderWidth: 3,
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false }, tooltip: { callbacks: { label: ctx => '播放量: ' + formatCompact(ctx.raw) } } },
                    scales: {
                        y: { ticks: { callback: v => formatNumber(v), font: { size: 11 } }, grid: { color: '#f0f0f5' } },
                        x: { grid: { display: false } }
                    }
                }
            });
        }

        // ==================== Dashboard 渲染 ====================
        function renderDashboard() {
            destroyAllCharts();
            const allAnime = animeData.length;
            const airedAnime = animeData.filter(a => a.status !== 'upcoming');
            const finishedAnime = animeData.filter(a => a.status === 'finished');
            const airingAnime = animeData.filter(a => a.status === 'airing');
            const upcomingAnime = animeData.filter(a => a.status === 'upcoming');
            
            const totalPlays = airedAnime.reduce((sum, a) => sum + a.totalPlays, 0);
            
            const weekPlays = airingAnime.reduce((sum, a) => {
                const wp = a.weeklyPlays;
                if (wp.length >= 2) {
                    return sum + (wp[wp.length - 1] - wp[wp.length - 2]);
                } else if (wp.length === 1) {
                    return sum + Math.floor(wp[0] / 6);
                }
                return sum;
            }, 0);
            
            const lastWeekPlays = airingAnime.reduce((sum, a) => {
                const wp = a.weeklyPlays;
                if (wp.length >= 3) {
                    return sum + (wp[wp.length - 2] - wp[wp.length - 3]);
                } else if (wp.length === 2) {
                    return sum + (wp[1] - wp[0]);
                } else if (wp.length === 1) {
                    return sum + Math.floor(wp[0] / 6);
                }
                return sum;
            }, 0);
            
            const weekGrowth = lastWeekPlays > 0 ? ((weekPlays - lastWeekPlays) / lastWeekPlays * 100).toFixed(1) : 0;
            
            const airingCount = airingAnime.length;
            const finishedCount = finishedAnime.length;
            
            const ratedAnime = airedAnime.filter(a => a.rating !== null);
            const avgRating = ratedAnime.length > 0 ? (ratedAnime.reduce((s, a) => s + a.rating, 0) / ratedAnime.length).toFixed(1) : '--';
            
            const highRatedCount = ratedAnime.filter(a => a.rating >= 9.5).length;
            const excellentRate = ratedAnime.length > 0 ? ((highRatedCount / ratedAnime.length) * 100).toFixed(0) : 0;

            document.getElementById('totalPlays').textContent = formatNumber(totalPlays);
            document.getElementById('totalPlaysChange').textContent = `📈 共 ${airedAnime.length} 部作品`;
            
            document.getElementById('weekPlays').textContent = formatNumber(weekPlays);
            if (weekGrowth !== 0) {
                const growthText = weekGrowth > 0 ? `↑ ${weekGrowth}%` : `↓ ${Math.abs(weekGrowth)}%`;
                document.getElementById('weekPlaysChange').textContent = growthText + ' 较上周';
                document.getElementById('weekPlaysChange').className = 'card-change ' + (weekGrowth > 0 ? 'up' : 'down');
            }
            
            document.getElementById('airingCount').textContent = airingCount + ' 部';
            document.getElementById('airingCountChange').textContent = `${finishedCount} 部已完结 / ${upcomingAnime.length} 部待开播`;
            
            document.getElementById('avgRating').textContent = avgRating;
            document.getElementById('avgRatingChange').textContent = `🏆 ${excellentRate}% 作品评分 ≥9.5`;

            const genreStats = {};
            airedAnime.forEach(a => {
                const season = a.season;
                if (!genreStats[season]) {
                    genreStats[season] = 0;
                }
                genreStats[season] += a.totalPlays;
            });
            
            const sortedGenres = Object.entries(genreStats).sort((a, b) => b[1] - a[1]).slice(0, 8);
            const genreLabels = sortedGenres.map(g => g[0]);
            const genreData = sortedGenres.map(g => g[1]);

            const ctx1 = document.getElementById('chartGenre').getContext('2d');
            destroyChart('genre');
            allCharts['genre'] = new Chart(ctx1, {
                type: 'bar',
                data: {
                    labels: genreLabels,
                    datasets: [{
                        data: genreData,
                        backgroundColor: ['#fb7299', '#4fc3f7', '#66bb6a', '#ffca28', '#ab47bc', '#26c6da', '#ff7043', '#78909c'],
                        borderRadius: 8,
                        borderSkipped: false,
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    indexAxis: 'y',
                    plugins: { legend: { display: false }, tooltip: { callbacks: { label: ctx => formatNumber(ctx.raw) } } },
                    scales: {
                        y: { grid: { display: false } },
                        x: { grid: { color: '#f0f0f5' } }
                    }
                }
            });

            fetchDailyData();
        }

        // ==================== 动漫列表渲染 ====================
        function renderAnimeList(filterSeason = 'all') {
            let filtered = animeData;
            if (filterSeason !== 'all') {
                filtered = animeData.filter(a => a.season === filterSeason);
            }
            
            const searchQuery = document.getElementById('searchInput')?.value.toLowerCase() || '';
            if (searchQuery) {
                filtered = filtered.filter(a => a.name.toLowerCase().includes(searchQuery));
            }
            
            const container = document.getElementById('animeList');
            if (!container) return;
            
            container.innerHTML = filtered.map(a => `
                <div class="anime-card" onclick="showDetail(${a.id})">
                    <div class="card-cover" style="background-image:url('${a.cover}')"></div>
                    <div class="card-content">
                        <h4>${a.name}</h4>
                        <div class="card-meta">
                            <span class="tag ${a.status === 'airing' ? 'airing' : a.status === 'finished' ? 'finished' : 'upcoming'}">
                                ${a.status === 'airing' ? '播出中' : a.status === 'finished' ? '已完结' : '待开播'}
                            </span>
                            <span class="season">${a.season}</span>
                        </div>
                        <div class="card-stats">
                            <span>🎬 ${formatCompact(a.totalPlays)}</span>
                            ${a.rating !== null ? `<span>⭐ ${a.rating}</span>` : ''}
                        </div>
                    </div>
                </div>
            `).join('');
        }

        function initSeasonFilter() {
            const seasons = [...new Set(animeData.map(a => a.season))];
            const select = document.getElementById('seasonFilter');
            if (select) {
                select.innerHTML = `
                    <option value="all">全部季度</option>
                    ${seasons.map(s => `<option value="${s}">${s}</option>`).join('')}
                `;
            }
        }

        // ==================== 详情页渲染 ====================
        function showDetail(id) {
            currentDetailAnime = animeData.find(a => a.id === id);
            if (!currentDetailAnime) return;
            
            const a = currentDetailAnime;
            const weeks = ['第1周', '第2周', '第3周', '第4周', '第5周', '第6周'];
            const weekLabels = a.weeklyPlays.length > 0 ? weeks.slice(0, a.weeklyPlays.length) : weeks;
            const weekData = a.weeklyPlays.length > 0 ? a.weeklyPlays : [0, 0, 0, 0, 0, 0];
            
            document.getElementById('detailTitle').textContent = a.name;
            document.getElementById('detailCover').style.backgroundImage = `url('${a.cover}')`;
            document.getElementById('detailSeason').textContent = a.season;
            document.getElementById('detailStatus').textContent = a.status === 'airing' ? '播出中' : a.status === 'finished' ? '已完结' : '待开播';
            document.getElementById('detailRating').textContent = a.rating !== null ? a.rating : '--';
            document.getElementById('detailTotal').textContent = formatNumber(a.totalPlays);
            document.getElementById('detailFollowers').textContent = formatNumber(a.followers);
            document.getElementById('detailDanmaku').textContent = formatNumber(a.danmaku);
            
            const ctx = document.getElementById('chartDetail').getContext('2d');
            destroyChart('detail');
            allCharts['detail'] = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: weekLabels,
                    datasets: [{
                        label: '播放量',
                        data: weekData,
                        borderColor: '#00c896',
                        backgroundColor: 'rgba(0,200,150,0.1)',
                        fill: true,
                        tension: 0.3,
                        pointRadius: 6,
                        pointBackgroundColor: '#00c896',
                        pointBorderColor: '#fff',
                        pointBorderWidth: 2,
                        borderWidth: 3,
                    }]
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { legend: { display: false }, tooltip: { callbacks: { label: ctx => '播放量: ' + formatCompact(ctx.raw) } } },
                    scales: {
                        y: { ticks: { callback: v => formatNumber(v) }, grid: { color: '#f0f0f5' } },
                        x: { grid: { display: false } }
                    }
                }
            });

            const sameSeason = animeData.filter(x => x.season === a.season && x.status !== 'upcoming').sort((x, y) => y.totalPlays - x.totalPlays);
            const rankInSeason = sameSeason.findIndex(x => x.id === a.id) + 1;
            document.getElementById('detailRankCompare').innerHTML = `
                <p style="margin-bottom:10px;">📊 在<strong>${a.season}季番</strong>中排名 <strong style="color:#e8536c;font-size:18px;">#${rankInSeason}</strong> / ${sameSeason.length} 部</p>
                <p style="margin-bottom:6px;">🏆 同类作品Top 5：</p>
                <ol style="padding-left:20px;line-height:2;">
                  ${sameSeason.slice(0,5).map(x => `<li>${x.name} — <strong>${formatNumber(x.totalPlays)}</strong> ${x.id===a.id ? '👈 当前' : ''}</li>`).join('')}
                </ol>`;

            const compareBtn = document.getElementById('btnAddCompare');
            compareBtn.textContent = selectedCompareIds.has(id) ? '✓ 已加入对比' : '+ 加入对比';
            compareBtn.onclick = () => toggleCompare(id);
            
            document.getElementById('page-detail').classList.add('active');
            document.getElementById('page-dashboard').classList.remove('active');
            document.getElementById('page-compare').classList.remove('active');
            document.getElementById('page-about').classList.remove('active');
        }

        // ==================== 对比功能 ====================
        function toggleCompare(id) {
            if (selectedCompareIds.has(id)) {
                selectedCompareIds.delete(id);
            } else {
                if (selectedCompareIds.size >= 5) {
                    alert('最多只能对比5部作品');
                    return;
                }
                selectedCompareIds.add(id);
            }
            
            const compareBtn = document.getElementById('btnAddCompare');
            compareBtn.textContent = selectedCompareIds.has(id) ? '✓ 已加入对比' : '+ 加入对比';
            
            updateCompareList();
        }

        function updateCompareList() {
            const list = document.getElementById('compareList');
            if (!list) return;
            
            if (selectedCompareIds.size === 0) {
                list.innerHTML = '<p style="color:#999;text-align:center;padding:40px;">暂无对比作品</p>';
                return;
            }
            
            list.innerHTML = Array.from(selectedCompareIds).map(id => {
                const anime = animeData.find(a => a.id === id);
                return anime ? `
                    <div class="compare-item">
                        <img src="${anime.cover}" alt="${anime.name}" style="width:40px;height:56px;border-radius:6px;">
                        <span>${anime.name}</span>
                        <button class="remove-btn" onclick="removeFromCompare(${id})">×</button>
                    </div>
                ` : '';
            }).join('');
            
            if (selectedCompareIds.size >= 2) {
                document.getElementById('btnStartCompare').style.display = 'block';
            } else {
                document.getElementById('btnStartCompare').style.display = 'none';
            }
        }

        function removeFromCompare(id) {
            selectedCompareIds.delete(id);
            updateCompareList();
            
            if (currentDetailAnime && currentDetailAnime.id === id) {
                const compareBtn = document.getElementById('btnAddCompare');
                compareBtn.textContent = '+ 加入对比';
            }
        }

        function startCompare() {
            if (selectedCompareIds.size < 2) return;
            
            const compareData = Array.from(selectedCompareIds).map(id => {
                const anime = animeData.find(a => a.id === id);
                return {
                    id: anime.id,
                    name: anime.name,
                    plays: anime.weeklyPlays.length > 0 ? anime.weeklyPlays : [0, 0, 0, 0, 0, 0]
                };
            });
            
            const weeks = ['第1周', '第2周', '第3周', '第4周', '第5周', '第6周'];
            const colors = ['#00c896', '#fb7299', '#4fc3f7', '#ffca28', '#ab47bc'];
            
            const ctx = document.getElementById('chartCompare').getContext('2d');
            destroyChart('compare');
            allCharts['compare'] = new Chart(ctx, {
                type: 'line',
                data: {
                    labels: weeks,
                    datasets: compareData.map((data, idx) => ({
                        label: data.name,
                        data: data.plays,
                        borderColor: colors[idx % colors.length],
                        backgroundColor: 'transparent',
                        tension: 0.3,
                        pointRadius: 4,
                        pointBackgroundColor: colors[idx % colors.length],
                        borderWidth: 2,
                    }))
                },
                options: {
                    responsive: true,
                    maintainAspectRatio: false,
                    plugins: { 
                        legend: { position: 'bottom', labels: { padding: 20, usePointStyle: true } },
                        tooltip: { callbacks: { label: ctx => ctx.dataset.label + ': ' + formatCompact(ctx.raw) } }
                    },
                    scales: {
                        y: { ticks: { callback: v => formatNumber(v) }, grid: { color: '#f0f0f5' } },
                        x: { grid: { display: false } }
                    }
                }
            });
            
            document.getElementById('page-compare').classList.add('active');
            document.getElementById('page-dashboard').classList.remove('active');
            document.getElementById('page-detail').classList.remove('active');
            document.getElementById('page-about').classList.remove('active');
        }

        // ==================== 侧边栏切换 ====================
        function toggleSidebar() {
            const sidebar = document.getElementById('sidebar');
            const overlay = document.getElementById('overlay');
            sidebar.classList.toggle('collapsed');
            overlay.classList.toggle('active');
        }

        // ==================== 初始化 ====================
        document.addEventListener('DOMContentLoaded', () => {
            const searchInput = document.getElementById('searchInput');
            const seasonFilter = document.getElementById('seasonFilter');
            
            if (searchInput) {
                searchInput.addEventListener('input', () => {
                    renderAnimeList(seasonFilter?.value || 'all');
                });
            }
            
            if (seasonFilter) {
                seasonFilter.addEventListener('change', () => {
                    renderAnimeList(seasonFilter.value);
                });
            }
            
            const navItems = document.querySelectorAll('.nav-item');
            navItems.forEach(item => {
                item.addEventListener('click', () => {
                    navItems.forEach(i => i.classList.remove('active'));
                    item.classList.add('active');
                    
                    const pageId = item.dataset.page;
                    document.querySelectorAll('.page').forEach(page => page.classList.remove('active'));
                    document.getElementById(pageId)?.classList.add('active');
                });
            });
            
            loadData();
        });
    </script>
</body>
</html>
'''

with open('index.html', 'w', encoding='utf-8') as f:
    f.write(content)

import shutil
import os

if os.path.exists('js'):
    shutil.rmtree('js')

print('已恢复到优化前的状态！')