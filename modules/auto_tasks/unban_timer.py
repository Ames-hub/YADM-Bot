from library.database.guilds import list_all_bans, dbguild
from library.database.auditing import server_logs
from library import datastore as ds
from datetime import datetime
import lightbulb
import hikari

loader = lightbulb.Loader()

async def handle_task():
    all_bans = list_all_bans()

    for ban in all_bans:
        # Check if the ban is permanent.
        if not ban.time_to_unban or ban.time_to_unban == -1:
            continue
        
        # Check If the ban has expired, unban if it did.
        if ban.time_to_unban.timestamp() <= datetime.now().timestamp():
            guild = dbguild(ban.guild_id)
            reason = f"Ban countdown as set by user with ID {ban.moderator_id} had expired"
            try:
                try:
                    success = await guild.bans.unban_user(
                        user_id=ban.banned_id,
                        mod_id=ds.d['myid'],
                        reason=reason
                    )
                except guild.bans.errors.user_not_banned:
                    continue
                logs = server_logs(ban.guild_id)
                if not success:
                    await logs.create_entry(
                        hikari.Embed(
                            title="Unban Failed",
                            description=f"While attempting to unban <@{ban.banned_id}>, we encountered an error. Please manually unban them.",
                            colour=0xff0000
                        )
                    )
                else:
                    await logs.create_entry(
                        hikari.Embed(
                            title="Member Unbanned",
                            description=f"<@{ban.banned_id}> Has been unbanned after their ban expired.",
                            colour=0xff0000
                        )
                    )
            except (hikari.ForbiddenError, hikari.UnauthorizedError, hikari.NotFoundError):
                continue

@loader.task(lightbulb.uniformtrigger(seconds=10, wait_first=False), auto_start=True)
async def unban_timer_task() -> None:
    await handle_task()