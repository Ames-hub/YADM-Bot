from library.database.guilds import dbguild
from modules.moderation.group import group
from library.permissions import prechecks
from datetime import datetime
import lightbulb
import hikari

loader = lightbulb.Loader()

@group.register
class command(
    lightbulb.SlashCommand,
    name="ban",
    description="Ban a member of the server!"
):
    
    target = lightbulb.user("target", "Who to Ban")
    reason = lightbulb.string("reason", "Why are they being banned?")
    hours_deletion = lightbulb.integer("delete_hours", "how many hours worth of their messages should be deleted?", min_value=0, default=0)
    ban_days = lightbulb.integer("ban_days", "How many days should they be banned for?", min_value=1, default=-1)
    ban_hours = lightbulb.integer("ban_hours", "How many hours should they be banned for?", min_value=1, default=-1)

    @lightbulb.invoke
    async def invoke(self, ctx: lightbulb.Context) -> None:
        await prechecks("ban_user", ctx, hikari.Permissions.BAN_MEMBERS)

        guild = dbguild(ctx.guild_id)
        del_seconds = self.hours_deletion * 3600

        ban_duration = 0
        if self.ban_days != -1:
            ban_duration = ban_duration + self.ban_days * 86400

        if self.ban_hours != -1:
            ban_duration = ban_duration + self.ban_hours * 3600  # Add the hours on-top.

        if ban_duration <= 0:
            ban_duration = -1

        success = await guild.bans.ban_user(
            banned_id=self.target.id,
            moderator_id=ctx.user.id,
            msg_del_seconds=del_seconds,
            ban_seconds=ban_duration,
            reason=self.reason,
            announce_ban=True
        )

        unban_timestamp = int(datetime.now().timestamp() - ban_duration)

        if success:
            await ctx.respond(
                hikari.Embed(
                    title="Member Banned!",
                    description=f"User has been banned until <t:{unban_timestamp}:f>",
                    colour=0xff0000
                )
            )
        else:
            await ctx.respond(
                hikari.Embed(
                    title="Ban Failed!",
                    description="Sorry, for some reason we could not ban them.",
                    colour=0xff0000
                )
            )