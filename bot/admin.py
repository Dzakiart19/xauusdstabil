from aiohttp import web
import asyncio
import json

class AdminServer:
    def __init__(self, on_manual_signal):
        self.app = web.Application()
        self.on_manual_signal = on_manual_signal
        self.app.add_routes([web.post('/send', self._send_signal)])
        self.runner = None

    async def _send_signal(self, request):
        data = await request.json()
        # expected: {"direction":"BUY","entry":...,"sl":...,"tp":...}
        await self.on_manual_signal(data)
        return web.json_response({'status': 'ok'})

    async def start(self, host='0.0.0.0', port=8080):
        self.runner = web.AppRunner(self.app)
        await self.runner.setup()
        site = web.TCPSite(self.runner, host, port)
        await site.start()

    async def stop(self):
        if self.runner:
            await self.runner.cleanup()
