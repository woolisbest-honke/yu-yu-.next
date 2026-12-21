import json
import requests
import urllib.parse
import time
import datetime
import random
import os
import subprocess
from cache import cache
import ast

# 3 => (3.0, 1.5) => (1.5, 1)
max_api_wait_time = (1.5, 1)
# 10 => 10
max_time = 10

user_agents = [
  'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.6 Safari/605.1.15',
  'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_13_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/69.0.3497.100 Safari/537.36',
  'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_13_6) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/77.0.3864.0 Safari/537.36',
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/69.0.3497.100',
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/94.0.4606.61 Safari/537.36',
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/86.0.4240.198 Safari/537.36',
  'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.13; rv:62.0) Gecko/20100101 Firefox/62.0',
  'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.13; rv:67.0) Gecko/20100101 Firefox/67.0',
  'Mozilla/5.0 (Macintosh; Intel Mac OS X 10.13; rv:68.0) Gecko/20100101 Firefox/68.0',
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:61.0) Gecko/20100101 Firefox/61.0',
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:62.0) Gecko/20100101 Firefox/62.0',
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:92.0) Gecko/20100101 Firefox/92.0',
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/64.0.3282.140 Safari/537.36 Edge/17.17134',
  'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/94.0.4606.61 Safari/537.36 Edg/94.0.992.31',
  'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_13_6) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/12.0 Safari/605.1.15',
  'Mozilla/5.0 (iPhone; CPU iPhone OS 12_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/12.0 Mobile/15E148 Safari/604.1'
]

def getRandomUserAgent():
  user_agent = user_agents[random.randint(0, len(user_agents) - 1)]
  print(user_agent)
  return {
    'User-Agent': user_agent
  }

class InvidiousAPI:
    def __init__(self):
        self.all = ast.literal_eval(requests.get('https://raw.githubusercontent.com/Aaa97a/siken55/refs/heads/main/API.html', headers=getRandomUserAgent(), timeout=(1.0, 0.5)).text)
        
        self.video = self.all['video']
        self.playlist = self.all['playlist']
        self.search = self.all['search']
        self.channel = self.all['channel']
        self.comments = self.all['comments']

        self.check_video = False

    def info(self):
        return {
            'API': self.all,
            'checkVideo': self.check_video
        }

        
invidious_api = InvidiousAPI()

url = requests.get('https://raw.githubusercontent.com/LunaKamituki/Yuki-BBS-Server-URL/refs/heads/main/server.txt', headers=getRandomUserAgent()).text.rstrip()

version = "1.0"
new_instance_version = "1.3.2"


os.system("chmod 777 ./yukiverify")

class APITimeoutError(Exception):
    pass

class UnallowedBot(Exception):
    pass

def isJSON(json_str):
    try:
        json.loads(json_str)
        return True
    except json.JSONDecodeError as jde:
        pass
    return False

def updateList(list, str):
    list.append(str)
    list.remove(str)
    return list

def requestAPI(path, api_urls):
    starttime = time.time()
    
    for api in api_urls:
        if  time.time() - starttime >= max_time - 1:
            break
            
        try:
            # インスタンスURLの末尾スラッシュ有無で壊れないように正規化する
            # （'https://host' + 'api/v1' だと 'https://hostapi/v1' になってしまう）
            api_base = api.rstrip('/') + '/'
            api_url = api_base + 'api/v1' + path
            print(api_url)
            res = requests.get(api_url, headers=getRandomUserAgent(), timeout=max_api_wait_time)
            if res.status_code == requests.codes.ok and isJSON(res.text):
                
                if invidious_api.check_video and path.startswith('/video/'):
                    # 動画の有無をチェックする場合
                    video_res = requests.get(json.loads(res.text)['formatStreams'][0]['url'], headers=getRandomUserAgent(), timeout=(3.0, 0.5))
                    if not 'video' in video_res.headers['Content-Type']:
                        print(f"No Video(True)({video_res.headers['Content-Type']}): {api}")
                        updateList(api_urls, api)
                        continue

                if path.startswith('/channel/') and json.loads(res.text)["latestvideo"] == []:
                    print(f"No Channel: {api}")
                    updateList(api_urls, api)
                    continue

                print(f"Success({invidious_api.check_video})({path.split('/')[1].split('?')[0]}): {api}")
                return res.text

            elif isJSON(res.text):
                # ステータスコードが200ではないかつ内容がJSON形式の場合
                print(f"Returned Err0r(JSON): {api} ('{json.loads(res.text)['error'].replace('error', 'err0r')}')")
                updateList(api_urls, api)
            else:
                # ステータスコードが200ではないかつ内容がJSON形式ではない場合
                print(f"Returned Err0r: {api} ('{res.text[:100]}')")
                updateList(api_urls, api)
        except:
            # 例外等が発生した場合
            print(f"Err0r: {api}")
            updateList(api_urls, api)
    
    raise APITimeoutError("APIがタイムアウトしました")


def getInfo(request):
    return json.dumps([version, os.environ.get('RENDER_EXTERNAL_URL'), str(request.scope["headers"]), str(request.scope['router'])[39:-2]])

failed = "Load Failed"

# ============================================================
# 再生系の外部API層（Invidious / Piped）
# 検索だけは InnerTube を使う。ここでは絶対に InnerTube を叩かない。
# ============================================================

# Piped の公開インスタンス。上から順に試す。
PIPED_INSTANCES = [
    "https://pipedapi.ducks.party",
    "https://api.piped.private.coffee",
]

# Invidious の公開インスタンス。上から順に試す。
INVIDIOUS_INSTANCES = [
    "https://yt.chocolatemoo53.com",
    "https://invidious.tiekoetter.com",
    "https://invidious.nerdvpn.de",
    "https://inv.nadeko.net",
]

# 外部APIの応答を少しの間キャッシュして、同じ動画を何度も取りに行かないようにする。
# key: (source, path) -> (expire_at, payload)
_external_cache = {}
_EXTERNAL_CACHE_TTL = 300


def _cache_get(key):
    entry = _external_cache.get(key)
    if not entry:
        return None
    expire_at, payload = entry
    if time.time() > expire_at:
        _external_cache.pop(key, None)
        return None
    return payload


def _cache_set(key, payload, ttl=_EXTERNAL_CACHE_TTL):
    _external_cache[key] = (time.time() + ttl, payload)
    return payload


def _get_json(url, timeout=(4.0, 10.0)):
    """外部APIからJSONを取得する。失敗したら None。"""
    try:
        res = requests.get(url, headers=getRandomUserAgent(), timeout=timeout)
        if res.status_code != 200:
            return None
        return res.json()
    except Exception:
        return None


