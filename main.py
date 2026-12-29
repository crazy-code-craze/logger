
import os
import discord
from database import database

TOKEN = os.getenv("DISCORD_TOKEN")

if not TOKEN:
    raise RuntimeError("Logger token is missing!")

# Gaming server channel
SOURCE_CHANNEL_ID = 1586427347207454791

# Logger server channel
DESTINATION_CHANNEL_ID = 1586748189657010256

intents = discord.Intents.default()
intents.message_content = True

bot = discord.Client(intents=intents)


@bot.event
async def on_ready():
    await database.connect()
    print("Neon database connected!")
    print(f"Logger is online as {bot.user}!")
    print("Message relay is ready!")


@bot.event
async def on_message(message):
    # Only monitor the selected source channel
    if message.author.bot:
        return

    if message.channel.id != SOURCE_CHANNEL_ID:
        return

    try:
        destination = bot.get_channel(DESTINATION_CHANNEL_ID)

        if destination is None:
            destination = await bot.fetch_channel(
                DESTINATION_CHANNEL_ID
            )

        content = message.content or "*No text content*"

        # Split long messages to stay within Discord's limits
        chunks = [
            content[i:i + 1900]
            for i in range(0, len(content), 1900)
        ]

        for index, chunk in enumerate(chunks):
            embed = discord.Embed(
                description=chunk,
                color=discord.Color.blurple(),
                timestamp=message.created_at
            )

            embed.set_author(
                name=message.author.display_name,
                icon_url=message.author.display_avatar.url
            )

            embed.add_field(
                name="Source",
                value="#server-urgent-logs",
                inline=True
            )

            embed.add_field(
                name="Message",
                value=f"[Jump to original]({message.jump_url})",
                inline=True
            )

            await destination.send(embed=embed)

        # Forward attachment links
        if message.attachments:
            links = "\n".join(
                attachment.url
                for attachment in message.attachments
            )

            await destination.send(
                f"**Attachments:**\n{links[:1900]}"
            )

        print(f"Relayed message from {message.author}")

    except discord.DiscordException as error:
        print(f"Relay error: {error}")


bot.run(TOKEN)
