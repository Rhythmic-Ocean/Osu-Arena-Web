import sys
from quart import request, session, jsonify
from quart.views import MethodView
from itsdangerous import URLSafeSerializer

from load_env import ENV
from backend_utils.enums.status import FuncStatus
from backend_utils.enums.tables_internals import DiscordOsuColumn
from .web_helper import WebHelper

LEAGUE_MODES = {
    1000: "master",
    3000: "elite",
    10000: "diamond",
    30000: "platinum",
    80000: "gold",
    150000: "silver",
    250000: "bronze",
    sys.maxsize: "novice",
}


class AuthCallbackAPI(MethodView):
    def __init__(self, get_helper_func):
        self.get_helper = get_helper_func
        self.serializer = URLSafeSerializer(ENV.SEC_KEY)

    async def post(self):
        body = await request.get_json()
        load = body.get("state")
        code = body.get("code")

        if not load or not code:
            return jsonify(
                {"error": "missing_params", "message": "Missing state or code"}
            ), 400

        helper: WebHelper = await self.get_helper()

        # 1. Validate the encrypted state from Discord
        state_data, status_code = await self._validate_state(helper, load)
        if status_code != 200:
            return jsonify(state_data), status_code

        discord_id = state_data["discord_id"]
        discord_name = state_data["discord_name"]

        # 2. Check if this Discord user is already linked
        existing_data, status_code = await self._check_existing_user(helper, discord_id)
        if status_code != 200 or existing_data.get("authenticated"):
            # Either an error occurred, or they are successfully logged in via existing account
            return jsonify(existing_data), status_code

        # 3. Process new account link with osu! API
        link_data, status_code = await self._link_new_user(
            helper, code, discord_id, discord_name
        )
        return jsonify(link_data), status_code

    async def _validate_state(self, helper: WebHelper, load: str):
        try:
            data = self.serializer.loads(load)
            discord_name = data.get("user_name")
            discord_id = data.get("user_id")
            created_at = data.get("created_at")
        except Exception as e:
            await helper.log_handler.report_error("HomeView Decrypt", e)
            return {
                "error": "invalid_state",
                "message": "Invalid state token. It may have been tampered with.",
            }, 400

        validity = await helper.load_validity(discord_id, created_at)

        if validity == FuncStatus.BAD_REQ:
            return {
                "error": "bad_request",
                "message": "Invalid authentication request parameters.",
            }, 400

        if validity == FuncStatus.TOO_LATE:
            return {
                "error": "expired",
                "message": "This login link has expired. Please run /link in Discord to generate a new one.",
            }, 410

        return {"discord_id": validity, "discord_name": discord_name}, 200

    async def _check_existing_user(self, helper: WebHelper, discord_id: int):
        entry = await helper.search_and_find(discord_id)

        if entry in (FuncStatus.ERROR, FuncStatus.BAD_REQ):
            return {
                "error": "database_error",
                "message": "Failed to fetch user data from the database.",
            }, 500

        if entry:
            avatar_url = (
                entry.get("avatar_url") or f"https://a.ppy.sh/{entry['osu_id']}"
            )
            session["user_data"] = {
                "osu_username": entry["osu_username"],
                "pp": entry["initial_pp"],
                "league": entry["league"],
                "osu_id": entry["osu_id"],
                "avatar_url": avatar_url,
                "msg": "You already have a linked account. Contact admin to change it.",
            }
            return {"authenticated": True, "user": session["user_data"]}, 200

        # Return 200 but authenticated=False so post() knows to proceed to _link_new_user
        return {"authenticated": False}, 200

    async def _link_new_user(
        self, helper: WebHelper, code: str, discord_id: int, discord_name: str
    ):
        try:
            response = await helper.get_osu_user(code, discord_id)

            if response in (FuncStatus.ERROR, FuncStatus.BAD_REQ):
                return {
                    "error": "osu_api_error",
                    "message": "Failed to retrieve user profile from osu! API.",
                }, 502

            osu_id = response[DiscordOsuColumn.OSU_ID]

            # Prevent a different Discord user from stealing an already-linked osu! account
            check_ouser = await helper.check_ouser_existence(osu_id)
            if check_ouser == FuncStatus.ERROR:
                return {
                    "error": "database_error",
                    "message": "Error verifying duplicate osu! accounts.",
                }, 500

            if check_ouser:
                redundant_discord_id = check_ouser
                error = Exception("Duplicate connection detected")
                await helper.log_handler.report_error(
                    "HomeView._link_new_user()",
                    error,
                    f"<@{discord_id}> tried authenticating with osu_account : {response[DiscordOsuColumn.OSU_USERNAME]}, but it is already connected with <@{redundant_discord_id}>.",
                )
                return {
                    "error": "duplicate_account",
                    "message": "This osu! account is already linked to another Discord user.",
                }, 409

            response[DiscordOsuColumn.DISCORD_USERNAME] = discord_name.strip()
            response[DiscordOsuColumn.DISCORD_ID] = discord_id
            response[DiscordOsuColumn.FUTURE_LEAGUE] = response[DiscordOsuColumn.LEAGUE]

            result = await helper.add_user(response)
            if result == FuncStatus.ERROR:
                return {
                    "error": "database_error",
                    "message": "Failed to save new user to database.",
                }, 500

            await helper.log_handler.report_info(
                f"Successfully signed in new user: <@{response[DiscordOsuColumn.DISCORD_ID]}>"
            )

            avatar_url = response.get("avatar_url") or f"https://a.ppy.sh/{osu_id}"
            session["user_data"] = {
                "osu_username": response[DiscordOsuColumn.OSU_USERNAME],
                "pp": response[DiscordOsuColumn.CURRENT_PP],
                "league": response[DiscordOsuColumn.LEAGUE],
                "osu_id": response[DiscordOsuColumn.OSU_ID],
                "avatar_url": avatar_url,
                "msg": "You have been verified and linked successfully.",
            }
            return {"authenticated": True, "user": session["user_data"]}, 200

        except Exception as e:
            await helper.log_handler.report_error("HomeView._link_new_user", e)
            return {
                "error": "internal_error",
                "message": "An unexpected error occurred while linking your account.",
            }, 500


class CurrentUserAPI(MethodView):
    def __init__(self, get_helper_func):
        self.get_helper = get_helper_func

    async def get(self):
        self.helper = await self.get_helper()
        user = session.get("user_data")
        if not user:
            return jsonify({"authenticated": False, "user": None})
        if await self.helper.check_ouser_existence(user["osu_id"]) is None:
            return jsonify({"authenticated": False, "user": None})
        return jsonify({"authenticated": True, "user": user})
