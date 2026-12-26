import discord, asyncio, math
from discord.ext import commands
from database import db
from ui import embed, HelpView
from config import EMOJI, OWNER, COLOR, SUCCESS, ERROR


class RainJoinView(discord.ui.View):
    def __init__(self, bot, host_id, pot):
        super().__init__(timeout=125)
        self.bot=bot; self.host_id=host_id; self.pot=pot; self.players=set(); self.message=None; self.closed=False
    @discord.ui.button(label='Join Rain',style=discord.ButtonStyle.primary,emoji='🌧️')
    async def join(self,interaction:discord.Interaction,button:discord.ui.Button):
        if self.closed:
            return await interaction.response.send_message('This rain has ended.',ephemeral=True)
        if interaction.user.bot:
            return await interaction.response.send_message('Bots cannot join.',ephemeral=True)
        self.players.add(interaction.user.id)
        await interaction.response.send_message('You joined the rain!',ephemeral=True)
        button.label=f'Join Rain ({len(self.players)})'
        try: await interaction.message.edit(view=self)
        except discord.HTTPException: pass
    async def finish(self):
        await asyncio.sleep(120)
        self.closed=True
        for item in self.children: item.disabled=True
        if not self.players:
            await db.change_balance(self.host_id,self.pot,'Rain refund','No participants joined')
            desc='No one joined. The rain pot was returned to its creator.'
        else:
            ids=list(self.players); cents=int(round(self.pot*100)); base,extra=divmod(cents,len(ids))
            shares=[]
            for i,uid in enumerate(ids):
                share=(base+(1 if i<extra else 0))/100
                await db.change_balance(uid,share,'Rain reward','Shared rain pot')
                shares.append(share)
            desc=f'The rain is over! **{len(ids)} players** shared **${self.pot:.2f}**. Each received between **${min(shares):.2f}** and **${max(shares):.2f}**.'
        try:
            await self.message.edit(embed=embed('🌧️ Rain • OVER',desc,SUCCESS),view=self)
        except Exception: pass

class General(commands.Cog):
    def __init__(self, bot): self.bot=bot

    @commands.command(name='help')
    async def help_cmd(self, ctx):
        e=embed('Rowager • Help','Choose a section below to view commands or games.')
        e.add_field(name='Quick start',value='`.balance` to view your play-credit balance\n`.cf 1 tails` to try Coinflip\n`.limbo 1 2` to try Limbo',inline=False)
        await ctx.send(embed=e,view=HelpView())

    @commands.command(name='balance', aliases=['b'])
    async def balance(self,ctx):
        bal=await db.balance(ctx.author.id)
        e=embed(f'{EMOJI["money_bag"]} Balance',f'**${bal:.2f}**\n\nThese are virtual play credits with no cash value.',COLOR)
        await ctx.send(embed=e)

    @commands.command(name='deposit')
    async def deposit(self,ctx):
        e=embed('Deposit','Real cryptocurrency deposits are not enabled. This project uses non-redeemable virtual play credits only. No wallet addresses or payment instructions are generated.')
        e.add_field(name='Available asset artwork',value=f'{EMOJI["ltc"]} Litecoin  •  {EMOJI["sol"]} Solana',inline=False)
        await ctx.send(embed=e)

    @commands.command(name='transactions',aliases=['tx'])
    async def transactions(self,ctx):
        rows=await db.transactions(ctx.author.id)
        if not rows: return await ctx.send(embed=embed('Transactions','No transactions yet.'))
        lines=[]
        for kind,amount,note,when in rows:
            sign='+' if amount>=0 else ''
            lines.append(f'`{when}` • **{kind}** • `{sign}${amount:.2f}`'+(f' • {note}' if note else ''))
        await ctx.send(embed=embed('Transaction history','\n'.join(lines)))

    @commands.command(name='history')
    async def history(self,ctx):
        rows=await db.history(ctx.author.id)
        if not rows: return await ctx.send(embed=embed('Game history','No games played yet.'))
        lines=[]
        for game,bet,result,payout,when in rows:
            won=payout>0
            lines.append(f'{EMOJI["tick"] if won else EMOJI["cross"]} **${bet:.2f}** on {game.title()} • {result} • payout `${payout:.2f}`')
        await ctx.send(embed=embed('Game history','\n'.join(lines)))

    @commands.command(name='verify',aliases=['fair'])
    async def verify(self,ctx):
        await ctx.send(embed=embed('Fairness & verification','Game outcomes are generated with Python `secrets` for this demo. There is no real-money wagering, wallet connection, or cash-out.'))



    @commands.command(name='rain')
    async def rain(self,ctx,amount:float):
        if not math.isfinite(amount) or amount<0.01 or round(amount,2)!=amount:
            return await ctx.send(embed=embed('Invalid rain pot','Use a minimum of $0.01 and up to two decimal places.',ERROR))
        bal=await db.change_balance(ctx.author.id,-amount,'Rain contribution','Started community rain')
        if bal is None: return await ctx.send(embed=embed('Insufficient balance','You do not have enough virtual credits.',ERROR))
        view=RainJoinView(self.bot,ctx.author.id,amount)
        e=embed(f'{EMOJI["rain"]} Rain • RAINING',f'**${amount:.2f}** is in the pot. Press **Join Rain** within 2 minutes to share it equally.\n\nPlayers joined: **0**',COLOR)
        view.message=await ctx.send(embed=e,view=view)
        self.bot.loop.create_task(view.finish())

    @commands.command(name='withdraw')
    async def withdraw(self,ctx,*args):
        await ctx.send(embed=embed('Withdrawals disabled','This bot is configured for virtual play credits only. Credits cannot be exchanged for cryptocurrency or cash.'))

    @commands.command(name='lb',aliases=['leaderboard'])
    async def leaderboard(self,ctx):
        import aiosqlite
        from config import DATABASE_PATH
        async with aiosqlite.connect(DATABASE_PATH) as conn:
            cur=await conn.execute('SELECT user_id,balance FROM users ORDER BY balance DESC LIMIT 10')
            rows=await cur.fetchall()
        if not rows: return await ctx.send(embed=embed('Leaderboard','No players yet.'))
        lines=[]
        for i,(uid,balance) in enumerate(rows,1):
            member=ctx.guild.get_member(uid) if ctx.guild else None
            name=member.display_name if member else f'User {uid}'
            lines.append(f'**{i}.** {name} — `${balance:.2f}`')
        await ctx.send(embed=embed('Rowager • Balance leaderboard','\n'.join(lines)))

    @commands.command(name='wdlog')
    async def wdlog(self,ctx):
        await ctx.send(embed=embed('Withdrawals','Cash and cryptocurrency withdrawals are disabled. Virtual credits cannot be redeemed.'))

async def setup(bot): await bot.add_cog(General(bot))
