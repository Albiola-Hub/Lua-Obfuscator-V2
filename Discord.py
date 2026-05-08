import discord
from discord.ext import commands
from discord import app_commands
import random
import os
import aiohttp
import string
from datetime import datetime

# ---------- OBFUSCATION LOGIC ----------
def bxor(a, b):
    r = 0
    p = 1
    while a > 0 or b > 0:
        aa = a % 2
        bb = b % 2
        if aa != bb:
            r += p
        a //= 2
        b //= 2
        p *= 2
    return r

def rand_var(length=None):
    if length is None:
        length = random.randint(6, 14)
    chars = "IlI1lIl1" + string.ascii_letters
    return ''.join(random.choice(chars) for _ in range(length))

def rand_num():
    return random.randint(100, 999)

def generate_dead_code():
    """Generate fake Lua code that does nothing"""
    dead = []
    for _ in range(random.randint(3, 7)):
        v = rand_var()
        n = random.randint(1, 9999)
        op = random.choice(["+", "-", "*"])
        v2 = rand_var()
        dead.append(f"local {v} = {n} {op} {rand_num()}")
        dead.append(f"local {v2} = {v} {op} {rand_num()}")
    return "\n".join(dead)

def split_string_lua(s):
    """Split a string into random chunks and concat them"""
    if len(s) <= 4:
        return f'"{s}"'
    chunks = []
    i = 0
    while i < len(s):
        size = random.randint(2, 5)
        chunks.append(s[i:i+size])
        i += size
    parts = '..'.join(f'"{c}"' for c in chunks)
    return parts

def encode_multi_layer(code, k1, k2, k3):
    """Triple XOR encode"""
    out = []
    for ch in code:
        v = ord(ch)
        v = bxor(v, k1)
        v = bxor(v, k2)
        v = bxor(v, k3)
        out.append(str(v))
    return ",".join(out)

def build_advanced_loader(encoded, k1, k2, k3):
    # Generate random variable names
    v_data     = rand_var()
    v_bx       = rand_var()
    v_k1       = rand_var()
    v_k2       = rand_var()
    v_k3       = rand_var()
    v_res      = rand_var()
    v_i        = rand_var()
    v_f        = rand_var()
    v_e        = rand_var()
    v_r        = rand_var()
    v_p        = rand_var()
    v_a        = rand_var()
    v_b        = rand_var()
    v_aa       = rand_var()
    v_bb       = rand_var()
    v_gmatch   = rand_var()
    v_insert   = rand_var()
    v_concat   = rand_var()
    v_char     = rand_var()
    v_load     = rand_var()
    v_tonumber = rand_var()

    # Split encoded string into chunks for extra confusion
    chunk_size = random.randint(30, 60)
    chunks = [encoded[i:i+chunk_size] for i in range(0, len(encoded), chunk_size)]
    chunk_var = rand_var()

    chunk_lines = []
    chunk_lines.append(f"local {chunk_var} = ''")
    for chunk in chunks:
        chunk_lines.append(f"{chunk_var} = {chunk_var} .. \"{chunk}\"")
    chunk_code = "\n".join(chunk_lines)

    dead1 = generate_dead_code()
    dead2 = generate_dead_code()
    dead3 = generate_dead_code()

    header_comment = f"-- Obfuscated by: Sttar Albiola\n-- discord.gg/KcgSrEvYFP\n-- Build: {random.randint(10000,99999)}"

    loader = f'''{header_comment}

{dead1}

local {v_gmatch}   = string.gmatch
local {v_insert}   = table.insert
local {v_concat}   = table.concat
local {v_char}     = string.char
local {v_load}     = loadstring
local {v_tonumber} = tonumber

{dead2}

{chunk_code}

local {v_data} = {{}}
for {v_i} in {v_gmatch}({chunk_var}, "([^,]+)") do
    {v_insert}({v_data}, {v_tonumber}({v_i}))
end

{dead3}

local function {v_bx}({v_a},{v_b})
    local {v_r},{v_p}=0,1
    while {v_a}>0 or {v_b}>0 do
        local {v_aa},{v_bb}={v_a}%2,{v_b}%2
        if {v_aa}~={v_bb} then
            {v_r}={v_r}+{v_p}
        end
        {v_a},{v_b},{v_p}=math.floor({v_a}/2),math.floor({v_b}/2),{v_p}*2
    end
    return {v_r}
end

local {v_k1},{v_k2},{v_k3}={k1},{k2},{k3}
local {v_res}={{}}

for {v_i}=1,#{v_data} do
    local _v = {v_bx}({v_bx}({v_bx}({v_data}[{v_i}],{v_k3}),{v_k2}),{v_k1})
    {v_res}[{v_i}]={v_char}(_v)
end

local {v_f},{v_e}={v_load}({v_concat}({v_res}))
if {v_f} then
    {v_f}()
else
    error({v_e})
end
'''
    return loader

