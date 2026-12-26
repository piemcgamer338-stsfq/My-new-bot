import os
from dotenv import load_dotenv
load_dotenv()

TOKEN = os.getenv('DISCORD_TOKEN', '')
OWNER = int(os.getenv('OWNER', '0') or 0)
PREFIX = os.getenv('PREFIX', '.')
DATABASE_PATH = os.getenv('DATABASE_PATH', 'data/rowager.sqlite3')
STARTING_BALANCE = float(os.getenv('STARTING_BALANCE', '10.00'))
WINLOG_CHANNEL_ID = int(os.getenv('WINLOG_CHANNEL_ID', '0') or 0)
BRAND = os.getenv('BRAND', 'Rowager')
# Supplied custom emoji IDs. Keep names/IDs here so they can be changed centrally.
EMOJI = {
    'rain': '<:Lx_cloud:1586291360221372539>',
    'diamond': '<:white_gem:1586290872721350658>',
    'bomb': '<:bomb:1586290979466649654>',
    'ltc': '<:ltc:1586290009403826206>',
    'sol': '<:sol:1586289983319445516>',
    'tick': '<:tick_yes:1586290135526416444>',
    'emergency': '<:emergency:1586290191549857823>',
    'cross': '<:cross:1586290098713141313>',
    'money_bag': '<:money_bag:1586291572394295369>',
}
# Discord embed blue-purple brand palette
COLOR = 0x263B78
SUCCESS = 0x25C997
ERROR = 0xF04462
