import os
from quart import Quart

from backend_utils.web_viewer import UserProfileAPI, UserRivalsAPI, UserTopPlayAPI
from load_env import ENV
from backend_utils import (
    WebHelper,
    LatestVideosAPI,
    TableFetchAPI,
    LogHandler,
    AuthCallbackAPI,
    CurrentUserAPI,
)
from quart_cors import cors


class QuartApp:
    def __init__(self):
        self.app = Quart(__name__)
        self.app = cors(
            self.app,
            allow_origin=[
                "http://localhost:5173",
                "http://127.0.0.1:5173",
                "https://www.osu-arena.com",
                "https://osu-arena.com",
            ],
            allow_credentials=True,
        )

        self.web_helper = None
        self.log_handler = LogHandler(logger_name="web")
        self.app.secret_key = ENV.QUART_SECKEY

        self.register_routes()

    async def get_web_helper(self):
        if self.web_helper is None:
            self.web_helper = await WebHelper.create(self.log_handler)
        return self.web_helper

    def register_routes(self):

        auth_view = AuthCallbackAPI.as_view(
            "oauth", get_helper_func=self.get_web_helper
        )

        self.app.add_url_rule(
            "/api/auth/callback",
            view_func=auth_view,
            methods=["POST"],
        )

        curUser_view = CurrentUserAPI.as_view(
            "current_user", get_helper_func=self.get_web_helper
        )

        self.app.add_url_rule(
            "/api/auth/me",
            view_func=curUser_view,
            methods=["GET"],
        )

        self.app.add_url_rule(
            "/api/videos",
            view_func=LatestVideosAPI.as_view("latest_videos"),
            methods=["GET"],
        )

        table_view = TableFetchAPI.as_view(
            "fetch_table", get_helper_func=self.get_web_helper
        )
        self.app.add_url_rule(
            "/api/tables/<table_name>", view_func=table_view, methods=["GET"]
        )

        top_play_view = UserTopPlayAPI.as_view(
            "fetch_user_top_play", get_helper_func=self.get_web_helper
        )
        self.app.add_url_rule(
            "/api/top_play/<discord_id>", view_func=top_play_view, methods=["GET"]
        )

        profile_view = UserProfileAPI.as_view(
            "profile_view", get_helper_func=self.get_web_helper
        )
        self.app.add_url_rule(
            "/api/profile/<osu_username>/<int:discord_id>",
            view_func=profile_view,
            methods=["GET"],
        )
        user_rivals_view = UserRivalsAPI.as_view(
            "user_rivals_view", get_helper_func=self.get_web_helper
        )
        self.app.add_url_rule(
            "/api/rivals/<osu_username>", view_func=user_rivals_view, methods=["GET"]
        )

    ### ONLY FOR LOCAL DEBUGGING
    def run(self):
        port = int(os.environ.get("PORT", 8080))
        self.app.run(host="0.0.0.0", port=port, debug=True)


def create_app():
    server = QuartApp()
    return server.app


### ONLY FOR LOCAL DEBUGGING
if __name__ == "__main__":
    server = QuartApp()
    server.run()
