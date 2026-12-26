import discord
from discord.ext import commands
from database import db
from ui import embed
from config import OWNER, SUCCESS, ERROR

class Admin(commands.Cog):
    def __init__(self,bot): self.bot=bot
    def owner_only():
        async def predicate(ctx): return OWNER != 0 and ctx.author.id == OWNER
        return commands.check(predicate)

    @commands.command(name='credit')
    @owner_only()
    async def credit(self,ctx,member:discord.Member,amount:float):
        if amount<=0 or round(amount,2)!=amount: return await ctx.send(embed=embed('Invalid amount','Use a positive amount with two decimals.',ERROR))
        new=await db.change_balance(member.id,amount,'Owner credit','Manual play-credit adjustment')
        await ctx.send(embed=embed('Play credits updated',f'{member.mention} now has **${new:.2f}**.',SUCCESS))

    @commands.command(name='setbalance')
    @owner_only()
    async def setbalance(self,ctx,member:discord.Member,amount:float):
        if amount<0 or round(amount,2)!=amount: return await ctx.send(embed=embed('Invalid amount','Use zero or a positive amount with two decimals.',ERROR))
        old=await db.balance(member.id)
        new=await db.change_balance(member.id,amount-old,'Owner adjustment','Set balance')
        await ctx.send(embed=embed('Balance set',f'{member.mention}: **${new:.2f}**.',SUCCESS))

    @commands.command(name='backup')
    @owner_only()
    async def backup(self,ctx):
        import os, shutil, datetime
        path='data/rowager.sqlite3'
        if not os.path.exists(path): return await ctx.send('Database does not exist yet.')
        name='rowager-backup-'+datetime.datetime.utcnow().strftime('%Y%m%d-%H%M%S')+'.sqlite3'
        shutil.copy2(path,name)
        await ctx.send('Database backup:',file=discord.File(name))
        os.remove(name)

async def setup(bot): await bot.add_cog(Admin(bot))
