import os
import discord

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("Logger token is missing!")

intents = discord.Intents.default()

bot = discord.Client(intents=intents)


@bot.event
async def on_ready():
    print(f"Logger is online as {bot.user}!")


bot.run(TOKEN)
