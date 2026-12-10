import discord
from supabase import AsyncClient
from backend_utils.log_handler import LogHandler
from load_env import ENV

intents = discord.Intents.default()
intents.members = True

supabase: AsyncClient = None

TARGET_GUILD_ID = ENV.OSU_ARENA
BOT_TOKEN = ENV.DISCORD_TOKEN


class DiscordAPI_Handler:
    def __init__(self, log_handler: LogHandler, discord_client: discord.Client):
        self.log_handler = log_handler
        self.discord_client = discord_client
        self.discord_client.event(self.on_ready)

    async def on_ready(self) -> None:
        self.log_handler.logger.info(f"Logged in as {self.discord_client.user.name}")

    async def start(self) -> None:
        await self.discord_client.start(BOT_TOKEN)

    async def get_member_info(self, user_id: int):
        await self.discord_client.wait_until_ready()

        guild = self.discord_client.get_guild(TARGET_GUILD_ID)

        if not guild:
            raise Exception("Discord client is not ready or not in the target server.")

        member = guild.get_member(user_id)
        if not member:
            try:
                member = await guild.fetch_member(user_id)
            except Exception as e:
                await self.log_handler.report_error("Member not found in server!", e)
                raise Exception("Member not found")

        join_date = member.joined_at
        role_names = [role.name for role in member.roles if role.name != "@everyone"]
        avatar_url = member.display_avatar.url

        return {
            "member": member.name,
            "joined_date": join_date,
            "roles": role_names,
            "avatar_url": avatar_url,
        }
