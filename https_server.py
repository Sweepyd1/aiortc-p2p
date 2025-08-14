import asyncio
import ssl

from aiohttp import web

from config import http_address, http_port, ssl_certfile, ssl_keyfile


async def start_http_server():
    ssl_context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    ssl_context.load_cert_chain(certfile=ssl_certfile, keyfile=ssl_keyfile)

    aio_app = web.Application()
    aio_app.router.add_static("/", path=".", show_index=True)

    runner = web.AppRunner(aio_app)
    await runner.setup()

    site = web.TCPSite(runner, http_address, http_port, ssl_context=ssl_context)
    print(f"Serving HTTPS on https://{http_address}:{http_port}/index.html ")
    await site.start()

    while True:
        await asyncio.sleep(3600)


if __name__ == "__main__":
    asyncio.run(start_http_server())
