import asyncio
import os

import discord

TOKEN = os.environ["DISCORD_TOKEN"]
CHANNEL_ID = int(os.environ["CHANNEL_ID"])  # رقم روم العد

intents = discord.Intents.default()
intents.message_content = True
client = discord.Client(intents=intents)

last = None  # آخر رقم صحيح
lock = asyncio.Lock()


def number_of(text):
    text = text.strip()
    return int(text) if text.isdecimal() and len(text) <= 18 else None


async def load_last(channel, before):
    # بعد إعادة التشغيل: نكمل من آخر رسالة حط عليها البوت ✅
    async for msg in channel.history(limit=5000, before=before):
        n = number_of(msg.content)
        if n is not None and any(r.me and str(r.emoji) == "✅" for r in msg.reactions):
            return n
    return 0


@client.event
async def on_message(message):
    global last
    if message.author.bot or message.channel.id != CHANNEL_ID:
        return
    n = number_of(message.content)
    if n is None:  # مو رقم، نتجاهله
        return
    async with lock:
        if last is None:
            last = await load_last(message.channel, message)
        correct = n == last + 1
        if correct:
            last = n
        await message.add_reaction("✅" if correct else "❌")


@client.event
async def on_ready():
    print(f"بوت العد شغال: {client.user}", flush=True)


client.run(TOKEN)
