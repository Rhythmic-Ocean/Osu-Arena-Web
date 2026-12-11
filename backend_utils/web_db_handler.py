import asyncio
import time
from typing import Any
from backend_utils.enums import (
    RivalsColumn,
    LeagueColumn,
    TablesLeagues,
    TablesPoints,
    TablesRivals,
    ChallengeStatus,
    TableMiscellaneous,
    DiscordOsuColumn,
)
from backend_utils.enums.status import FuncStatus
from backend_utils.log_handler import LogHandler
from .enums.tables_internals import ChallengeUserColumn


class WebDatabaseHandler:
    def __init__(self, log_handler: LogHandler, supabase_client):
        self.log_handler = log_handler
        self.supabase_client = supabase_client

        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}
        self.CACHE_TTL = 60  # Cache leaderboards for 60 seconds

    async def fetch_table_data(self, league_name: str) -> dict[str, Any]:
        """|coro|
        Global router that maps a string identifier to the correct database fetcher.
        Includes a 60-second in-memory cache to prevent Supabase RPC spam on page loads.
        """
        now = time.time()

        if league_name in self._cache:
            cached_time, cached_data = self._cache[league_name]
            if now - cached_time < self.CACHE_TTL:
                return cached_data

        result_data = None
        league_values = [t.value for t in TablesLeagues]
        point_values = [t.value for t in TablesPoints]

        if league_name in league_values:
            rows = await self.get_current_league_table(league_name)
            result_data = {"title": league_name.capitalize(), "rows": rows}

        elif league_name in point_values:
            if league_name == TablesPoints.S_POINTS.value:
                column_name = DiscordOsuColumn.SEASONAL_POINTS
                title = "Seasonal Points"
            else:
                column_name = DiscordOsuColumn.POINTS
                title = "Universal Points"

            rows = await self.get_current_points(column_name)
            result_data = {"title": title, "rows": rows}

        else:
            # Fallback for Rivals
            rows = await self.get_rivals_table(ChallengeStatus.UNFINISHED)
            result_data = {"title": "Rivals", "rows": rows}

        # Save to cache and return
        self._cache[league_name] = (now, result_data)
        return result_data

    async def get_current_league_table(self, league: str) -> list[dict[str, Any]]:
        """|coro|
        Retrieves the current standings for a specific league as JSON dictionaries.

        This method first triggers a remote procedure call (``sync_table_pp``)
        to ensure all player performance points are up-to-date, and then
        fetches the sorted league data.

        Parameters
        -----------
        league : class:`str`
            The name of the league table to retrieve (e.g., "silver", "gold").

        Returns
        -----------
        list[dict[str, Any]]
            A list of dictionaries representing the rows.
            Returns ``[]`` if the synchronization or fetch fails.
        """
        try:
            await self.supabase_client.rpc(
                "sync_table_pp", {"tbl_name": league}
            ).execute()
        except Exception as error:
            await self.log_handler.report_error(
                f"WebDatabaseHandler.get_current_league_table({league})",
                error,
                "Failed to sync PP values.",
            )
            return []

        query_selector = ", ".join(
            [
                LeagueColumn.OSU_USERNAME,
                f"osu_id:{TableMiscellaneous.DISCORD_OSU}!{LeagueColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID})",
                LeagueColumn.INITIAL_PP,
                LeagueColumn.CURRENT_PP,
                LeagueColumn.DISCORD_ID,
                LeagueColumn.PP_CHANGE,
                LeagueColumn.PERCENTAGE_CHANGE,
                LeagueColumn.II,
            ]
        )

        try:
            response = (
                await self.supabase_client.table(league)
                .select(query_selector)
                .order(LeagueColumn.PP_CHANGE, desc=True)
                .execute()
            )
            rows = response.data if response and response.data else []
            # Injecting rank index
            for idx, row in enumerate(rows, start=1):
                row["rank"] = idx
                row["osu_id"] = row["osu_id"]["osu_id"]
                if row.get(DiscordOsuColumn.DISCORD_ID) is not None:
                    row[DiscordOsuColumn.DISCORD_ID] = str(
                        row[DiscordOsuColumn.DISCORD_ID]
                    )

                if row.get(DiscordOsuColumn.OSU_ID) is not None:
                    row[DiscordOsuColumn.OSU_ID] = str(row[DiscordOsuColumn.OSU_ID])
            return rows
        except Exception as error:
            await self.log_handler.report_error(
                f"WebDatabaseHandler._fetch_league_data({league})", error
            )
            return []

    async def get_current_points(self, point_type: str) -> list[dict[str, Any]]:
        """|coro|
        Retrieves the top 15 players for (Universal/Seasonal) point category as JSON dictionaries.

        Parameters
        -----------
        point_type : class:`str`
            The database column name of the point type to retrieve.

        Returns
        -----------
        list[dict[str, Any]]
            A list of dictionaries representing the rows.
            Returns ``[]`` if no data is found or on error.
        """
        query_selector = [
            DiscordOsuColumn.OSU_USERNAME,
            DiscordOsuColumn.OSU_ID,
            DiscordOsuColumn.LEAGUE,
            DiscordOsuColumn.CURRENT_PP,
            DiscordOsuColumn.DISCORD_ID,
            point_type,
        ]
        try:
            response = (
                await self.supabase_client.table(TableMiscellaneous.DISCORD_OSU)
                .select(", ".join(query_selector))
                .order(point_type, desc=True)
                .execute()
            )
            rows = response.data if response and response.data else []
            for idx, row in enumerate(rows, start=1):
                row["rank"] = idx
                if row.get(DiscordOsuColumn.DISCORD_ID) is not None:
                    row[DiscordOsuColumn.DISCORD_ID] = str(
                        row[DiscordOsuColumn.DISCORD_ID]
                    )

                if row.get(DiscordOsuColumn.OSU_ID) is not None:
                    row[DiscordOsuColumn.OSU_ID] = str(row[DiscordOsuColumn.OSU_ID])
            return rows
        except Exception as e:
            await self.log_handler.report_error(
                "WebDatabaseHandler.get_current_points()", e
            )
            return []

    async def get_rivals_table(self, status: str) -> list[dict[str, Any]]:
        """|coro|
        Retrieves the rivals table filtered by challenge status as JSON dictionaries.

        Parameters
        -----------
        status : class:`str`
            The status to filter by (e.g., ``ChallengeStatus.UNFINISHED``).

        Returns
        -----------
        list[dict[str, Any]]
            A list of dictionaries representing the formatted row data.
            Returns ``[]`` on failure or if no data is found.
        """
        try:
            await self.supabase_client.rpc("sync_rivals").execute()
        except Exception as error:
            await self.log_handler.report_error(
                "WebDatabaseHandler.get_rivals_table()",
                error,
                "Failed running postgres function : sync_rivals()",
            )
            return []

        if status == ChallengeStatus.UNFINISHED:
            query_selector = [
                RivalsColumn.LEAGUE,
                RivalsColumn.CHALLENGER,
                f"challenger_osu_id:{TablesRivals.CHALLENGER}!{RivalsColumn.CHALLENGE_ID}({TableMiscellaneous.DISCORD_OSU}!{ChallengeUserColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID}))",
                f"challenger_discord_id:{TablesRivals.CHALLENGER}!{RivalsColumn.CHALLENGE_ID}({ChallengeUserColumn.DISCORD_ID})",
                RivalsColumn.CHALLENGED,
                f"challenged_osu_id:{TablesRivals.CHALLENGED}!{RivalsColumn.CHALLENGE_ID}({TableMiscellaneous.DISCORD_OSU}!{ChallengeUserColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID}))",
                f"challenged_discord_id:{TablesRivals.CHALLENGED}!{RivalsColumn.CHALLENGE_ID}({ChallengeUserColumn.DISCORD_ID})",
                RivalsColumn.CHALLENGER_STATS,
                RivalsColumn.CHALLENGED_STATS,
                RivalsColumn.FOR_PP,
            ]
        else:
            query_selector = [
                RivalsColumn.LEAGUE,
                RivalsColumn.CHALLENGER,
                f"challenger_osu_id:{TablesRivals.CHALLENGER}!{RivalsColumn.CHALLENGE_ID}({TableMiscellaneous.DISCORD_OSU}!{ChallengeUserColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID}))",
                f"challenger_discord_id:{TablesRivals.CHALLENGER}!{RivalsColumn.CHALLENGE_ID}({ChallengeUserColumn.DISCORD_ID})",
                RivalsColumn.CHALLENGED,
                f"challenged_osu_id:{TablesRivals.CHALLENGED}!{RivalsColumn.CHALLENGE_ID}({TableMiscellaneous.DISCORD_OSU}!{ChallengeUserColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID}))",
                f"challenged_discord_id:{TablesRivals.CHALLENGED}!{RivalsColumn.CHALLENGE_ID}({ChallengeUserColumn.DISCORD_ID})",
                RivalsColumn.WINNER,
                RivalsColumn.FOR_PP,
            ]

        try:
            response = (
                await self.supabase_client.table(TablesRivals.RIVALS)
                .select(", ".join(query_selector))
                .eq(RivalsColumn.CHALLENGE_STATUS, status)
                .execute()
            )
            formatted_data = []
            for row in response.data:
                challenger_osu_id = (
                    row.get("challenger_osu_id", {})
                    .get(f"{TableMiscellaneous.DISCORD_OSU}", {})
                    .get(f"{DiscordOsuColumn.OSU_ID}")
                )
                challenged_osu_id = (
                    row.get("challenged_osu_id", {})
                    .get(f"{TableMiscellaneous.DISCORD_OSU}", {})
                    .get(f"{DiscordOsuColumn.OSU_ID}")
                )
                challenger_discord_id = row.get("challenger_discord_id", {}).get(
                    f"{ChallengeUserColumn.DISCORD_ID}"
                )
                challenged_discord_id = row.get("challenged_discord_id", {}).get(
                    f"{ChallengeUserColumn.DISCORD_ID}"
                )
                new_row = {
                    "league": row.get("league"),
                    "challenger": row.get("challenger"),
                    "challenged": row.get("challenged"),
                    "challenger_stats": row.get("challenger_stats"),
                    "challenged_stats": row.get("challenged_stats"),
                    "for_pp": row.get("for_pp"),
                    "winner": row.get("winner"),  # Only present if finished
                    "challenger_osu_id": challenger_osu_id,
                    "challenged_osu_id": challenged_osu_id,
                    "challenger_discord_id": str(challenger_discord_id),
                    "challenged_discord_id": str(challenged_discord_id),
                }
                formatted_data.append(new_row)
            return formatted_data
        except Exception as error:
            await self.log_handler.report_error(
                "WebDatabaseHandler.get_rivals_table()", error
            )
            return []

    async def get_player(self, discord_id: int) -> dict[str, Any] | None | FuncStatus:
        """|coro|
        Retrieves a user's full profile including stats from both the main
        'discord_osu' table and their specific league table.

        Parameters
        -----------
        discord_id : :class:`int`
            The Discord ID of the user to retrieve.

        Returns
        -----------
        :class:`dict`[:class:`str`, :class:`Any`] | None | :class:`FuncStatus`
            A dictionary containing the full player profile if successful.
            Returns ``None`` if the player is not found in the main table.
        """
        query_selector = [
            DiscordOsuColumn.OSU_USERNAME,
            DiscordOsuColumn.CURRENT_PP,
            DiscordOsuColumn.LEAGUE,
            DiscordOsuColumn.POINTS,
            DiscordOsuColumn.CREATED_AT,
            DiscordOsuColumn.SEASONAL_POINTS,
            DiscordOsuColumn.GLOBAL_RANK,
            DiscordOsuColumn.TOP_PLAY_MAP,
            DiscordOsuColumn.TOP_PLAY_PP,
            DiscordOsuColumn.II,
            DiscordOsuColumn.OSU_ID,
        ]
        try:
            response = (
                await self.supabase_client.table(TableMiscellaneous.DISCORD_OSU)
                .select(", ".join(query_selector))
                .eq(DiscordOsuColumn.DISCORD_ID, discord_id)
                .maybe_single()
                .execute()
            )

            if response and response.data:
                league_name = response.data[DiscordOsuColumn.LEAGUE]

                league_data = await self._get_player_from_league(
                    league_name,
                    discord_id,
                    response.data[DiscordOsuColumn.OSU_USERNAME],
                )

                if isinstance(league_data, dict):
                    # Merge data from both tables
                    profile_data = response.data.copy()
                    profile_data.update(league_data)

                    # Get rankings
                    profile_data["league_rank"] = await self.get_league_rank(
                        response.data[DiscordOsuColumn.LEAGUE],
                        league_data[LeagueColumn.PP_CHANGE],
                    )
                    profile_data["points_rank"] = await self.get_seasonal_points_rank(
                        response.data[DiscordOsuColumn.SEASONAL_POINTS]
                    )
                    profile_data[
                        "universal_points_rank"
                    ] = await self.get_universal_points_rank(
                        response.data[DiscordOsuColumn.POINTS]
                    )

                    return profile_data

                return league_data

            return None

        except Exception as error:
            await self.log_handler.report_error(
                "DatabaseHandler.get_player()",
                error,
                f"Error checking player <@{discord_id}>",
            )
            return None

    async def _get_player_from_league(
        self, league_table: str, discord_id: int, osu_username: str
    ) -> dict[str, Any] | FuncStatus:
        """|coro|
        Retrieves a user's specific data from a league table.

        Parameters
        -----------
        league_table : :class:`str`
            The name of the league table.
        discord_id : :class:`int`
            The user's Discord ID.
        osu_username : :class:`str`
            The user's osu! username.

        Returns
        -----------
        :class:`dict`[:class:`str`, :class:`Any`] | :class:`FuncStatus`
            The user's league-specific data, or FuncStatus.ERROR if not found.
        """
        query_selector = [
            LeagueColumn.INITIAL_PP,
            LeagueColumn.PP_CHANGE,
            LeagueColumn.II,
        ]
        try:
            response = (
                await self.supabase_client.table(league_table)
                .select(", ".join(query_selector))
                .eq(LeagueColumn.DISCORD_ID, discord_id)
                .maybe_single()
                .execute()
            )

            if response and response.data:
                return response.data

            raise Exception(
                f"Data Integrity Error: User <@{discord_id}> exists in 'discord_osu' "
                f"but is missing from league table '{league_table}'."
            )

        except Exception as error:
            await self.log_handler.report_error(
                "DatabaseHandler._get_player_from_league()", error
            )
            return FuncStatus.ERROR

    async def get_league_rank(self, league_table: str, pp_change: int) -> int:
        """|coro|
        Calculates the player's rank within their league based on pp_change.

        Parameters
        -----------
        league_table : :class:`str`
            The name of the league table (e.g., 'gold', 'silver').
        pp_change : :class:`int`
            The player's current seasonal pp_change.

        Returns
        -----------
        :class:`int`
            The 1-based rank (e.g., 1 for top, 2 for second).
        """
        try:
            response = await (
                self.supabase_client.table(league_table)
                .select("*", count="exact", head=True)
                .gt(LeagueColumn.PP_CHANGE, pp_change)
                .execute()
            )
            return (response.count if response.count is not None else 0) + 1
        except Exception as error:
            await self.log_handler.report_error(
                "DatabaseHandler.get_league_rank()", error
            )
            return 0

    async def get_seasonal_points_rank(self, seasonal_points: int) -> int:
        """|coro|
        Calculates the player's rank across all players based on seasonal_points.

        Parameters
        -----------
        seasonal_points : :class:`int`
            The player's current seasonal points.

        Returns
        -----------
        :class:`int`
            The 1-based rank (e.g., 1 for top, 2 for second).
        """
        try:
            response = await (
                self.supabase_client.table(TableMiscellaneous.DISCORD_OSU)
                .select("*", count="exact", head=True)
                .gt(DiscordOsuColumn.SEASONAL_POINTS, seasonal_points)
                .execute()
            )
            return (response.count if response.count is not None else 0) + 1
        except Exception as error:
            await self.log_handler.report_error(
                "DatabaseHandler.get_seasonal_points_rank()", error
            )
            return 0

    async def get_universal_points_rank(self, points: int) -> int:
        """|coro|
        Calculates the player's rank across all players based on total points.

        Parameters
        -----------
        points : :class:`int`
            The player's current total (universal) points.

        Returns
        -----------
        :class:`int`
            The 1-based rank (e.g., 1 for top, 2 for second).
        """
        try:
            response = await (
                self.supabase_client.table(TableMiscellaneous.DISCORD_OSU)
                .select("*", count="exact", head=True)
                .gt(DiscordOsuColumn.POINTS, points)
                .execute()
            )
            return (response.count if response.count is not None else 0) + 1
        except Exception as error:
            await self.log_handler.report_error(
                "DatabaseHandler.get_universal_points_rank()", error
            )
            return 0

    async def get_top_play(self, discord_id: int):
        try:
            response = (
                await self.supabase_client.table(TableMiscellaneous.DISCORD_OSU)
                .select(
                    f"{DiscordOsuColumn.TOP_PLAY_ID}, {DiscordOsuColumn.POINTS_EARNED_FROM_TOP_PLAY}, {DiscordOsuColumn.OSU_ID}"
                )
                .eq(DiscordOsuColumn.DISCORD_ID, discord_id)
                .execute()
            )
            return response.data
        except Exception as error:
            await self.log_handler.report_error(
                "DatabaseHandler.get_universal_points_rank()", error
            )
            return 0

    async def _fetch_league_info(
        self, league_name: str, discord_id: int, osu_username: str
    ):
        try:
            await self.supabase_client.rpc(
                "sync_table_pp", {"tbl_name": league_name}
            ).execute()
        except Exception as sync_error:
            await self.log_handler.report_error(
                f"WebDatabaseHandler.get_user_profile(sync_table_pp={league_name})",
                sync_error,
                "Failed to sync PP values during profile fetch.",
            )

        league_data = await self._get_player_from_league(
            league_name, discord_id, osu_username
        )
        if not isinstance(league_data, dict):
            raise Exception(
                f"Data Integrity Error: User <@{discord_id}> exists in 'discord_osu' "
                f"but is missing from league table '{league_name}'."
            )

        league_rank = await self.get_league_rank(
            league_name, league_data[LeagueColumn.PP_CHANGE]
        )
        return league_data, league_rank

    async def get_user_profile(self, discord_id: int):
        query_selector = [
            DiscordOsuColumn.OSU_ID,
            DiscordOsuColumn.OSU_USERNAME,
            DiscordOsuColumn.LEAGUE,
            DiscordOsuColumn.FUTURE_LEAGUE,
            DiscordOsuColumn.GLOBAL_RANK,
            DiscordOsuColumn.CURRENT_PP,
            DiscordOsuColumn.DISCORD_USERNAME,
            DiscordOsuColumn.II,
            DiscordOsuColumn.POINTS,
            DiscordOsuColumn.SEASONAL_POINTS,
        ]
        try:
            response = (
                await self.supabase_client.table(TableMiscellaneous.DISCORD_OSU)
                .select(", ".join(query_selector))
                .eq(DiscordOsuColumn.DISCORD_ID, discord_id)
                .maybe_single()
                .execute()
            )
            if not (response and response.data):
                raise Exception(f"User <@{discord_id}> not found in 'discord_osu'.")

            data = response.data
            league_name = data[DiscordOsuColumn.LEAGUE]

            # Run the league chain concurrently with both point-rank queries
            (
                (league_data, league_rank),
                points_rank,
                universal_points_rank,
            ) = await asyncio.gather(
                self._fetch_league_info(
                    league_name, discord_id, data[DiscordOsuColumn.OSU_USERNAME]
                ),
                self.get_seasonal_points_rank(data[DiscordOsuColumn.SEASONAL_POINTS]),
                self.get_universal_points_rank(data[DiscordOsuColumn.POINTS]),
            )

            profile_data = data.copy()
            profile_data.update(league_data)
            profile_data["league_rank"] = league_rank
            profile_data["points_rank"] = points_rank
            profile_data["universal_points_rank"] = universal_points_rank

            return profile_data

        except Exception as error:
            await self.log_handler.report_error(
                "DatabaseHandler.get_player()",
                error,
                f"Error checking player <@{discord_id}>",
            )
            raise ValueError(
                "Failed at DatabaseHandler.get_player(), see logs for more"
            )

    async def get_player_rivals(self, osu_username: str) -> dict[str, Any]:
        quoted_username = f'"{osu_username}"'

        query_selector = ", ".join(
            [
                RivalsColumn.LEAGUE,
                RivalsColumn.CHALLENGE_STATUS,
                RivalsColumn.CHALLENGER,
                f"challenger_osu_id:{TablesRivals.CHALLENGER}!{RivalsColumn.CHALLENGE_ID}({TableMiscellaneous.DISCORD_OSU}!{ChallengeUserColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID}))",
                f"challenger_discord_id:{TablesRivals.CHALLENGER}!{RivalsColumn.CHALLENGE_ID}({ChallengeUserColumn.DISCORD_ID})",
                RivalsColumn.CHALLENGED,
                f"challenged_osu_id:{TablesRivals.CHALLENGED}!{RivalsColumn.CHALLENGE_ID}({TableMiscellaneous.DISCORD_OSU}!{ChallengeUserColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID}))",
                f"challenged_discord_id:{TablesRivals.CHALLENGED}!{RivalsColumn.CHALLENGE_ID}({ChallengeUserColumn.DISCORD_ID})",
                RivalsColumn.CHALLENGER_STATS,
                RivalsColumn.CHALLENGED_STATS,
                RivalsColumn.WINNER,
                RivalsColumn.FOR_PP,
            ]
        )

        try:
            response = (
                await self.supabase_client.table(TablesRivals.RIVALS)
                .select(query_selector)
                .or_(
                    f"{RivalsColumn.CHALLENGER}.ilike.{quoted_username},{RivalsColumn.CHALLENGED}.ilike.{quoted_username}"
                )
                .execute()
            )

            data = response.data or []
            finished = 0
            wins = 0
            formatted_data = []

            for row in data:
                winner = row.get(RivalsColumn.WINNER)
                if winner is not None:
                    finished += 1
                    if winner.lower() == osu_username.lower():
                        wins += 1

                challenger_osu_id = (
                    (row.get("challenger_osu_id") or {})
                    .get(f"{TableMiscellaneous.DISCORD_OSU}", {})
                    .get(f"{DiscordOsuColumn.OSU_ID}")
                )
                challenged_osu_id = (
                    (row.get("challenged_osu_id") or {})
                    .get(f"{TableMiscellaneous.DISCORD_OSU}", {})
                    .get(f"{DiscordOsuColumn.OSU_ID}")
                )
                challenger_discord_id = (row.get("challenger_discord_id") or {}).get(
                    f"{ChallengeUserColumn.DISCORD_ID}"
                )
                challenged_discord_id = (row.get("challenged_discord_id") or {}).get(
                    f"{ChallengeUserColumn.DISCORD_ID}"
                )

                formatted_data.append(
                    {
                        "league": row.get(RivalsColumn.LEAGUE),
                        "challenge_status": row.get(RivalsColumn.CHALLENGE_STATUS),
                        "challenger": row.get(RivalsColumn.CHALLENGER),
                        "challenged": row.get(RivalsColumn.CHALLENGED),
                        "challenger_stats": row.get(RivalsColumn.CHALLENGER_STATS),
                        "challenged_stats": row.get(RivalsColumn.CHALLENGED_STATS),
                        "for_pp": row.get(RivalsColumn.FOR_PP),
                        "winner": winner,
                        "challenger_osu_id": str(challenger_osu_id)
                        if challenger_osu_id is not None
                        else None,
                        "challenged_osu_id": str(challenged_osu_id)
                        if challenged_osu_id is not None
                        else None,
                        "challenger_discord_id": str(challenger_discord_id)
                        if challenger_discord_id is not None
                        else None,
                        "challenged_discord_id": str(challenged_discord_id)
                        if challenged_discord_id is not None
                        else None,
                    }
                )

            return {
                "rows": formatted_data,
                "wins": wins,
                "loss": finished - wins,
            }

        except Exception as error:
            await self.log_handler.report_error(
                "WebDatabaseHandler.get_player_rivals()",
                error,
                f"Failed to fetch rivals for player: {osu_username}",
            )
            raise ValueError("Failed to fetch player's rivals")
