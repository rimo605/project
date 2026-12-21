import json, pymysql

DATA = r"C:\Users\汪旭阳\Desktop\233020322-汪旭阳-答辩\anime_stats_core\data"

# 1) 连接 root (空密码，--initialize-insecure)
conn = pymysql.connect(host="127.0.0.1", port=3306, user="root", password="",
                       autocommit=True)
cur = conn.cursor()

# 2) 设置密码为 1234，并允许 TCP(127.0.0.1) 连接
cur.execute("ALTER USER 'root'@'localhost' IDENTIFIED BY '1234'")
cur.execute("CREATE USER IF NOT EXISTS 'root'@'127.0.0.1' IDENTIFIED BY '1234'")
cur.execute("GRANT ALL PRIVILEGES ON *.* TO 'root'@'127.0.0.1' WITH GRANT OPTION")
cur.execute("FLUSH PRIVILEGES")

# 3) 建库建表
cur.execute("CREATE DATABASE IF NOT EXISTS anime_stats CHARACTER SET utf8mb4")
cur.execute("USE anime_stats")

cur.execute("""CREATE TABLE IF NOT EXISTS anime (
    id BIGINT PRIMARY KEY,
    name VARCHAR(255),
    season VARCHAR(32),
    total_plays BIGINT,
    rating FLOAT,
    followers BIGINT,
    danmaku BIGINT,
    status VARCHAR(32),
    sort_rank INT NULL,
    created_at DATETIME,
    cover VARCHAR(512),
    summary TEXT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")

cur.execute("""CREATE TABLE IF NOT EXISTS anime_weekly_play (
    anime_id BIGINT,
    week_number INT,
    play_count BIGINT,
    PRIMARY KEY (anime_id, week_number)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")

cur.execute("""CREATE TABLE IF NOT EXISTS anime_daily_play (
    anime_id BIGINT,
    play_date DATE,
    play_count BIGINT,
    PRIMARY KEY (anime_id, play_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")

cur.execute("""CREATE TABLE IF NOT EXISTS anime_platform_stat (
    anime_id BIGINT,
    platform VARCHAR(32),
    percentage FLOAT,
    PRIMARY KEY (anime_id, platform)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""")

# 4) 灌入 anime 主表
with open(f"{DATA}\\anime_data.json", encoding="utf-8") as f:
    animes = json.load(f)

cnt = 0
for a in animes:
    cur.execute(
        """INSERT INTO anime (id,name,season,total_plays,rating,followers,
           danmaku,status,sort_rank,created_at,cover,summary)
           VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
           ON DUPLICATE KEY UPDATE
           name=VALUES(name),season=VALUES(season),total_plays=VALUES(total_plays),
           rating=VALUES(rating),followers=VALUES(followers),danmaku=VALUES(danmaku),
           status=VALUES(status),sort_rank=VALUES(sort_rank),created_at=VALUES(created_at),
           cover=VALUES(cover),summary=VALUES(summary)""",
        (a.get("id"), a.get("name"), a.get("season"), a.get("total_plays"),
         a.get("rating"), a.get("followers"), a.get("danmaku"), a.get("status"),
         a.get("sort_rank"), a.get("created_at"), a.get("cover"), a.get("summary")))
    cnt += 1
print(f"anime 主表导入: {cnt} 条")

# 5) 日汇总 -> anime_daily_play (按全局每日总量, 归属到播放量第一的番剧, 仅作每日趋势展示)
with open(f"{DATA}\\daily_summary.json", encoding="utf-8") as f:
    daily = json.load(f)
top_id = animes[0]["id"]
dc = 0
for d in daily:
    cur.execute(
        "INSERT INTO anime_daily_play (anime_id,play_date,play_count) VALUES (%s,%s,%s) "
        "ON DUPLICATE KEY UPDATE play_count=VALUES(play_count)",
        (top_id, d["date"], d["total_plays"]))
    dc += 1
print(f"anime_daily_play 导入: {dc} 条 (归属 anime_id={top_id})")

# weekly / platform 无逐番剧源数据, 留空表
cur.close(); conn.close()
print("DONE. 数据库 anime_stats 已就绪。")