def _piped(path):
    """Piped API を順に試す。"""
    cached = _cache_get(("piped", path))
    if cached is not None:
        return cached
    for base in PIPED_INSTANCES:
        data = _get_json(base.rstrip("/") + path)
        if data:
            return _cache_set(("piped", path), data)
    return None


def _invidious(path):
    """Invidious API を順に試す。"""
    cached = _cache_get(("invidious", path))
    if cached is not None:
        return cached
    for base in INVIDIOUS_INSTANCES:
        data = _get_json(base.rstrip("/") + "/api/v1" + path, timeout=(5.0, 20.0))
        if data:
            return _cache_set(("invidious", path), data)
    return None


def _format_duration(seconds):
    """秒数を H:MM:SS / M:SS 形式にする（0:03:33 のような先頭ゼロを出さない）。"""
    try:
        seconds = int(seconds)
    except (TypeError, ValueError):
        return ""
    if seconds <= 0:
        return ""
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def _piped_stream_id(url):
    """Piped の '/watch?v=XXXX' から videoId を取り出す。"""
    if not url:
        return ""
    if "v=" in url:
        return url.split("v=")[-1].split("&")[0]
    return url.rstrip("/").split("/")[-1]


def _piped_related_to_card(stream):
    """Piped の relatedStreams 1件をテンプレートの形に変換する。"""
    return {
        "video_id": _piped_stream_id(stream.get("url", "")),
        "title": stream.get("title") or failed,
        "author_id": (stream.get("uploaderUrl") or "").rstrip("/").split("/")[-1] or failed,
        "author": stream.get("uploaderName") or failed,
        "length_text": _format_duration(stream.get("duration")) or "",
        "view_count_text": _format_count(stream.get("views")),
        "published": stream.get("uploadedDate") or "",
    }


def _format_count(value):
    """数値をカンマ区切りにする。'28K views' のような文字列も数値に寄せる。"""
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return ""
        # すでに日本語表記ならそのまま使う
        if any(ch in text for ch in ("回", "万", "億", "人")):
            return text
        # '28K views' / '1.2M views' のような英語表記を数値に直す
        num = text.split()[0].replace(",", "")
        multiplier = 1
        if num.endswith(("K", "k")):
            multiplier, num = 1000, num[:-1]
        elif num.endswith(("M", "m")):
            multiplier, num = 1000000, num[:-1]
        elif num.endswith(("B", "b")):
            multiplier, num = 1000000000, num[:-1]
        try:
            return f"{int(float(num) * multiplier):,}"
        except ValueError:
            return text
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return ""


def _pick_streams_from_invidious(data):
    """Invidious の動画データから再生用URLを組み立てる。

    最近のインスタンスは formatStreams が空で adaptiveFormats だけを返すので、
    映像（muxed があれば優先）と音声を adaptiveFormats からも拾う。
    """
    format_streams = data.get("formatStreams") or []
    adaptive = data.get("adaptiveFormats") or []

    # 映像: muxed があればそれを優先し、無ければ解像度の高い映像ストリーム
    video_urls = [s.get("url") for s in format_streams if s.get("url")]
    highstream_url = None
    audio_url = None

    if not video_urls:
        video_only = [
            s for s in adaptive
            if s.get("url") and s.get("resolution") and not (s.get("audioQuality") or "")
        ]
        # 解像度の数値部分で並べる
        def _res_key(s):
            res = str(s.get("resolution") or "")
            digits = "".join(ch for ch in res if ch.isdigit())
            return int(digits) if digits else 0

        video_only.sort(key=_res_key, reverse=True)
        video_urls = [s.get("url") for s in video_only[:2]]

    # 高画質（webm の 1080p → 720p）
    for stream in adaptive:
        if stream.get("container") == "webm" and stream.get("resolution") == "1080p":
            highstream_url = stream.get("url")
            break
    if not highstream_url:
        for stream in adaptive:
            if stream.get("container") == "webm" and stream.get("resolution") == "720p":
                highstream_url = stream.get("url")
                break

    # 音声（m4a の medium を優先）
    for stream in adaptive:
        if stream.get("container") == "m4a" and stream.get("audioQuality") == "AUDIO_QUALITY_MEDIUM":
            audio_url = stream.get("url")
            break
    if not audio_url:
        for stream in adaptive:
            if stream.get("container") == "m4a" and stream.get("url"):
                audio_url = stream.get("url")
                break

    stream_urls = [
        {"url": s.get("url"), "resolution": s.get("resolution")}
        for s in adaptive
        if s.get("container") == "webm" and s.get("resolution") and s.get("url")
    ]

    return video_urls, highstream_url, audio_url, stream_urls


def _video_data_from_invidious(t):
    """Invidious の /videos/{id} 応答をテンプレートの形に変換する。"""
    if 'recommendedvideo' in t:
        recommended_videos = t["recommendedvideo"]
    elif 'recommendedVideos' in t:
        recommended_videos = t["recommendedVideos"]
    else:
        recommended_videos = []

    video_urls, highstream_url, audio_url, stream_urls = _pick_streams_from_invidious(t)

    description_html = (t.get("descriptionHtml") or "").replace("\n", "<br>")
    if not description_html:
        description_html = (t.get("description") or "").replace("\n", "<br>")

    author_thumbs = t.get("authorThumbnails") or []
    author_icon = author_thumbs[-1]["url"] if author_thumbs else ""

    return [
        {
            'video_urls': video_urls,
            'highstream_url': highstream_url,
            'audio_url': audio_url,
            'description_html': description_html,
            'title': t.get("title") or failed,
            'length_text': _format_duration(t.get("lengthSeconds")),
            'author_id': t.get("authorId") or failed,
            'author': t.get("author") or failed,
            'author_thumbnails_url': author_icon,
            'view_count': t.get("viewCount"),
            'like_count': t.get("likeCount"),
            'published': t.get("publishedText") or "",
            'subscribers_count': t.get("subCountText") or "",
            'streamUrls': stream_urls,
        },
        [
            {
                "video_id": i.get("videoId") or failed,
                "title": i.get("title") or failed,
                "author_id": i.get("authorId") or failed,
                "author": i.get("author") or failed,
                "length_text": _format_duration(i.get("lengthSeconds")),
                "view_count_text": i.get("viewCountText") or "",
                "published": i.get("publishedText") or "",
            } for i in recommended_videos
        ],
    ]


