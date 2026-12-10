from __future__ import annotations
from typing import Union
from osu import AsynchronousClient, LegacyScore, SoloScore

from backend_utils.log_handler import LogHandler


class OsuAPI_Handler:
    def __init__(self, log_handler: LogHandler, osu_client: AsynchronousClient) -> None:
        self.log_handler = log_handler
        self.osu_client = osu_client

    async def get_top_play_info(self, top_play_id: int):
        top_play: Union[
            LegacyScore, SoloScore
        ] = await self.osu_client.get_score_by_id_only(top_play_id)
        beatmapset = top_play.beatmapset
        beatmap = top_play.beatmap
        if beatmap and beatmapset:
            title = f"{beatmapset.artist} - {beatmapset.title} [{beatmap.version}] [{beatmap.difficulty_rating:.2f}★]"
            map_url = f"https://osu.ppy.sh/b/{beatmap.id}"
            stats = self._normalize_stats(top_play)
            stats["title"] = title
            stats["map_url"] = map_url
            stats["cover_url"] = beatmapset.covers.list_2x
            result2 = await self.get_player_info(top_play)
            return stats | result2
        else:
            return None

    def _normalize_stats(self, play: SoloScore | LegacyScore) -> dict:
        """Unifies Lazer (SoloScore) and Stable (LegacyScore) data structures."""
        is_lazer = isinstance(play, SoloScore)

        if is_lazer:
            return {
                "date": play.ended_at,
                "score": play.total_score,
                "accuracy": play.accuracy * 100,
                "mods": [m.mod.value for m in play.mods],
                "combo": play.max_combo,
                "pp": play.pp if play.pp else 0,
                "misses": getattr(play.statistics, "miss", 0),
                "rank": play.rank.name,
            }
        else:
            return {
                "date": play.created_at,
                "score": play.score,
                "accuracy": play.accuracy * 100,
                "mods": [m.value for m in play.mods],
                "combo": play.max_combo,
                "pp": play.pp if play.pp else 0,
                "misses": play.statistics.count_miss,
                "rank": play.rank.name,
            }

    async def get_player_info(self, play: SoloScore | LegacyScore):
        user = await self.ensure_full_user(play.user)
        result = {}
        result["total_pp"] = user.statistics.pp
        result["g_rank"] = (
            f"#{user.statistics.global_rank}" if user.statistics.global_rank else "-"
        )
        result["c_code"] = user.country_code
        result["c_rank"] = user.statistics.country_rank
        result["username"] = user.username
        result["user_avatar_url"] = user.avatar_url
        return result

    async def ensure_full_user(self, user):
        if user.statistics is None or user.country_code is None:
            try:
                return await self.osu_client.get_user(user.id, mode="osu")
            except Exception as e:
                print(f"Renderer Error: Could not fetch full user: {e}")
                return user
        return user
