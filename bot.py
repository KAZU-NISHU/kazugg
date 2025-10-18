import re
import discord
from discord.ext import commands
import os

# Regex for detecting Discord invite links
INVITE_REGEX = re.compile(r"(https?:\/\/)?(www\.)?(discord\.gg|discord(?:app)?\.com\/invite)\/[A-Za-z0-9\-]+", re.I)

# Intents
intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

# Default log channel name
LOG_CHANNEL_NAME = "mod-log"

# Whitelisted role names
WHITELIST_ROLES = ["Admin", "Moderator"]

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    print("Bot is monitoring messages for invite links...")

async def get_or_create_log_channel(guild: discord.Guild):
    log_channel = discord.utils.get(guild.text_channels, name=LOG_CHANNEL_NAME)
    if log_channel is None:
        try:
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(view_channel=False),
                guild.me: discord.PermissionOverwrite(view_channel=True)
            }
            log_channel = await guild.create_text_channel(LOG_CHANNEL_NAME, overwrites=overwrites)
            await log_channel.send("🛠️ Mod-log channel created automatically.")
            print(f"📁 Created new #{LOG_CHANNEL_NAME} in {guild.name}")
        except Exception as e:
            print(f"❌ Couldn't create log channel in {guild.name}: {e}")
    return log_channel

@bot.event
async def on_message(message):
    if not message.guild or message.author.bot:
        return

    # Whitelist: skip server owner
    if message.author.id == message.guild.owner_id:
        return

    # Skip whitelisted roles
    if any(role.name in WHITELIST_ROLES for role in message.author.roles):
        return

    if INVITE_REGEX.search(message.content):
        try:
            await message.delete()
            print(f"🚫 Deleted invite from {message.author} in #{message.channel}")
        except Exception as e:
            print(f"Error deleting message: {e}")

        # DM warning
        try:
            await message.author.send(
                f"⚠️ Your message in **{message.guild.name}** was removed because it contained a Discord invite link."
            )
        except Exception:
            pass

        # Log to mod-log channel
        log_channel = await get_or_create_log_channel(message.guild)
        if log_channel:
            embed = discord.Embed(
                title="🚫 Invite Link Removed",
                description=(
                    f"**User:** {message.author.mention}\n"
                    f"**Channel:** {message.channel.mention}\n"
                    f"**Message:** {message.content}"
                ),
                color=discord.Color.red()
            )
            embed.set_footer(text=f"User ID: {message.author.id}")
            await log_channel.send(embed=embed)

    await bot.process_commands(message)

@bot.command()
async def ping(ctx):
    await ctx.send("🏓 Pong!")

bot.run(os.getenv("BOT_TOKEN"))