def _video_data_from_piped(d):
    """Piped の /streams/{id} 応答をテンプレートの形に変換する。"""
    video_streams = d.get("videoStreams") or []

    # 映像: muxed（videoOnly=False）を優先し、画質の高い順に2件
    muxed = [s for s in video_streams if s.get("url") and not s.get("videoOnly")]
    muxed.sort(key=lambda s: (s.get("height") or 0, s.get("bitrate") or 0), reverse=True)
    video_urls = [s.get("url") for s in muxed[:2]]

    # 高画質: videoOnly の映像ストリームで最も高いもの
    video_only = [s for s in video_streams if s.get("url") and s.get("videoOnly")]
    video_only.sort(key=lambda s: (s.get("height") or 0, s.get("bitrate") or 0), reverse=True)
    highstream_url = video_only[0].get("url") if video_only else None

    # 音声: audioStreams があれば最良のもの
    audio_streams = [s for s in (d.get("audioStreams") or []) if s.get("url")]
    audio_streams.sort(key=lambda s: s.get("bitrate") or 0, reverse=True)
    audio_url = audio_streams[0].get("url") if audio_streams else None

    description_html = (d.get("description") or "").replace("\n", "<br>")
    uploader_url = d.get("uploaderUrl") or ""

    return [
        {
            'video_urls': video_urls,
            'highstream_url': highstream_url,
            'audio_url': audio_url,
            'description_html': description_html,
            'title': d.get("title") or failed,
            'length_text': _format_duration(d.get("duration")),
            'author_id': uploader_url.rstrip("/").split("/")[-1] or failed,
            'author': d.get("uploader") or failed,
            'author_thumbnails_url': d.get("uploaderAvatar") or "",
            'view_count': d.get("views"),
            'like_count': d.get("likes"),
            'published': (d.get("uploadDate") or "")[:10],
            'subscribers_count': _format_count(d.get("uploaderSubscriberCount")),
            'streamUrls': [],
        },
        [_piped_related_to_card(s) for s in (d.get("relatedStreams") or [])],
    ]


def getVideoData(videoid):
    """動画情報を外部API（Invidious → Piped）から取得する。"""
    data = _invidious(f"/videos/{urllib.parse.quote(videoid)}")
    if data:
        return _video_data_from_invidious(data)
    data = _piped(f"/streams/{urllib.parse.quote(videoid)}")
    if data:
        return _video_data_from_piped(data)
    raise APITimeoutError("動画情報を取得できませんでした")


INNERTUBE_KEY = "AIzaSyAO_FJ2SlqU8Q4STEHLGCilw_Y9_11qcW8"
INNERTUBE_SEARCH_URL = "https://www.youtube.com/youtubei/v1/search?key=" + INNERTUBE_KEY
INNERTUBE_CONTEXT = {
    "client": {
        "clientName": "WEB",
        "clientVersion": "2.20240101.00.00",
        "hl": "ja",
        "gl": "JP",
    }
}
# (query, page) -> continuation token。ページ送りのたびに1回だけ取り直せば済むように覚えておく。
_search_continuations = {}


def _yt_text(node):
    """InnerTube のテキスト表現（simpleText / runs / content）を素の文字列にする。"""
    if not node:
        return ""
    if isinstance(node, str):
        return node
    if "simpleText" in node:
        return node["simpleText"]
    if "runs" in node:
        return "".join(run.get("text", "") for run in node["runs"])
    if "content" in node:
        return node["content"]
    return ""


def _yt_thumb(node):
    """サムネイルURLを取り出す。プロトコル相対URLは https に直す。"""
    if not node:
        return ""
    if isinstance(node, list):
        thumbs = node
    else:
        thumbs = node.get("thumbnails") or []
    if not thumbs:
        return ""
    url = thumbs[-1].get("url", "")
    if url.startswith("//"):
        url = "https:" + url
    return url


def _innertube_post(payload):
    """InnerTube の search エンドポイントを叩く。"""
    res = requests.post(
        INNERTUBE_SEARCH_URL,
        json=payload,
        headers={
            "User-Agent": getRandomUserAgent()["User-Agent"],
            "Content-Type": "application/json",
        },
        timeout=(5.0, 5.0),
    )
    if res.status_code != 200:
        raise APITimeoutError("InnerTube が応答しませんでした")
    return res.json()


def _innertube_sections(payload):
    """検索結果のセクション一覧を取り出す（初回・continuation の両対応）。"""
    contents = (
        payload.get("contents", {})
        .get("twoColumnSearchResultsRenderer", {})
        .get("primaryContents", {})
        .get("sectionListRenderer", {})
        .get("contents", [])
    )
    if contents:
        return contents
    for command in payload.get("onResponseReceivedCommands", []):
        action = command.get("appendContinuationItemsAction")
        if action:
            return action.get("continuationItems", [])
    return []


def _innertube_continuation_token(sections):
    for section in sections:
        token = (
            section.get("continuationItemRenderer", {})
            .get("continuationEndpoint", {})
            .get("continuationCommand", {})
            .get("token")
        )
        if token:
            return token
    return None


def getSearchData(q, page):
    """InnerTube を直接叩いて検索結果を返す（Invidious を経由しない）。

    page=1 は query で検索し、page>=2 は continuation トークンを辿る。
    トークンは (query, page) ごとにキャッシュして、同じページを何度も取り直さない。
    """
    page = max(1, int(page or 1))

    # 目的のページまで continuation を辿る。途中で得たトークンはキャッシュする。
    payload = _innertube_post({"context": INNERTUBE_CONTEXT, "query": q})
    sections = _innertube_sections(payload)
    current_page = 1

    while current_page < page:
        token = _search_continuations.get((q, current_page + 1))
        if not token:
            token = _innertube_continuation_token(sections)
        if not token:
            return []
        _search_continuations[(q, current_page + 1)] = token
        payload = _innertube_post({"context": INNERTUBE_CONTEXT, "continuation": token})
        sections = _innertube_sections(payload)
        current_page += 1

    next_token = _innertube_continuation_token(sections)
    if next_token:
        _search_continuations[(q, page + 1)] = next_token

    results = []
    for section in sections:
        for item in section.get("itemSectionRenderer", {}).get("contents", []):
            parsed = _format_innertube_item(item)
            if parsed:
                results.append(parsed)
    return results


def _live_label(video):
    """ライブ配信などに投稿日が無いときの表示ラベル。"""
    for badge in video.get("badges", []):
        meta = badge.get("metadataBadgeRenderer", {})
        if meta.get("style") == "BADGE_STYLE_TYPE_LIVE_NOW" or meta.get("label") == "ライブ":
            return "ライブ"
    return failed


