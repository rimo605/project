import pymysql
import json
import requests
import time
import re

# ====== 请改成你自己的数据库信息 ======
db_config = {
    'host': 'localhost',         # MySQL 地址，本机就是 localhost
    'user': 'root',              # MySQL 用户名
    'password': '1234',      # 你的 MySQL 密码
    'database': 'anime_stats',         # 数据库名
    'charset': 'utf8mb4'
}

# ====== 请改成你自己的 B 站 Cookie ======
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Referer': 'https://www.bilibili.com',
    # 在浏览器登录 B 站后，按 F12 → 随便点一个请求 → 复制完整的 Cookie 字符串
    'Cookie': """enable_web_push=DISABLE; enable_feed_channel=ENABLE; DedeUserID=1464617147; DedeUserID__ckMd5=7ed72268397cf6eb; header_theme_version=OPEN; theme-tip-show=SHOWED; theme-avatar-tip-show=SHOWED; _uuid=6FB3541010-D728-11A4-4FB1-C84107CE3F21808738infoc; buvid4=3729B4CB-DF2D-734E-DD8D-518FA6EB639779908-023101821-C/7PcH+X66zrjO9KTTlbtQ%3D%3D; buvid3=CE580D24-830D-DEB6-C793-D7141630EF6F36715infoc; b_nut=1766490436; rpdid=|(J~JJ~lkJkY0J'u~Y)lR)k|k; CURRENT_QUALITY=80; PVID=1; LIVE_BUVID=AUTO3017685521147455; hit-dyn-v2=1; ogv_device_support_dolby=0; ogv_device_support_hdr=1; fingerprint=c4df87e29dec9dd5eed9ba4671cd4539; buvid_fp_plain=undefined; buvid_fp=c4df87e29dec9dd5eed9ba4671cd4539; bp_t_offset_1464617147=1207404045224902656; bili_ticket=eyJhbGciOiJIUzI1NiIsImtpZCI6InMwMyIsInR5cCI6IkpXVCJ9.eyJleHAiOjE3ODA4MTUyOTEsImlhdCI6MTc4MDU1NjAzMSwicGx0IjotMX0.1gjNjpdQdlHcxmcOXle6vt0l4fNsh3Bl0FjjEGZa9C4; bili_ticket_expires=1780815231; SESSDATA=c5b7af35%2C1796108092%2C3ef84%2A61CjC9oKfRlXf986jWWeb78jfkbni_vw4QRL-cyZZUuMKB53y_QLoXiGXfbDX_cFsP2iwSVlFYNHZqRlNaVUJVVG1jUWYwUWo3ZGRFOV85NEhmLVYzUllrSGhHR1ViNEM3aThkbkd3d3VRa3Nuckdkd29OQTY1WUVNdllGWEFrOHhCOHlObUE5T3ZBIIEC; bili_jct=5c48b18391e58d7b02b6cd8d37a8f7c2; CURRENT_FNVAL=4048; sid=omqgc11q; home_feed_column=4; browser_resolution=555-935; b_lsid=8BB764C2_19E91860A88"""
}

# ====== 要爬取的动漫列表（media_id 和季度） ======
ANIME_LIST = [
    {'media_id': 21226899, 'season': '春季'},
    {'media_id': 20140389, 'season': '春季'},
    {'media_id': 28236711, 'season': '春季'},
    {'media_id': 20310848, 'season': '夏季'},
    {'media_id': 28229881, 'season': '秋季'},
    {'media_id': 28338491 ,'season': '夏季'},
    {'media_id': 8892, 'season': '冬季'},
    {'media_id': 23154901 ,'season': '春季'},
    {'media_id': 28237120 ,'season': '春季'},
    {'media_id': 6339 ,'season': '夏季'},
    {'media_id': 2572 ,'season': '夏季'},
    {'media_id': 28229676 ,'season': '秋季'},
    {'media_id': 2580 ,'season': '夏季'},
    {'media_id': 1539 ,'season': '春季'},
    {'media_id': 21087073 ,'season': '夏季'},
    {'media_id': 28237126 ,'season': '春季'},
    {'media_id': 1650 ,'season': '秋季'},
    {'media_id': 28224394, 'season': '冬季'},
    {'media_id': 130412 ,'season': '秋季'},
    {'media_id': 28221614 ,'season': '春季'},
    {'media_id': 6422 ,'season': '秋季'},
    {'media_id': 2576 ,'season': '夏季'},
    {'media_id': 28229899 ,'season': '秋季'},
    {'media_id': 22718131 ,'season': '春季'},
    {'media_id': 425 ,'season': '秋季'},
    {'media_id': 102792 ,'season': '夏季'},
    {'media_id': 1177 ,'season': '秋季'},
    {'media_id': 26649570 ,'season': '夏季'},
    {'media_id': 102392 ,'season': '夏季'},
    {'media_id': 28235123 ,'season': '秋季'},
]
    # 可以继续添加更多，media_id 在B站番剧页面的网址里找
    # 例如：https://www.bilibili.com/bangumi/media/md12345678 ，那么 media_id 就是 12345678
