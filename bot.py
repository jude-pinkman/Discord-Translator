import os
import discord
from dotenv import load_dotenv
from translator import translate_message

load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")
WEBHOOK_URL = os.getenv("WEBHOOK_URL")

# --------------------------------
# Channels where translation is enabled
# --------------------------------
TRANSLATION_CHANNELS = {
    1508154314252882107,  # #general
    1537918672910287001,  # #korean-chat
}


intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)


@client.event
async def on_ready():
    print(f"Logged in as {client.user}")
    print("Translator bot is online!")


@client.event
async def on_message(message):

    # Ignore bot messages
    if message.author.bot:
        return

    # --------------------------------
    # Only translate selected channels
    # --------------------------------
    if message.channel.id not in TRANSLATION_CHANNELS:
        return

    # Ignore completely empty messages
    if not message.content.strip() and not message.attachments:
        return

    print(
        f"Translating message from "
        f"{message.author.display_name} "
        f"in #{message.channel.name}: "
        f"{message.content}"
    )

    try:

        # --------------------------------
        # Translate text
        # --------------------------------
        translation = ""

        if message.content.strip():

            async with message.channel.typing():
                translation = await translate_message(
                    message.content
                )

            print(f"Translated: {translation}")

        # --------------------------------
        # Save attachments BEFORE deleting
        # --------------------------------
        files = []

        for attachment in message.attachments:

            try:
                file = await attachment.to_file()
                files.append(file)

                print(
                    f"Saved attachment: "
                    f"{attachment.filename}"
                )

            except Exception as e:
                print(
                    f"Could not save attachment "
                    f"{attachment.filename}: {e}"
                )

        # --------------------------------
        # Create webhook
        # --------------------------------
        webhook = discord.Webhook.from_url(
            WEBHOOK_URL,
            client=client
        )

        avatar_url = message.author.display_avatar.url

        # --------------------------------
        # Delete original
        # --------------------------------
        await message.delete()

        # --------------------------------
        # Send translation + attachments
        # --------------------------------
        await webhook.send(
            translation if translation else None,
            username=message.author.display_name,
            avatar_url=avatar_url,
            files=files
        )

        print("Translation sent using user's profile.")

    except Exception as e:

        print(
            f"Translation error: "
            f"{type(e).__name__}: {e}"
        )


client.run(TOKEN)