def _format_innertube_item(item):
    """InnerTube の1件をテンプレートが期待する形に変換する。"""
    if "videoRenderer" in item:
        video = item["videoRenderer"]
        owner = video.get("ownerText") or video.get("shortBylineText") or {}
        author_id = ""
        for run in owner.get("runs", []):
            browse = run.get("navigationEndpoint", {}).get("browseEndpoint", {})
            if browse.get("browseId"):
                author_id = browse["browseId"]
                break
        # ライブ配信など長さを持たない動画は空のまま返す（0:00 を出さない）
        length = _yt_text(video.get("lengthText"))
        return {
            "type": "video",
            "title": _yt_text(video.get("title")) or failed,
            "id": video.get("videoId", failed),
            "authorId": author_id or failed,
            "author": _yt_text(owner) or failed,
            "published": _yt_text(video.get("publishedTimeText")) or _live_label(video),
            "length": length,
            "view_count_text": _yt_text(video.get("viewCountText"))
            or _yt_text(video.get("shortViewCountText"))
            or failed,
        }

    if "channelRenderer" in item:
        channel = item["channelRenderer"]
        return {
            "type": "channel",
            "author": _yt_text(channel.get("title")) or failed,
            "id": channel.get("channelId", failed),
            "thumbnail": _yt_thumb(channel.get("thumbnail")) or failed,
        }

    if "playlistRenderer" in item:
        playlist = item["playlistRenderer"]
        return {
            "type": "playlist",
            "title": _yt_text(playlist.get("title")) or failed,
            "id": playlist.get("playlistId", failed),
            "thumbnail": _yt_thumb(playlist.get("thumbnails")) or failed,
            "count": _yt_text(playlist.get("videoCountText")) or failed,
        }

    if "lockupViewModel" in item:
        lockup = item["lockupViewModel"]
        if lockup.get("contentType") != "LOCKUP_CONTENT_TYPE_PLAYLIST":
            return None
        metadata = lockup.get("metadata", {}).get("lockupMetadataViewModel", {})
        image = (
            lockup.get("contentImage", {})
            .get("collectionThumbnailViewModel", {})
            .get("primaryThumbnail", {})
            .get("thumbnailViewModel", {})
            .get("image", {})
            .get("sources", [])
        )
        count = ""
        overlays = (
            lockup.get("contentImage", {})
            .get("collectionThumbnailViewModel", {})
            .get("primaryThumbnail", {})
            .get("thumbnailViewModel", {})
            .get("overlays", [])
        )
        for overlay in overlays:
            badges = overlay.get("thumbnailOverlayBadgeViewModel", {}).get("thumbnailBadges", [])
            for badge in badges:
                text = badge.get("thumbnailBadgeViewModel", {}).get("text")
                if text:
                    count = text
                    break
            if count:
                break
        return {
            "type": "playlist",
            "title": metadata.get("title", {}).get("content") or failed,
            "id": lockup.get("contentId", failed),
            "thumbnail": image[-1].get("url", failed) if image else failed,
            "count": count or failed,
        }

    return None

def _channel_from_invidious(t):
    if 'latestvideo' in t:
        latest_videos = t['latestvideo']
    elif 'latestVideos' in t:
        latest_videos = t['latestVideos']
    else:
        latest_videos = []

    author_thumbs = t.get("authorThumbnails") or []
    banners = t.get("authorBanners") or []

    return [
        [
            {
                "type": "video",
                "title": i.get("title") or failed,
                "id": i.get("videoId") or failed,
                "authorId": t.get("authorId") or failed,
                "author": t.get("author") or failed,
                "published": i.get("publishedText") or "",
                "view_count_text": i.get("viewCountText") or "",
                "length_str": _format_duration(i.get("lengthSeconds")),
            } for i in latest_videos
        ],
        {
            "channel_name": t.get("author") or failed,
            "channel_icon": author_thumbs[-1]["url"] if author_thumbs else "",
            "channel_profile": t.get("descriptionHtml") or "",
            "author_banner": urllib.parse.quote(banners[0]["url"], safe="-_.~/:") if banners else "",
            "subscribers_count": t.get("subCountText") or _format_count(t.get("subCount")),
            "tags": t.get("tags") or [],
        },
    ]


def _channel_from_piped(d):
    streams = [s for s in (d.get("relatedStreams") or []) if s.get("type") == "stream" or s.get("url")]
    return [
        [
            {
                "type": "video",
                "title": s.get("title") or failed,
                "id": _piped_stream_id(s.get("url", "")) or failed,
                "authorId": d.get("id") or failed,
                "author": d.get("name") or failed,
                "published": s.get("uploadedDate") or "",
                "view_count_text": _format_count(s.get("views")),
                "length_str": _format_duration(s.get("duration")),
            } for s in streams
        ],
        {
            "channel_name": d.get("name") or failed,
            "channel_icon": d.get("avatarUrl") or "",
            "channel_profile": (d.get("description") or "").replace("\n", "<br>"),
            "author_banner": urllib.parse.quote(d.get("bannerUrl") or "", safe="-_.~/:") if d.get("bannerUrl") else "",
            "subscribers_count": _format_count(d.get("subscriberCount")),
            "tags": [],
        },
    ]


def getChannelData(channelid):
    """チャンネル情報を外部API（Invidious → Piped）から取得する。"""
    data = _invidious(f"/channels/{urllib.parse.quote(channelid)}")
    if data:
        return _channel_from_invidious(data)
    data = _piped(f"/channel/{urllib.parse.quote(channelid)}")
    if data:
        return _channel_from_piped(data)
    raise APITimeoutError("チャンネル情報を取得できませんでした")


def getPlaylistData(listid, page):
    """再生リストを外部API（Invidious → Piped）から取得する。"""
    data = _invidious(f"/playlists/{urllib.parse.quote(listid)}?page={urllib.parse.quote(str(page))}")
    if data and data.get("videos"):
        return [
            {
                "title": i.get("title") or failed,
                "id": i.get("videoId") or failed,
                "authorId": i.get("authorId") or failed,
                "author": i.get("author") or failed,
                "type": "video",
            } for i in data["videos"]
        ]
    data = _piped(f"/playlists/{urllib.parse.quote(listid)}")
    if data:
        videos = data.get("relatedStreams") or data.get("videos") or []
        return [
            {
                "title": i.get("title") or failed,
                "id": _piped_stream_id(i.get("url", "")) or failed,
                "authorId": (i.get("uploaderUrl") or "").rstrip("/").split("/")[-1] or failed,
                "author": i.get("uploaderName") or failed,
                "type": "video",
            } for i in videos
        ]
    return []