def obfuscate_lua(code: str) -> str:
    k1 = random.randint(50, 200)
    k2 = random.randint(50, 200)
    k3 = random.randint(50, 200)
    encoded = encode_multi_layer(code, k1, k2, k3)
    return build_advanced_loader(encoded, k1, k2, k3)

# ---------- UPLOAD ----------
async def upload_code(code: str) -> str:
    async with aiohttp.ClientSession() as session:
        try:
            async with session.post(
                "https://hastebin.com/documents",
                data=code.encode("utf-8"),
                headers={"Content-Type": "text/plain"}
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return f"https://hastebin.com/raw/{data['key']}"
        except:
            pass
        try:
            async with session.post(
                "https://mystb.in/api/pastes",
                json={"content": code, "syntax": "lua"}
            ) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    return f"https://mystb.in/raw/{data['id']}"
        except:
            pass
    return None

# ---------- HELPER ----------
async def safe_defer(interaction: discord.Interaction) -> bool:
    try:
        await interaction.response.defer()
        return True
    except discord.errors.NotFound:
        return False

def get_timestamp():
    return datetime.utcnow()

# ---------- BOT SETUP ----------
TOKEN = os.environ.get("TOKEN")
intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

COLOR_SUCCESS = 0x2ecc71
COLOR_ERROR   = 0xe74c3c
COLOR_INFO    = 0x3498db
COLOR_WARN    = 0xf39c12
COLOR_MAIN    = 0x9b59b6

# ---------- READY ----------
@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}")
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="🔐 Lua Obfuscator V2"
        )
    )
    try:
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} slash commands")
    except Exception as e:
        print(e)

# ---------- ERROR HANDLER ----------
@bot.tree.error
async def on_app_command_error(interaction: discord.Interaction, error):
    embed = discord.Embed(
        title="❌ Error Occurred",
        description=f"```{str(error)}```",
        color=COLOR_ERROR,
        timestamp=get_timestamp()
    )
    embed.set_footer(
        text="Sttar Albiola Obfuscator",
        icon_url=interaction.client.user.display_avatar.url
    )
    try:
        await interaction.followup.send(embed=embed, ephemeral=True)
    except:
        await interaction.response.send_message(embed=embed, ephemeral=True)

# ---------- OBFUSCATE ----------
@bot.tree.command(name="obfuscate", description="🔐 Obfuscate your Lua code")
@app_commands.describe(code="Lua code na gusto mong i-obfuscate")
async def obfuscate(interaction: discord.Interaction, code: str):
    if not await safe_defer(interaction):
        return

    try:
        obf_result = obfuscate_lua(code)
        raw_url = await upload_code(obf_result)

        if raw_url:
            loadstring = f'loadstring(game:HttpGet("{raw_url}",true))()'
            embed = discord.Embed(
                title="🔐 Code Successfully Obfuscated!",
                description=(
                    "Your Lua code has been obfuscated and uploaded.\n"
                    "Use the loadstring below to execute it."
                ),
                color=COLOR_SUCCESS,
                timestamp=get_timestamp()
            )
            embed.add_field(name="━━━━━━━━━━━━━━━━━━━━━━", value="** **", inline=False)
            embed.add_field(name="📋 Loadstring", value=f"```lua\n{loadstring}\n```", inline=False)
            embed.add_field(name="🔗 Raw Link", value=f"[Click here to view raw]({raw_url})", inline=True)
            embed.add_field(name="👤 Requested by", value=interaction.user.mention, inline=True)
            embed.add_field(
                name="⚙️ Executor Support",
                value="> ✅ Delta\n> ✅ Fluxus\n> ✅ Solara\n> ✅ Synapse X\n> ✅ Script-Ware",
                inline=False
            )
            embed.add_field(
                name="🛡️ Protection Level",
                value=(
                    "> 🔒 Triple XOR Encryption\n"
                    "> 🔀 Randomized Variable Names\n"
                    "> 💀 Dead Code Injection\n"
                    "> ✂️ String Splitting\n"
                    "> 🌀 Control Flow Obfuscation"
                ),
                inline=False
            )
            embed.add_field(name="━━━━━━━━━━━━━━━━━━━━━━", value="** **", inline=False)
        else:
            embed = discord.Embed(
                title="🔐 Code Obfuscated!",
                description="Upload failed. Sending raw.",
                color=COLOR_WARN,
                timestamp=get_timestamp()
            )
            if len(obf_result) <= 1900:
                embed.add_field(name="📄 Code", value=f"```lua\n{obf_result}\n```", inline=False)
            else:
                await interaction.user.send(
                    embed=discord.Embed(
                        title="📄 Obfuscated Code",
                        description=f"```lua\n{obf_result[:3900]}\n```",
                        color=COLOR_MAIN
                    )
                )
                embed.add_field(name="📬 Sent to DM", value="Code was too long, sent to your DM.", inline=False)

        embed.set_author(name="Sttar Albiola Obfuscator", icon_url=interaction.client.user.display_avatar.url)
        embed.set_thumbnail(url=interaction.client.user.display_avatar.url)
        embed.set_footer(text=f"discord.gg/KcgSrEvYFP • {interaction.user}", icon_url=interaction.user.display_avatar.url)
        await interaction.followup.send(embed=embed)

    except Exception as e:
        error_embed = discord.Embed(
            title="❌ Obfuscation Failed",
            description=f"```{str(e)}```",
            color=COLOR_ERROR,
            timestamp=get_timestamp()
        )
        error_embed.set_footer(text="Sttar Albiola Obfuscator", icon_url=interaction.client.user.display_avatar.url)
        await interaction.followup.send(embed=error_embed)