def get_anime_info(media_id):
    # 从网页获取数据
    url = f'https://www.bilibili.com/bangumi/media/md{media_id}/'
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Referer': 'https://www.bilibili.com/'
    }
    resp = requests.get(url, headers=headers, timeout=10)
    
    if resp.status_code != 200:
        print(f"  [失败] 请求失败，状态码: {resp.status_code}")
        return None
    
    # 从页面中的JSON数据提取信息
    match = re.search(r'window\.__INITIAL_STATE__\s*=\s*({.*?});', resp.text, re.DOTALL)
    if not match:
        print("  [失败] 未找到数据")
        return None
    
    try:
        data = json.loads(match.group(1))
    except:
        print("  [失败] 解析JSON失败")
        return None
        
    media = data.get('mediaInfo', {})
    if not media:
        print("  [失败] 未找到媒体信息")
        return None
        
    stat = media.get('stat', {})
    info = {
        'media_id': media_id,
        'name': media.get('title', '未知'),
        'cover': media.get('cover', ''),
        'total_plays': stat.get('views', 0),
        'rating': media.get('rating', {}).get('score', 0),
        'followers': stat.get('favorites', 0),
        'danmaku': stat.get('danmakus', 0),
        'status': 'airing' if media.get('season_status') == 2 else 'finished',
        'summary': media.get('evaluate', '').strip()[:500]
    }
    cover_status = '有封面' if info.get('cover') else '无封面'
    summary_status = '有简介' if info.get('summary') else '无简介'
    print(
        f"  [成功] 《{info['name']}》 播放量: {info['total_plays']}  追番: {info['followers']}  弹幕: {info['danmaku']}  封面: {cover_status}  简介: {summary_status}")
    return info



def save_to_database(info, season):
    """将番剧信息写入 anime 表"""
    conn = pymysql.connect(**db_config)
    cursor = conn.cursor()

    # 如果 media_id 已存在，则更新数据；否则插入新行
    sql = """
        INSERT INTO anime (id, name, season, cover, total_plays, rating, followers, danmaku, status, summary)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        ON DUPLICATE KEY UPDATE
            name = VALUES(name),
            cover = VALUES(cover),
            total_plays = VALUES(total_plays),
            rating = VALUES(rating),
            followers = VALUES(followers),
            danmaku = VALUES(danmaku),
            status = VALUES(status),
            summary = VALUES(summary)
    """
    cursor.execute(sql, (
        info['media_id'],
        info['name'],
        season,
        info['cover'],
        info['total_plays'],
        info['rating'],
        info['followers'],
        info['danmaku'],
        info['status'],
        info['summary']
    ))
    conn.commit()
    cursor.close()
    conn.close()
    print(f"  [入库] 《{info['name']}》 数据已保存")


def main():
    print("开始爬取动漫数据...\n")
    for item in ANIME_LIST:
        media_id = item['media_id']
        season = item['season']
        print(f"正在处理 media_id={media_id} ({season}季)...")
        info = get_anime_info(media_id)
        if info:
             save_to_database(info, season)
        # 礼貌性延迟，防止请求太快被 B 站暂时拉黑
        time.sleep(2)

    print("\n爬取完成！可以打开 Navicat 查看 anime 表中的数据。")


if __name__ == '__main__':
    main()