def getCommentsData(videoid):
    """コメントを外部API（Invidious → Piped）から取得する。"""
    data = _invidious(f"/comments/{urllib.parse.quote(videoid)}?hl=jp")
    if data and data.get("comments"):
        return [
            {
                "author": i.get("author") or "",
                "authoricon": (i.get("authorThumbnails") or [{}])[-1].get("url", ""),
                "authorid": i.get("authorId") or "",
                "body": (i.get("contentHtml") or "").replace("\n", "<br>"),
            } for i in data["comments"]
        ]
    data = _piped(f"/comments/{urllib.parse.quote(videoid)}")
    if data and data.get("comments"):
        return [
            {
                "author": i.get("author") or "",
                "authoricon": i.get("thumbnail") or "",
                "authorid": (i.get("commentorUrl") or "").rstrip("/").split("/")[-1] or "",
                "body": (i.get("commentText") or "").replace("\n", "<br>"),
            } for i in data["comments"]
        ]
    return []


'''
使われていないし戻り値も設定されていないためコメントアウト
def get_replies(videoid, key):
    t = json.loads(requestAPI(f"/comments/{videoid}?hmac_key={key}&hl=jp&format=html", invidious_api.comments))["contentHtml"]
'''
# --- 追加 / 置換: YouTube Education 用 embed URL を構築するヘルパー ---
def fetch_embed_url_from_video_config(videoid, config_url="https://raw.githubusercontent.com/siawaseok3/wakame/master/video_config.json", timeout=max_api_wait_time):
    """
    指定された video_config.json から params を読み取り、
    https://www.youtubeeducation.com/embed/{videoid}{params}
    を返す。
    - videoid: YouTube の video id（文字列）
    - config_url: JSON を取得する URL（デフォルトは指定された raw URL）
    - 戻り値: 組み立てた embed URL（例: https://www.youtubeeducation.com/embed/abcd1234?autoplay=1）
    - 取得失敗や JSON不正時は None を返す（呼び出し側でフォールバック可能）
    """
    try:
        res = requests.get(config_url, headers=getRandomUserAgent(), timeout=timeout)
        res.raise_for_status()
        if not isJSON(res.text):
            return None
        cfg = json.loads(res.text)
        # config の構造によってキー名が異なる可能性があるため安全に取得
        params = ""
        if isinstance(cfg, dict):
            # 典型的なキー名を順に試す
            if "params" in cfg and isinstance(cfg["params"], str):
                params = cfg["params"]
            elif "param" in cfg and isinstance(cfg["param"], str):
                params = cfg["param"]
            # 他に params を含む場所があればここに追加
        # params が None か空文字列でないことだけを要件にする
        if params is None:
            params = ""
        # params は先頭が ? になっている想定。ただしファイルによっては既に ? を含むかもしれないのでそのまま連結する
        embed_url = f"https://www.youtubeeducation.com/embed/{videoid}{params}"
        return embed_url
    except Exception:
        return None




def checkCookie(cookie):
    isTrue = True if cookie == "True" else False
    return isTrue

def getVerifyCode():
    try:
        result = subprocess.run(["./yukiverify"], encoding='utf-8', stdout=subprocess.PIPE)
        hashed_password = result.stdout.strip()
        return hashed_password
    except subprocess.CalledProcessError as e:
        print(f"getVerifyCode__Error: {e}")
        return None


from fastapi import FastAPI, Depends, Form
from fastapi import Response, Cookie, Request
from fastapi.responses import HTMLResponse, PlainTextResponse
from fastapi.responses import RedirectResponse as redirect
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from typing import Union ,Optional
from fastapi import Form

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
app.mount("/js", StaticFiles(directory="./statics/js"), name="static")
app.mount("/css", StaticFiles(directory="./statics/css"), name="static")
app.mount("/img", StaticFiles(directory="./statics/img"), name="static")
app.mount("/genesis", StaticFiles(directory="./blog", html=True), name="static")
app.add_middleware(GZipMiddleware, minimum_size=1000)

from fastapi.templating import Jinja2Templates
_templates = Jinja2Templates(directory='templates')


def template(*args, **kwargs):
    """TemplateResponse の後方互換ラッパー。

    Starlette 1.x では TemplateResponse(request, name, context) の順に変わったが、
    このファイルの各ルートは旧来の template(name, context) で呼んでいる。
    両方の書き方を受け付けて新しい順序に正規化する。
    """
    if len(args) >= 2 and isinstance(args[0], str):
        name = args[0]
        context = args[1] if len(args) > 1 else {}
    elif len(args) >= 3:
        name = args[1]
        context = args[2]
    else:
        raise TypeError("template() には name と context が必要です")

    context = dict(context or {})
    request = context.get("request") or kwargs.pop("request", None)
    if request is None:
        raise ValueError(f"template('{name}') に request が渡されていません")
    return _templates.TemplateResponse(request, name, context, **kwargs)

no_robot_meta_tag = '<meta name="robots" content="noindex,nofollow">'

@app.get("/", response_class=HTMLResponse)
def home(response: Response, request: Request, yuki: Union[str] = Cookie(None)):
    if checkCookie(yuki):
        response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)
        return template("home.html", {"request": request})
    print(checkCookie(yuki))
    return redirect("/genesis")

@app.get('/watch', response_class=HTMLResponse)
def video(v: str, response: Response, request: Request, yuki: Union[str, None] = Cookie(None), proxy: Union[str, None] = Cookie(None)):
    if not (checkCookie(yuki)):
        return redirect("/")
    # 埋め込み再生がオンの場合は /ume にリダイレクト
    if request.cookies.get("ume_toggle", "false") == "true":
        return redirect(f"/ume?v={v}")
    response.set_cookie("yuki", "True", max_age=7*24*60*60)
    video_data = getVideoData(v)
    '''
    return [
        {
            'video_urls': list(reversed([i["url"] for i in t["formatStreams"]]))[:2],
            'description_html': t["descriptionHtml"].replace("\n", "<br>"),
            'title': t["title"],
            'length_text': str(datetime.timedelta(seconds=t["lengthSeconds"]))
            'author_id': t["authorId"],
            'author': t["author"],
            'author_thumbnails_url': t["authorThumbnails"][-1]["url"],
            'view_count': t["viewCount"],
            'like_count': t["likeCount"],
            'subscribers_count': t["subCountText"]
        },
        [
            {
                "video_id": i["videoId"],
                "title": i["title"],
                "author_id": i["authorId"],
                "author": i["author"],
                "length_text": str(datetime.timedelta(seconds=i["lengthSeconds"])),
                "view_count_text": i["viewCountText"]
            } for i in recommended_videos
        ]
    ]
    '''
    response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)
    return template('video.html', {
        "request": request,
        "videoid": v,
        "videourls": video_data[0]['video_urls'],
        "description": video_data[0]['description_html'],
        "video_title": video_data[0]['title'],
        "author_id": video_data[0]['author_id'],
        "author_icon": video_data[0]['author_thumbnails_url'],
        "author": video_data[0]['author'],
        "length_text": video_data[0]['length_text'],
        "view_count": video_data[0]['view_count'],
        "like_count": video_data[0]['like_count'],
        "subscribers_count": video_data[0]['subscribers_count'],
        "recommended_videos": video_data[1],
        "published_date": video_data[0]['published'],
        "proxy":proxy
    })
