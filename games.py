import random, secrets, math, os
import discord
from discord.ext import commands
from database import db
from ui import embed, ReplayView
from config import EMOJI, SUCCESS, ERROR
from art import save_result

class Games(commands.Cog):
    def __init__(self,bot): self.bot=bot

    async def begin(self,ctx,name):
        active=await db.active_game(ctx.author.id)
        if active:
            game,msgid,chid=active
            link=f'https://discord.com/channels/{ctx.guild.id}/{chid}/{msgid}' if ctx.guild and msgid and chid else None
            desc=f'{EMOJI["emergency"]} Hey {ctx.author.mention}, your **{game}** game is still active. Complete it before starting another.'
            if link: desc+=f'\n[Click here to return to your game]({link})'
            await ctx.send(embed=embed('Game already active',desc,ERROR)); return False
        ok=await db.lock_game(ctx.author.id,name)
        if not ok:
            await ctx.send(embed=embed('Game already active',f'{EMOJI["emergency"]} Please finish your current game first.',ERROR)); return False
        return True

    @commands.command(name='cf',aliases=['coinflip'])
    async def coinflip(self,ctx,amount:float,choice:str=None):
        if not math.isfinite(amount) or amount<0.01 or round(amount,2)!=amount:
            return await ctx.send(embed=embed('Invalid bet','Minimum bet is **$0.01**. Use up to two decimal places.',ERROR))
        choice=(choice or secrets.choice(['heads','tails'])).lower()
        if choice not in ('heads','tails'): return await ctx.send(embed=embed('Invalid choice','Choose `heads` or `tails`, or leave it blank for a random choice.',ERROR))
        if not await self.begin(ctx,'Coinflip'): return
        bal=await db.change_balance(ctx.author.id,-amount,'Bet','Coinflip')
        if bal is None:
            await db.unlock_game(ctx.author.id); return await ctx.send(embed=embed('Insufficient balance','You do not have enough play credits.',ERROR))
        result=secrets.choice(['heads','tails']); won=result==choice; payout=round(amount*2,2) if won else 0
        if payout: await db.change_balance(ctx.author.id,payout,'Game payout','Coinflip win')
        await db.record_game(ctx.author.id,'coinflip',amount,'Won' if won else 'Lost',payout)
        await db.unlock_game(ctx.author.id)
        e=embed(f'🪙 Coinflip • {"WON" if won else "LOST"}',f'The coin landed on **{result.title()}**. You called **{choice.title()}**.\n\n'+(f'Won **${payout:.2f}** • profit **${amount:.2f}**' if won else f'Lost **${amount:.2f}**'),SUCCESS if won else ERROR)
        e.add_field(name='Bet',value=f'${amount:.2f}'); e.add_field(name='Payout',value=f'${payout:.2f} (2.00×)')
        image_path=f'tmp/coinflip_{ctx.author.id}.png'
        save_result(image_path,'COINFLIP',f'{result.upper()}  •  {"WON" if won else "LOST"}',won,f'You picked {choice.upper()}  |  Bet ${amount:.2f}  |  Payout ${payout:.2f}')
        await ctx.send(embed=e,file=discord.File(image_path,filename='coinflip.png'),view=ReplayView(f'.cf {amount:.2f} {choice}'))
        await self.winlog(ctx,e,won)

    @commands.command(name='limbo')
    async def limbo(self,ctx,amount:float,target:float):
        if not math.isfinite(amount) or amount<0.01 or round(amount,2)!=amount:
            return await ctx.send(embed=embed('Invalid bet','Minimum bet is **$0.01**. Use two decimal places.',ERROR))
        if not math.isfinite(target) or target<1.01 or target>1000:
            return await ctx.send(embed=embed('Invalid target','Target must be between **1.01× and 1000×**.',ERROR))
        if not await self.begin(ctx,'Limbo'): return
        bal=await db.change_balance(ctx.author.id,-amount,'Bet','Limbo')
        if bal is None:
            await db.unlock_game(ctx.author.id); return await ctx.send(embed=embed('Insufficient balance','You do not have enough play credits.',ERROR))
        # 1% house-edge model: chance = 0.99 / target.
        chance=min(0.99,0.99/target); roll=secrets.randbelow(10**8)/10**8
        stopped=round(0.99/max(1e-8,1-roll),2)
        won=stopped>=target; payout=round(amount*target,2) if won else 0
        if payout: await db.change_balance(ctx.author.id,payout,'Game payout','Limbo win')
        await db.record_game(ctx.author.id,'limbo',amount,'Won' if won else 'Lost',payout)
        await db.unlock_game(ctx.author.id)
        e=embed(f'🚀 Limbo • {"WON" if won else "LOST"}',f'Multiplier stopped at **{stopped:.2f}×**; target was **{target:.2f}×**.\n'+(f'Won **${payout:.2f}**' if won else f'Lost **${amount:.2f}**'),SUCCESS if won else ERROR)
        e.add_field(name='Win chance',value=f'{chance*100:.2f}%'); e.add_field(name='Target',value=f'{target:.2f}×'); e.add_field(name='Bet',value=f'${amount:.2f}')
        image_path=f'tmp/limbo_{ctx.author.id}.png'
        save_result(image_path,'LIMBO',f'{stopped:.2f}×',won,f'Target {target:.2f}×  |  Chance {chance*100:.2f}%  |  Bet ${amount:.2f}')
        await ctx.send(embed=e,file=discord.File(image_path,filename='limbo.png'),view=ReplayView(f'.limbo {amount:.2f} {target:.2f}'))
        await self.winlog(ctx,e,won)

    async def winlog(self,ctx,e,won):
        from config import WINLOG_CHANNEL_ID
        if not won or not WINLOG_CHANNEL_ID: return
        channel=self.bot.get_channel(WINLOG_CHANNEL_ID)
        if channel:
            try: await channel.send(embed=e)
            except discord.HTTPException: pass

async def setup(bot): await bot.add_cog(Games(bot))
