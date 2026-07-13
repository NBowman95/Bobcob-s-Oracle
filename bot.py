import os
import discord
from discord.ext import commands
from dotenv import load_dotenv
import sqlite3
import random

# Load the environment variables from the .env file
load_dotenv()

# Get the token securely
TOKEN = os.getenv('DISCORD_TOKEN')

# Configuration
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix='!', intents=intents)

# Database Helper
def get_db():
    conn = sqlite3.connect('loot.db')
    conn.row_factory = sqlite3.Row  # Enables access by column name
    return conn

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user.name}. Bot is ready!')

@bot.command()
async def info(ctx, *, item_name: str):
    """Retrieves item details in a formatted embed."""
    search_key = item_name.lower().replace(" ", "_").replace("'", "")
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM items WHERE name=?", (search_key,))
    row = cursor.fetchone()
    conn.close()

    if row:
        embed = discord.Embed(title=row['name'].replace("_", " ").upper(), color=0x00ff00)
        embed.add_field(name="Category", value=row['category'], inline=True)
        embed.add_field(name="Value/Weight", value=f"{row['value']}gp / {row['weight']}lbs", inline=True)
        
        # Add Damage/Effects only if they contain data
        if row['damage']:
            embed.add_field(name="Damage", value=row['damage'], inline=True)
        if row['effects']:
            embed.add_field(name="Details", value=row['effects'][:1024], inline=False)
        
        await ctx.send(embed=embed)
    else:
        # Added a little flavor text here
        await ctx.send("Item not found. Make sure Brady spelled it right, or try !search <keyword>.")

@bot.command()
async def search(ctx, keyword: str):
    """Searches for items. Usage: !search sword"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM items WHERE name LIKE ? LIMIT 5", ('%' + keyword.lower() + '%',))
    results = cursor.fetchall()
    conn.close()
    
    if results:
        names = [r['name'].replace("_", " ").title() for r in results]
        await ctx.send(f"Found matches:\n- " + "\n- ".join(names))
    else:
        await ctx.send("No items found.")

@bot.command()
async def roll(ctx, dice: str):
    """Rolls dice. Usage: !roll 1d6"""
    try:
        qty, sides = map(int, dice.split('d'))
        result = sum(random.randint(1, sides) for _ in range(qty))
        await ctx.send(f"Rolled {dice}: **{result}**")
    except:
        await ctx.send("Use format NdS (e.g., 2d6).")

@bot.command()
@commands.has_permissions(administrator=True)
async def update_item(ctx, item_name: str, damage: str, *, effects: str):
    """Updates item stats. (Admin Only)"""
    # Now uses the helper function
    conn = get_db()
    cursor = conn.cursor()
    search_key = item_name.lower().replace(" ", "_")
    cursor.execute("UPDATE items SET damage = ?, effects = ? WHERE name = ?", (damage, effects, search_key))
    conn.commit()
    conn.close()
    await ctx.send(f"Updated {item_name} details!")

@bot.command()
@commands.has_permissions(administrator=True)
async def fix_value(ctx, item_name: str, new_value: float):
    """Updates item value. (Admin Only)"""
    # Now uses the helper function
    conn = get_db()
    cursor = conn.cursor()
    search_key = item_name.lower().replace(" ", "_")
    cursor.execute("UPDATE items SET value = ? WHERE name = ?", (new_value, search_key))
    conn.commit()
    conn.close()
    await ctx.send(f"Updated {item_name} to {new_value}gp.")

# Run the bot using the secured token
bot.run(TOKEN)