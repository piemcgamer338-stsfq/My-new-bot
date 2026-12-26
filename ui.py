import discord
from config import COLOR, SUCCESS, ERROR, BRAND, EMOJI

def embed(title, description='', color=COLOR):
    e=discord.Embed(title=title, description=description, color=color)
    e.set_footer(text=BRAND)
    return e

class HelpView(discord.ui.View):
    def __init__(self): super().__init__(timeout=120)
    @discord.ui.button(label='Commands', style=discord.ButtonStyle.primary, emoji='📘')
    async def commands_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        e=embed('Rowager • Commands', '**Economy**\n`.balance` / `.b`\n`.deposit` (play-credit information)\n`.transactions`\n`.history`\n\n**Community**\n`.rain <amount>`\n`.verify` / `.fair`\n`.help`')
        await interaction.response.edit_message(embed=e, view=self)
    @discord.ui.button(label='Games', style=discord.ButtonStyle.secondary, emoji='🎮')
    async def games_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        e=embed('Rowager • Games', '**Coinflip**\n`.cf <amount> [heads/tails]`\n\n**Limbo**\n`.limbo <amount> <target>`\n\n**Blackjack and Mines**\nCard and mine asset folders are included; game modules can be extended next.')
        await interaction.response.edit_message(embed=e, view=self)

class ReplayView(discord.ui.View):
    def __init__(self, command_text):
        super().__init__(timeout=180); self.command_text=command_text
    @discord.ui.button(label='Play Again', style=discord.ButtonStyle.primary)
    async def replay(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message(f'Run `{self.command_text}` to play another round.', ephemeral=True)
    @discord.ui.button(label='Fairness', style=discord.ButtonStyle.secondary, emoji='🔒')
    async def fairness(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.send_message('Each round uses Python’s cryptographically secure `secrets` random generator. This is a play-credit demo, not a real-money wagering service.', ephemeral=True)
