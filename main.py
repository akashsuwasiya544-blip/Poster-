import os
import asyncio
import logging
from telethon import TelegramClient
from telethon.errors import FloodWaitError, RPCError

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger("poster")

API_ID = int(os.environ["API_ID"])
API_HASH = os.environ["API_HASH"]

GROUP_ID = 2204988325
INTERVAL_SECONDS = 300

MESSAGES = [
    "Message number 1 — yahan apna text likho",
    "Message number 2 — alag text",
    "Message number 3 — aur ek",
]


async def resolve_group(client: TelegramClient, raw_id: int):
    raw = abs(raw_id)
    candidates = [int(f"-100{raw}"), -raw, raw]

    seen = set()
    for cid in candidates:
        if cid in seen:
            continue
        seen.add(cid)
        try:
            entity = await client.get_entity(cid)
            log.info("Group resolved -> %s (id=%s)", getattr(entity, "title", "?"), cid)
            return entity
        except Exception as e:
            log.debug("id %s resolve fail: %s", cid, e)

    raise RuntimeError(f"Group resolve nahi hua ({raw_id})")


async def main():
    client = TelegramClient("poster_session", API_ID, API_HASH)
    await client.start()
    log.info("Telegram account connected!")

    me = await client.get_me()
    log.info("Logged in as: %s (id=%s)", me.first_name, me.id)

    entity = await resolve_group(client, GROUP_ID)

    log.info("Posting every %s seconds. Ctrl+C to stop.", INTERVAL_SECONDS)
    i = 0
    while True:
        msg = MESSAGES[i % len(MESSAGES)]
        try:
            await client.send_message(entity, msg, link_preview=False)
            log.info("Sent #%s: %s", i + 1, msg[:60])
            i += 1
        except FloodWaitError as e:
            log.warning("FloodWait: %s sec rukna padega", e.seconds)
            await asyncio.sleep(e.seconds)
            continue
        except (RPCError, ValueError) as e:
            log.error("Send fail: %s", e)
            try:
                entity = await resolve_group(client, GROUP_ID)
            except Exception as err:
                log.error("Re-resolve fail: %s", err)
        except Exception as e:
            log.exception("Unexpected error: %s", e)

        await asyncio.sleep(INTERVAL_SECONDS)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        log.info("Stopped by user.")
