import time
import xml.etree.ElementTree as ET
import aiohttp
from quart import jsonify
from quart.views import MethodView
from load_env import ENV

YOUTUBE_CHANNEL_ID = ENV.YOUTUBE_CHANNEL_ID
RSS_URL = ENV.RSS_URL
# setting cache timer and duration
_yt_cache = {"timestamp": 0, "videos": []}
CACHE_TTL = 1800


class LatestVideosAPI(MethodView):
    async def get(self):
        now = time.time()
        # if it's been less than 30 mins of last cache and there's some stuff left in cache return whatever's cached
        # if not, regrab the latest yt vid data
        if now - _yt_cache["timestamp"] < CACHE_TTL and _yt_cache["videos"]:
            return jsonify({"videos": _yt_cache["videos"]})

        # fetching raw XML response async
        async with aiohttp.ClientSession() as session:
            async with session.get(RSS_URL) as resp:
                xml_text = await resp.text()

        # Parsing raw XML and sending it to frontend as proper json
        # grabbing parsed XML tree's root
        root = ET.fromstring(xml_text)
        ns = {
            "atom": "http://www.w3.org/2005/Atom",
            "yt": "http://www.youtube.com/xml/schemas/2015",
        }

        # iterating thru 4 latest video entries and populating video list
        videos = []
        for entry in root.findall("atom:entry", ns)[:4]:
            video_id = entry.find("yt:videoId", ns).text
            title = entry.find("atom:title", ns).text
            published = entry.find("atom:published", ns).text
            videos.append(
                {
                    "id": video_id,
                    "title": title,
                    "url": f"https://www.youtube.com/watch?v={video_id}",
                    "thumbnail": f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg",
                    "published": published,
                }
            )

        # resetting cache timer
        _yt_cache["timestamp"] = now
        _yt_cache["videos"] = videos

        # return json
        return jsonify({"videos": videos})
