import argparse
import asyncio
import sys


RESET = "\033[0m"
GREEN = "\033[32m"
BRIGHT_GREEN = "\033[1;32m"
DIM_GREEN = "\033[2;32m"
BLACK_BACKGROUND = "\033[40m"
USE_COLOR = sys.stdout.isatty()


def style(text, color):
    if not USE_COLOR:
        return text
    return f"{BLACK_BACKGROUND}{color}{text}{RESET}"


def show_message(message):
    message = "".join(character for character in message if character.isprintable())
    if message.startswith("* ") or message == "Disconnected from chat.":
        print(style(message, DIM_GREEN))
    elif ": " in message:
        username, text = message.split(": ", 1)
        print(f"{style(username, BRIGHT_GREEN)}{style(': ' + text, GREEN)}")
    else:
        print(style(message, GREEN))


def show_banner(username, host, port):
    print(style("┌─────────────────────────────────────┐", GREEN))
    print(style(f"│{'  G E H E I M N I S':<37}│", BRIGHT_GREEN))
    print(style(f"│  NODE: {username}@{host}:{port}", GREEN))
    print(style("└─────────────────────────────────────┘", GREEN))


async def receive_messages(reader):
    try:
        while line := await reader.readline():
            show_message(line.decode("utf-8").rstrip())
    except (ConnectionError, UnicodeDecodeError):
        pass
    finally:
        show_message("Disconnected from chat.")


async def run_client(host, port, username):
    show_banner(username, host, port)
    reader, writer = await asyncio.open_connection(host, port)
    writer.write((username + "\n").encode("utf-8"))
    await writer.drain()

    receiver = asyncio.create_task(receive_messages(reader))
    try:
        while not receiver.done():
            prompt = style("YOU > ", BRIGHT_GREEN)
            message = await asyncio.to_thread(input, prompt)
            writer.write((message + "\n").encode("utf-8"))
            await writer.drain()
            if message.casefold() == "/quit":
                break
    except (EOFError, BrokenPipeError, ConnectionError):
        pass
    finally:
        writer.close()
        try:
            await writer.wait_closed()
        except ConnectionError:
            pass
        receiver.cancel()
        await asyncio.gather(receiver, return_exceptions=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Connect to a real-time chat server.")
    parser.add_argument("username", help="Name shown to other chat participants")
    parser.add_argument("--host", default="127.0.0.1", help="Chat server address")
    parser.add_argument("--port", type=int, default=8765, help="Chat server port")
    args = parser.parse_args()
    if not args.username.strip():
        parser.error("username cannot be empty")
    try:
        asyncio.run(run_client(args.host, args.port, args.username.strip()))
    except (ConnectionRefusedError, OSError) as exc:
        print(f"Could not connect to {args.host}:{args.port}: {exc}", file=sys.stderr)
        sys.exit(1)
