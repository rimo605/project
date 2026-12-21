from flask import Flask, jsonify, make_response, send_file
from flask_cors import CORS
import pymysql
import os

app = Flask(__name__)
CORS(app)  # 保留原有，双重保险

# 获取当前脚本所在目录
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': '1234',
    'db': 'anime_stats',
    'charset': 'utf8mb4'
}


def query_db(sql, params=None):
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor(pymysql.cursors.DictCursor)
    cursor.execute(sql, params)
    result = cursor.fetchall()
    cursor.close()
    conn.close()
    return result


@app.route('/')
def index():
    """返回前端首页"""
    index_path = os.path.join(BASE_DIR, 'index.html')
    return send_file(index_path)


@app.route('/api/anime/list')
def get_anime_list():
    animes = query_db("SELECT * FROM anime ORDER BY total_plays DESC")
    for anime in animes:
        wid = anime['id']
        weeks = query_db(
            "SELECT play_count FROM anime_weekly_play WHERE anime_id=%s ORDER BY week_number",
            (wid,)
        )
        anime['weeklyPlays'] = [w['play_count'] for w in weeks]

        platforms = query_db(
            "SELECT platform, percentage FROM anime_platform_stat WHERE anime_id=%s",
            (wid,)
        )
        plat_dict = {}
        for p in platforms:
            plat_dict[p['platform']] = float(p['percentage'])
        if not plat_dict:
            plat_dict = {'bilibili': 0, 'tencent': 0, 'iqiyi': 0, 'other': 0}
        anime['platform'] = plat_dict

        anime['totalPlays'] = anime.pop('total_plays', 0)
        anime.pop('created_at', None)

    response = make_response(jsonify(animes))
    response.headers['Access-Control-Allow-Origin'] = '*'
    return response


@app.route('/api/anime/daily_stats')
def get_daily_stats():
    daily_data = query_db("""
        SELECT play_date, SUM(play_count) as total_count
        FROM anime_daily_play
        WHERE play_date >= DATE_SUB(CURDATE(), INTERVAL 6 DAY)
        GROUP BY play_date
        ORDER BY play_date
    """)
    
    result = []
    for row in daily_data:
        result.append({
            'date': row['play_date'].strftime('%m月%d日'),
            'plays': row['total_count']
        })
    
    response = make_response(jsonify(result))
    response.headers['Access-Control-Allow-Origin'] = '*'
    return response


if __name__ == '__main__':
    app.run(debug=True, port=5000)