@app.get('/w', response_class=HTMLResponse)
def video(v:str, response: Response, request: Request, yuki: Union[str] = Cookie(None), proxy: Union[str] = Cookie(None)):
    # v: video_id
    if not(checkCookie(yuki)):
        return redirect("/")
    response.set_cookie(key="yuki", value="True", max_age=7*24*60*60)
    video_data = getVideoData(v)
    '''
    return [
        {
            'video_urls': list(reversed([i["url"] for i in t["formatStreams"]]))[:2],
            'highstream_url': highstream_url,
            'audio_url': audio_url,
            'description_html': t["descriptionHtml"].replace("\n", "<br>"),
            'title': t["title"],
            'length_text': str(datetime.timedelta(seconds=t["lengthSeconds"]))
            'author_id': t["authorId"],
            'author': t["author"],
            'author_thumbnails_url': t["authorThumbnails"][-1]["url"],
            'view_count': t["viewCount"],
            'like_count': t["likeCount"],
            'subscribers_count': t["subCountText"]
        },
        [
            {
                "video_id": i["videoId"],
                "title": i["title"],
                "author_id": i["authorId"],
                "author": i["author"],
                "length_text": str(datetime.timedelta(seconds=i["lengthSeconds"])),
                "view_count_text": i["viewCountText"]
            } for i in recommended_videos
        ]
    ]
    '''
    response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)
    return template('hiquo.html', {
        "request": request,
        "videoid": v,
        "videourls": video_data[0]['video_urls'],
        "highstream_url": video_data[0]['highstream_url'],
        "audio_url": video_data[0]['audio_url'],
        "description": video_data[0]['description_html'],
        "video_title": video_data[0]['title'],
        "author_id": video_data[0]['author_id'],
        "author_icon": video_data[0]['author_thumbnails_url'],
        "author": video_data[0]['author'],
        "length_text": video_data[0]['length_text'],
        "view_count": video_data[0]['view_count'],
        "like_count": video_data[0]['like_count'],
        "subscribers_count": video_data[0]['subscribers_count'],
        "recommended_videos": video_data[1],
        "published_date": video_data[0]['published'],
        "proxy":proxy
    })
@app.get('/ume', response_class=HTMLResponse)
def ume_video(v: str, response: Response, request: Request, yuki: Union[str, None] = Cookie(None), proxy: Union[str, None] = Cookie(None)):
    if not checkCookie(yuki):
        return redirect("/")
    response.set_cookie("yuki", "True", max_age=17*24*60*60)
    video_data = getVideoData(v)
    '''
    return [
        {
            'video_urls': list(reversed([i["url"] for i in t["formatStreams"]]))[:2],
            'description_html': t["descriptionHtml"].replace("\n", "<br>"),
            'title': t["title"],
            'length_text': str(datetime.timedelta(seconds=t["lengthSeconds"]))
            'author_id': t["authorId"],
            'author': t["author"],
            'author_thumbnails_url': t["authorThumbnails"][-1]["url"],
            'view_count': t["viewCount"],
            'like_count': t["likeCount"],
            'subscribers_count': t["subCountText"]
        },
        [
            {
                "title": i["title"],
                "author_id": i["authorId"],
                "author": i["author"],
                "length_text": str(datetime.timedelta(seconds=i["lengthSeconds"])),
                "view_count_text": i["viewCountText"]
            } for i in recommended_videos
        ]
    ]
    '''
    response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)
    return template('ume.html', {
        "request": request,
        "videoid": v,
        "description": video_data[0]['description_html'],
        "video_title": video_data[0]['title'],
        "author_id": video_data[0]['author_id'],
        "author_icon": video_data[0]['author_thumbnails_url'],
        "author": video_data[0]['author'],
        "length_text": video_data[0]['length_text'],
        "view_count": video_data[0]['view_count'],
        "like_count": video_data[0]['like_count'],
        "subscribers_count": video_data[0]['subscribers_count'],
        "recommended_videos": video_data[1],
        "published_date": video_data[0]['published'],
        "proxy":proxy
    })
@app.get('/edu', response_class=HTMLResponse)
def ume_video(v: str, response: Response, request: Request, yuki: Union[str, None] = Cookie(None), proxy: Union[str, None] = Cookie(None)):
    if not checkCookie(yuki):
        return redirect("/")
    response.set_cookie("yuki", "True", max_age=7*24*60*60)

    # 既存の動画データ取得（変更なし）
    video_data = getVideoData(v)

    # --- ここから追加: video_config.json から params を読み、embed_url を組み立てる ---
    embed_url = None
    try:
        # 指定された raw JSON を使う（要求どおりの URL）
        cfg_res = requests.get("https://raw.githubusercontent.com/siawaseok3/wakame/master/video_config.json", headers=getRandomUserAgent(), timeout=max_api_wait_time)
        cfg_res.raise_for_status()
        if isJSON(cfg_res.text):
            cfg = json.loads(cfg_res.text)
            params = ""
            if isinstance(cfg, dict):
                if "params" in cfg and isinstance(cfg["params"], str):
                    params = cfg["params"]
                elif "param" in cfg and isinstance(cfg["param"], str):
                    params = cfg["param"]
            if params is None:
                params = ""
            # 組み立て: 必ず https://www.youtubeeducation.com/embed/{videoid}{params}
            embed_url = f"https://www.youtubeeducation.com/embed/{v}{params}"
    except Exception:
        # 失敗時は embed_url を None にして従来フローを維持
        embed_url = None
    # --- ここまで追加 ---

    response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)
    return template('edu.html', {
        "request": request,
        "videoid": v,
        "description": video_data[0]['description_html'],
        "video_title": video_data[0]['title'],
        "author_id": video_data[0]['author_id'],
        "author_icon": video_data[0]['author_thumbnails_url'],
        "author": video_data[0]['author'],
        "length_text": video_data[0]['length_text'],
        "view_count": video_data[0]['view_count'],
        "like_count": video_data[0]['like_count'],
        "subscribers_count": video_data[0]['subscribers_count'],
        "recommended_videos": video_data[1],
        "published_date": video_data[0]['published'],
        "proxy": proxy,
        "embed_url": embed_url
    })

