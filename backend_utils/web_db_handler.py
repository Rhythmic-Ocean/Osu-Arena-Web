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
from .enums.tables_internals import ChallengeUserColumn


class WebDatabaseHandler:
    def __init__(self, log_handler, supabase_client):
        self.log_handler = log_handler
        self.supabase_client = supabase_client

        #  Caching differnt leaderboards
        self._cache: dict[str, tuple[float, dict[str, Any]]] = {}
        self.CACHE_TTL = 60  # Cache leaderboards for 60 seconds

    async def fetch_table_data(self, league_name: str) -> dict[str, Any]:
        """|coro|
        Global router that maps a string identifier to the correct database fetcher.
        Includes a 60-second in-memory cache to prevent Supabase RPC spam on page loads.
        """
        now = time.time()

        # Checking if we have fresh data in the cache
        if league_name in self._cache:
            cached_time, cached_data = self._cache[league_name]
            if now - cached_time < self.CACHE_TTL:
                return cached_data

        # If not cached, figure out which function to call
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
                LeagueColumn.OSU_ID,
                LeagueColumn.INITIAL_PP,
                LeagueColumn.CURRENT_PP,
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
                .limit(15)
                .execute()
            )
            rows = response.data if response and response.data else []
            # Injecting rank index
            for idx, row in enumerate(rows, start=1):
                row["rank"] = idx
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
            point_type,
        ]
        try:
            response = (
                await self.supabase_client.table(TableMiscellaneous.DISCORD_OSU)
                .select(", ".join(query_selector))
                .limit(15)
                .order(point_type, desc=True)
                .execute()
            )
            rows = response.data if response and response.data else []
            for idx, row in enumerate(rows, start=1):
                row["rank"] = idx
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
                RivalsColumn.CHALLENGED,
                f"challenged_osu_id:{TablesRivals.CHALLENGED}!{RivalsColumn.CHALLENGE_ID}({TableMiscellaneous.DISCORD_OSU}!{ChallengeUserColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID}))",
                RivalsColumn.CHALLENGER_STATS,
                RivalsColumn.CHALLENGED_STATS,
                RivalsColumn.FOR_PP,
            ]
        else:
            query_selector = [
                RivalsColumn.LEAGUE,
                RivalsColumn.CHALLENGER,
                f"challenger_osu_id:{TablesRivals.CHALLENGER}!{RivalsColumn.CHALLENGE_ID}({TableMiscellaneous.DISCORD_OSU}!{ChallengeUserColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID}))",
                RivalsColumn.CHALLENGED,
                f"challenged_osu_id::{TablesRivals.CHALLENGED}!{RivalsColumn.CHALLENGE_ID}({TableMiscellaneous.DISCORD_OSU}!{ChallengeUserColumn.DISCORD_ID}({DiscordOsuColumn.OSU_ID}))",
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
                }
                formatted_data.append(new_row)
            return formatted_data
        except Exception as error:
            await self.log_handler.report_error(
                "WebDatabaseHandler.get_rivals_table()", error
            )
            return []

    async def get_player(self, discord_id: int) -> dict[str, Any] | None:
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
                # Sync the league table to ensure latest rankings/pp_change
                try:
                    await self.supabase_client.rpc(
                        "sync_table_pp", {"tbl_name": league_name}
                    ).execute()
                except Exception as sync_error:
                    await self.log_handler.report_error(
                        f"DatabaseHandler.get_player(sync_table_pp={league_name})",
                        sync_error,
                        "Failed to sync PP values during profile fetch.",
                    )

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
