import argparse
import asyncio
import sys


HOST = "127.0.0.1"
PORT = 8765
MAX_MESSAGE_LENGTH = 2000
MAX_USERNAME_LENGTH = 24


class ChatServer:
    def __init__(self):
        self.clients = {}
        self.lock = asyncio.Lock()

    async def handle_client(self, reader, writer):
        username = None
        try:
            raw_username = await asyncio.wait_for(reader.readline(), timeout=30)
            username = raw_username.decode("utf-8").strip()
            if not username or len(username) > MAX_USERNAME_LENGTH:
                await self._send(writer, "Username must be 1-24 characters.")
                return

            async with self.lock:
                if username.casefold() in (name.casefold() for name in self.clients.values()):
                    await self._send(writer, "That username is already in use.")
                    return
                self.clients[writer] = username

            await self._broadcast(f"* {username} joined the chat *")
            await self._send(writer, "Connected. Type /quit to leave.")

            while line := await reader.readline():
                message = line.decode("utf-8").strip()
                if message.casefold() == "/quit":
                    break
                if not message:
                    continue
                if len(message) > MAX_MESSAGE_LENGTH:
                    await self._send(writer, f"Messages are limited to {MAX_MESSAGE_LENGTH} characters.")
                    continue
                await self._broadcast(f"{username}: {message}")
        except (ConnectionError, asyncio.TimeoutError, UnicodeDecodeError):
            pass
        finally:
            if username is not None:
                async with self.lock:
                    removed = self.clients.pop(writer, None)
                if removed is not None:
                    await self._broadcast(f"* {removed} left the chat *")
            writer.close()
            try:
                await writer.wait_closed()
            except ConnectionError:
                pass

    async def _send(self, writer, message):
        writer.write((message + "\n").encode("utf-8"))
        await writer.drain()

    async def _broadcast(self, message):
        async with self.lock:
            clients = list(self.clients)
        if not clients:
            return
        results = await asyncio.gather(
            *(self._send(writer, message) for writer in clients),
            return_exceptions=True,
        )
        for writer, result in zip(clients, results):
            if isinstance(result, Exception):
                writer.close()


async def main(host, port):
    chat = ChatServer()
    server = await asyncio.start_server(chat.handle_client, host, port)
    addresses = ", ".join(str(sock.getsockname()) for sock in server.sockets)
    if sys.stdout.isatty():
        print(f"\033[40m\033[1;32m[MATRIX CHAT NODE]\033[0m \033[32mListening on {addresses}. Ctrl+C to stop.\033[0m")
    else:
        print(f"Chat server listening on {addresses}. Press Ctrl+C to stop.")
    async with server:
        await server.serve_forever()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Run a simple real-time TCP chat server.")
    parser.add_argument("--host", default=HOST, help="Interface to bind to (default: 127.0.0.1)")
    parser.add_argument("--port", type=int, default=PORT, help="Port to listen on (default: 8765)")
    args = parser.parse_args()
    try:
        asyncio.run(main(args.host, args.port))
    except KeyboardInterrupt:
        print("\nChat server stopped.")
