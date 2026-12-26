# Rowager Discord Bot (virtual-credit starter)

A modular Python Discord bot using SQLite. This package is intentionally configured for **non-redeemable virtual play credits only**. It does not connect to cryptocurrency wallets, accept deposits, process withdrawals, or pay out real money.

## Included

- `.help` interactive command/game menu
- `.balance` / `.b`
- `.deposit` informational response (real deposits disabled)
- `.transactions` / `.tx`
- `.history`
- `.verify` / `.fair`
- `.wdlog` informational response (cash-outs disabled)
- `.cf <amount> [heads|tails]` (random side if omitted; 2.00× total return on win)
- `.limbo <amount> <target>` (higher target means lower win chance; 1% theoretical edge)
- Owner-only `.credit`, `.setbalance`, `.backup`
- One-active-game guard and clickable return link when a game message is known
- SQLite transaction/history records
- Supplied playing-card images in `assets/cards/`

## Setup

1. Create a Discord application and bot in the Discord Developer Portal.
2. Enable **Message Content Intent** (and Server Members Intent if needed) in the bot settings.
3. Invite the bot with View Channels, Send Messages, Embed Links, Attach Files, and Read Message History permissions.
4. Copy `.env.example` to `.env` and set `DISCORD_TOKEN` and `OWNER`.
5. Install Python 3.11+ and run:

   ```bash
   pip install -r requirements.txt
   python bot.py
   ```

SQLite is created automatically at `data/rowager.sqlite3`.

## Docker deployment

Build and run with a persistent volume mounted at `/app/data` so the SQLite database survives restarts. Set `DISCORD_TOKEN` and `OWNER` as environment variables in your host's settings. Do not commit `.env` or your token to GitHub.

## Commands

| Command | Description |
|---|---|
| `.help` | Interactive help menu |
| `.balance` / `.b` | Show virtual-credit balance |
| `.cf 0.50 tails` | Coinflip; omit side for random selection |
| `.limbo 0.50 2` | Limbo at 2.00× target |
| `.history` | Recent game results |
| `.transactions` | Credit ledger |
| `.deposit` | Explains that real deposits are disabled |
| `.verify` / `.fair` | Fairness information |
| `.wdlog` | Explains that withdrawals are disabled |
| `.credit @user 5.00` | Owner grants play credits |
| `.setbalance @user 20.00` | Owner sets play-credit balance |
| `.backup` | Owner downloads a SQLite backup |

## Important notes

- All balances are virtual and have no cash or cryptocurrency value.
- The bot does not contain private keys, wallet addresses, transaction monitoring, deposits, withdrawals, or payout automation.
- `assets/cards/` contains the supplied card PNGs. The blackjack game UI is not yet implemented in this starter package.
- The supplied custom emoji IDs are centralized in `config.py`. The bot must share a server with the custom emoji or have permission to use them.
- Discord embeds and standard buttons are used in this starter. Full Components V2 layouts and custom 4:3 generated game artwork are a separate UI pass; placeholder artwork URLs should be replaced with locally generated images before production.
