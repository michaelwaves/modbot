import discord
import os
import asyncio
from dotenv import load_dotenv
from llms import LLMManager

load_dotenv()

DEFAULT_ALLOWED_CHANNELS="about,help,general"
DISCORD_TOKEN = os.getenv('DISCORD_TOKEN')
ALLOWED_CHANNELS = os.getenv('ALLOWED_CHANNELS', DEFAULT_ALLOWED_CHANNELS).split(',')  # Comma-separated channel names
MESSAGE_HISTORY_LIMIT = int(os.getenv('MESSAGE_HISTORY_LIMIT', '10'))
print(os.getenv("OPENAI_API_KEY"))

intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)
llm_manager = LLMManager()

@client.event
async def on_ready():
    print(f"Logged in as {client.user} (ID: {client.user.id})")
    print(f"Bot active in channels: {ALLOWED_CHANNELS}")
    print('--------------------')

@client.event
async def on_message(message):
    # Don't respond to bot messages
    if message.author.bot:
        return
    
    # Check if message is in allowed channels
    if message.channel.name not in ALLOWED_CHANNELS:
        return
    
    # Get recent messages from the channel
    messages = []
    async for msg in message.channel.history(limit=MESSAGE_HISTORY_LIMIT):
        messages.append(msg)
    
    # Reverse to get chronological order
    messages.reverse()
    
    # Format messages for LLM
    formatted_messages = llm_manager.format_discord_messages(messages)
    
    # Determine which LLM to use based on message content or channel
    if 'claude' in message.content.lower() or 'anthropic' in message.content.lower():
        response = await llm_manager.anthropic_chat(formatted_messages)
    elif 'grok' in message.content.lower():
        response = await llm_manager.grok_chat(formatted_messages)
    elif 'openai' in message.content.lower() or 'gpt' in message.content.lower():
        response = await llm_manager.openai_chat(formatted_messages)
    else:
        # Default to openai
        response = await llm_manager.openai_chat(formatted_messages)
    
    # Send response
    await message.channel.send(response)

client.run(DISCORD_TOKEN)