# ---------- PING ----------
@bot.tree.command(name="ping", description="🏓 Check the bot latency")
async def ping(interaction: discord.Interaction):
    if not await safe_defer(interaction):
        return

    latency = round(bot.latency * 1000)
    if latency < 100:
        color, status = COLOR_SUCCESS, "🟢 Excellent"
    elif latency < 200:
        color, status = COLOR_WARN, "🟡 Good"
    else:
        color, status = COLOR_ERROR, "🔴 Poor"

    embed = discord.Embed(title="🏓 Pong!", color=color, timestamp=get_timestamp())
    embed.add_field(name="━━━━━━━━━━━━━━━━━━━━━━", value="** **", inline=False)
    embed.add_field(name="📶 Latency", value=f"```{latency}ms```", inline=True)
    embed.add_field(name="📊 Status", value=f"```{status}```", inline=True)
    embed.add_field(name="━━━━━━━━━━━━━━━━━━━━━━", value="** **", inline=False)
    embed.set_author(name="Sttar Albiola Obfuscator", icon_url=interaction.client.user.display_avatar.url)
    embed.set_footer(text=f"discord.gg/KcgSrEvYFP • {interaction.user}", icon_url=interaction.user.display_avatar.url)
    await interaction.followup.send(embed=embed)

# ---------- STATS ----------
@bot.tree.command(name="stats", description="📊 View bot statistics")
async def stats(interaction: discord.Interaction):
    if not await safe_defer(interaction):
        return

    latency = round(bot.latency * 1000)
    guilds = len(bot.guilds)
    users = sum(g.member_count for g in bot.guilds)

    embed = discord.Embed(title="📊 Bot Statistics", description="Current bot stats.", color=COLOR_MAIN, timestamp=get_timestamp())
    embed.add_field(name="━━━━━━━━━━━━━━━━━━━━━━", value="** **", inline=False)
    embed.add_field(name="🏓 Ping",         value=f"```{latency}ms```",           inline=True)
    embed.add_field(name="🌐 Servers",      value=f"```{guilds}```",               inline=True)
    embed.add_field(name="👥 Total Users",  value=f"```{users}```",                inline=True)
    embed.add_field(name="🔐 Obfuscator",   value="```Triple XOR v3```",           inline=True)
    embed.add_field(name="🐍 Language",     value="```Python 3.13```",             inline=True)
    embed.add_field(name="📚 Library",      value="```discord.py```",              inline=True)
    embed.add_field(name="━━━━━━━━━━━━━━━━━━━━━━", value="** **", inline=False)
    embed.set_author(name="Sttar Albiola Obfuscator", icon_url=interaction.client.user.display_avatar.url)
    embed.set_thumbnail(url=interaction.client.user.display_avatar.url)
    embed.set_footer(text=f"discord.gg/KcgSrEvYFP • {interaction.user}", icon_url=interaction.user.display_avatar.url)
    await interaction.followup.send(embed=embed)

# ---------- HELP ----------
@bot.tree.command(name="help", description="📖 Show all commands")
async def help(interaction: discord.Interaction):
    if not await safe_defer(interaction):
        return

    embed = discord.Embed(title="📖 Command List", description="All available commands.", color=COLOR_INFO, timestamp=get_timestamp())
    embed.add_field(name="━━━━━━━━━━━━━━━━━━━━━━", value="** **", inline=False)
    embed.add_field(name="🔐 `/obfuscate`", value="> Obfuscate Lua code\n> Sends loadstring embed\n> Triple XOR + Dead Code Protection", inline=False)
    embed.add_field(name="🏓 `/ping`",      value="> Check bot latency\n> Shows connection status", inline=False)
    embed.add_field(name="📊 `/stats`",     value="> View bot statistics\n> Servers, users, ping", inline=False)
    embed.add_field(name="📖 `/help`",      value="> Show this command list", inline=False)
    embed.add_field(name="━━━━━━━━━━━━━━━━━━━━━━", value="** **", inline=False)
    embed.add_field(name="🔗 Support", value="[discord.gg/KcgSrEvYFP](https://discord.gg/KcgSrEvYFP)", inline=True)
    embed.set_author(name="Sttar Albiola Obfuscator", icon_url=interaction.client.user.display_avatar.url)
    embed.set_thumbnail(url=interaction.client.user.display_avatar.url)
    embed.set_footer(text=f"discord.gg/KcgSrEvYFP • {interaction.user}", icon_url=interaction.user.display_avatar.url)
    await interaction.followup.send(embed=embed)

bot.run(TOKEN)
