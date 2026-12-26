import os, asyncio, discord
from discord.ext import commands
from config import TOKEN, PREFIX, OWNER
from database import db

intents=discord.Intents.default()
intents.message_content=True
intents.members=True

class Rowager(commands.Bot):
    async def setup_hook(self):
        await db.init()
        for ext in ('cogs.general','cogs.games','cogs.admin'):
            await self.load_extension(ext)

bot=Rowager(command_prefix=PREFIX,intents=intents,help_command=None)

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user} | prefix={PREFIX} | owner={OWNER or "NOT SET"}')

@bot.event
async def on_command_error(ctx,error):
    if isinstance(error,commands.CommandNotFound): return
    if isinstance(error,commands.CheckFailure):
        from ui import embed
        return await ctx.send(embed=embed('Permission denied','This command is restricted to the configured owner.',0xF04462))
    if isinstance(error,commands.MissingRequiredArgument):
        return await ctx.send(f'Missing argument: `{error.param.name}`. Use `.help` for examples.')
    if isinstance(error,commands.BadArgument):
        return await ctx.send('Invalid argument. Check the command format with `.help`.')
    raise error

if not TOKEN:
    raise SystemExit('Set DISCORD_TOKEN in your environment or .env file.')
bot.run(TOKEN)