@app.get('/www', response_class=HTMLResponse)
def video(v:str, response: Response, request: Request, yuki: Union[str] = Cookie(None), proxy: Union[str] = Cookie(None)):
    # v: video_id
    if not(checkCookie(yuki)):
        return redirect("/")
    response.set_cookie(key="yuki", value="True", max_age=7*24*60*60)
    video_data = getVideoData(v)
    '''
    return [
        {
            'video_urls': list(reversed([i["url"] for i in t["formatStreams"]]))[:2],
            'description_html': t["descriptionHtml"].replace("\n", "<br>"),
            'title': t["title"],
            'length_text': str(datetime.timedelta(seconds=t["lengthSeconds"]))
            'author_id': t["authorId"],
            'author': t["author"],
            'author_thumbnails_url': t["authorThumbnails"][-1]["url"],
            'view_count': t["viewCount"],
            'like_count': t["likeCount"],
            'subscribers_count': t["subCountText"]
        },
        [
            {
                "title": i["title"],
                "author_id": i["authorId"],
                "author": i["author"],
                "length_text": str(datetime.timedelta(seconds=i["lengthSeconds"])),
                "view_count_text": i["viewCountText"]
            } for i in recommended_videos
        ]
    ]
    '''
    response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)
    return template('watch.html', {
        "request": request,
        "videoid": v,
        "videourls": video_data[0]['video_urls'],
        "description": video_data[0]['description_html'],
        "video_title": video_data[0]['title'],
        "author_id": video_data[0]['author_id'],
        "author_icon": video_data[0]['author_thumbnails_url'],
        "author": video_data[0]['author'],
        "length_text": video_data[0]['length_text'],
        "view_count": video_data[0]['view_count'],
        "like_count": video_data[0]['like_count'],
        "subscribers_count": video_data[0]['subscribers_count'],
        "recommended_videos": video_data[1],
        "proxy":proxy,
      "streamUrls": video_data[0].get('streamUrls', [])

    })

@app.get("/search", response_class=HTMLResponse)
def search(q: str, response: Response, request: Request, page: Union[int, None] = 1,
           yuki: Union[str] = Cookie(None), proxy: Union[str] = Cookie(None)):
    if not(checkCookie(yuki)):
        return redirect("/")
    response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)

    # クッキー vc を取得（無ければ '0' をデフォルト）
    vc_cookie = request.cookies.get("vc", "0")

    return template("search.html", {
        "request": request,
        "results": getSearchData(q, page),
        "word": q,
        "page": page,
        "next": f"/search?q={urllib.parse.quote(q)}&page={page + 1}",
        "proxy": proxy,
        "vc": vc_cookie
    })
@app.get("/hashtag/{tag}")
def search(tag:str, response: Response, request: Request, page:Union[int, None]=1, yuki: Union[str] = Cookie(None)):
    if not(checkCookie(yuki)):
        return redirect("/")
    return redirect(f"/search?q={tag}")

@app.get("/channel/{channelid}", response_class=HTMLResponse)
def channel(channelid:str, response: Response, request: Request, yuki: Union[str] = Cookie(None), proxy: Union[str] = Cookie(None)):
    if not(checkCookie(yuki)):
        return redirect("/")
    response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)
    t = getChannelData(channelid)
    return template("channel.html", {"request": request, "results": t[0], "channel_name": t[1]["channel_name"], "channel_icon": t[1]["channel_icon"], "channel_profile": t[1]["channel_profile"], "cover_img_url": t[1]["author_banner"], "subscribers_count": t[1]["subscribers_count"], "proxy": proxy})



@app.get("/playlist", response_class=HTMLResponse)
def playlist(list:str, response: Response, request: Request, page:Union[int, None]=1, yuki: Union[str] = Cookie(None), proxy: Union[str] = Cookie(None)):
    if not(checkCookie(yuki)):
        return redirect("/")
    response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)
    return template("search.html", {"request": request, "results": getPlaylistData(list, str(page)), "word": "", "next": f"/playlist?list={list}", "proxy": proxy})

@app.get("/comments")
def comments(request: Request, v:str):
    return template("comments.html", {"request": request, "comments": getCommentsData(v)})

@app.get("/thumbnail")
def thumbnail(v:str):
    return Response(content = requests.get(f"https://img.youtube.com/vi/{v}/0.jpg").content, media_type=r"image/jpeg")

@app.get("/suggest")
def suggest(keyword:str):
    return [i[0] for i in json.loads(requests.get("http://www.google.com/complete/search?client=youtube&hl=ja&ds=yt&q=" + urllib.parse.quote(keyword), headers=getRandomUserAgent()).text[19:-1])[1]]


@cache(seconds=120)
def getSource(name):
    return requests.get(f'https://raw.githubusercontent.com/LunaKamituki/yuki-source/refs/heads/main/{name}.html', headers=getRandomUserAgent()).text

@app.get("/bbs", response_class=HTMLResponse)
def bbs(request: Request, name: Union[str, None] = "", seed:Union[str, None]="", channel:Union[str, None]="main", verify:Union[str, None]="false", yuki: Union[str] = Cookie(None)):
    if not(checkCookie(yuki)):
        return redirect("/")
    res = HTMLResponse(no_robot_meta_tag + requests.get(f"{url}bbs?name={urllib.parse.quote(name)}&seed={urllib.parse.quote(seed)}&channel={urllib.parse.quote(channel)}&verify={urllib.parse.quote(verify)}", cookies={"yuki":"True"}).text.replace('AutoLink(xhr.responseText);', 'urlConvertToLink(xhr.responseText);') + getSource('bbs'))
    return res

@cache(seconds=5)
def getCachedBBSAPI(verify, channel):
    return requests.get(f"{url}bbs/api?t={urllib.parse.quote(str(int(time.time()*1000)))}&verify={urllib.parse.quote(verify)}&channel={urllib.parse.quote(channel)}", cookies={"yuki":"True"}).text

@app.get("/bbs/api", response_class=HTMLResponse)
def bbsAPI(request: Request, t: str, channel:Union[str, None]="main", verify: Union[str, None] = "false"):
    return getCachedBBSAPI(verify, channel)

@app.get("/bbs/result")
def write_bbs(request: Request, name: str = "", message: str = "", seed:Union[str, None] = "", channel:Union[str, None]="main", verify:Union[str, None]="false", yuki: Union[str] = Cookie(None)):
    if not(checkCookie(yuki)):
        return redirect("/")
    if 'Google-Apps-Script' in str(request.scope["headers"][1][1]):
        raise UnallowedBot("GASのBotは許可されていません")
      
    params = {
      'name': urllib.parse.quote(name),
      'message': urllib.parse.quote(message),
      'seed': urllib.parse.quote(seed),
      'channel': urllib.parse.quote(channel),
      'verify': urllib.parse.quote(verify),
      'info': urllib.parse.quote(getInfo(request)),
      'serververify': getVerifyCode()
    }
  
    url_querys = ''
    for key, value in params.items():
      url_querys += f'{key}={value}&'

    if url_querys != '':
      url_querys = '?' + url_querys[:-1]
      
    t = requests.get(f"{url}bbs/result" + url_querys, cookies={"yuki": "True"}, allow_redirects=False)
    if t.status_code != 307:
        return HTMLResponse(no_robot_meta_tag + t.text.replace('AutoLink(xhr.responseText);', 'urlConvertToLink(xhr.responseText);') + getSource('bbs'))
        
    return redirect(f"/bbs?name={urllib.parse.quote(name)}&seed={urllib.parse.quote(seed)}&channel={urllib.parse.quote(channel)}&verify={urllib.parse.quote(verify)}")

@cache(seconds=120)
def getCachedBBSHow():
    return requests.get(f"{url}bbs/how").text

@app.get("/bbs/how", response_class=PlainTextResponse)
def view_commonds(request: Request, yuki: Union[str] = Cookie(None)):
    if not(checkCookie(yuki)):
        return redirect("/")
    return getCachedBBSHow()



@app.get("/info", response_class=HTMLResponse)
def viewlist(response: Response, request: Request, yuki: Union[str] = Cookie(None)):
    if not(checkCookie(yuki)):
        return redirect("/")
    response.set_cookie("yuki", "True", max_age=60 * 60 * 24 * 7)
    
    return template("game.html", {"request": request, "Youtube_API": invidious_api.video[0], "Channel_API": invidious_api.channel[0], "comments": invidious_api.comments[0]})

@app.get("/reset", response_class=PlainTextResponse)
def home():
    global url, invidious_api
    url = requests.get('https://raw.githubusercontent.com/yuto1106110/yuto-yuki-youtube-1/main/APItati', headers=getRandomUserAgent()).text.rstrip()
    invidious_api = InvidiousAPI()
    return 'Success'

@app.get("/version", response_class=PlainTextResponse)
def displayVersion():
    return str({'version': version, 'new_instance_version': new_instance_version})

@app.get("/api/update", response_class=PlainTextResponse)
def updateAllAPI():
  global invidious_api
  return str((invidious_api := InvidiousAPI()).info())

@app.get("/api/{api_name}", response_class=PlainTextResponse)
def displayAPI(api_name: str):
  
  match api_name:
    case 'all':
      api_value = invidious_api.info()
        
    case 'video':
      api_value = invidious_api.video
  
    case 'search':
      api_value = invidious_api.search
  
    case 'channel':
      api_value = invidious_api.channel
  
    case 'comments':
      api_value = invidious_api.comments

    case 'playlist':
      api_value = invidious_api.playlist
      
    case _:
      api_value = f'API Name Error: {api_name}'
        
  return str(api_value)
    
@app.get("/api/{api_name}/next", response_class=PlainTextResponse)
def rotateAPI(api_name: str):
  match api_name:
    case 'video':
      updateList(invidious_api.video, invidious_api.video[0])
  
    case 'search':
      updateList(invidious_api.search, invidious_api.search[0])
  
    case 'channel':
      updateList(invidious_api.channel, invidious_api.channel[0])
  
    case 'comments':
      updateList(invidious_api.comments, invidious_api.comments[0])

    case 'playlist':
      updateList(invidious_api.playlist, invidious_api.playlist[0])

    case _:
      return f'API Name Error: {api_name}'
        
  return 'Finish'
    
@app.get("/api/video/check", response_class=PlainTextResponse)
def displayCheckVideo():
    return str(invidious_api.check_video)

@app.get("/api/video/check/toggle", response_class=PlainTextResponse)
def toggleVideoCheck():
    global invidious_api
    invidious_api.check_video = not invidious_api.check_video
    return f'{not invidious_api.check_video} to {invidious_api.check_video}'
  
@app.get("/proxy", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("proxy.html", {"request": request})
      
@app.get("/rammer", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("otoiawase.html", {"request": request})
  
@app.get("/shadow", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("shadow.html", {"request": request})

@app.get("/inbox", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("inbox.html", {"request": request})
  
@app.get("/help", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("help.html", {"request": request})
  
@app.get("/proxypage", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("game.html", {"request": request})

@app.get("/url", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("url.html", {"request": request})

@app.get("/light", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("light.html", {"request": request})
@app.get("/sitsumon", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("otoiawase.html", {"request": request})
@app.get("/news", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("news.html", {"request": request})
@app.get("/space", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("space.html", {"request": request})
@app.get("/update", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("update.html", {"request": request})
@app.get("/others", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("others.html", {"request": request})
@app.get("/qanda", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("Q&A.html", {"request": request})
@app.get("/1v1lol", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("1v1lol.html", {"request": request})
@app.get("/drive", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("drive.html", {"request": request})
@app.get("/paper", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("paper.html", {"request": request})
@app.get("/snow", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("snow.html", {"request": request})
@app.get("/2048", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("block.html", {"request": request})
@app.get("/ose", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("ose.html", {"request": request})
@app.get("/game", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("proxy.html", {"request": request})
@app.get("/and", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("android.html", {"request": request})
@app.get("/cone", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("cone.html", {"request": request})
@app.get("/usa", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("usa.html", {"request": request})
@app.get("/chat", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("chat.html", {"request": request})
@app.get("/ball", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("ball.html", {"request": request})
@app.get("/history", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("history.html", {"request": request})
@app.get("/bj", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("bj.html", {"request": request})
@app.get("/tools", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("tools.html", {"request": request})
@app.get("/settings", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("settings.html", {"request": request})
@app.get("/re", response_class=HTMLResponse)
def list_page(response: Response, request: Request):
    return template("re.html", {"request": request})


@app.exception_handler(500)
def error500(request: Request, __):
    return template("error.html", {"request": request, "context": '500 Internal Server Error'}, status_code=500)
  
@app.exception_handler(404)
def error404(request: Request, __):
    return template("error.html", {"request": request, "context": '404 Error、あれれ'}, status_code=404)


@app.exception_handler(APITimeoutError)
def apiWait(request: Request, exception: APITimeoutError):
    return template("apiTimeout.html", {"request": request}, status_code=504)

@app.exception_handler(UnallowedBot)
def returnToUnallowedBot(request: Request, exception: UnallowedBot):
    return template("error.html", {"request": request, "context": '403 Forbidden'}, status_code=403)
