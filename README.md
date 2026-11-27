# Python real-time chat

A small, dependency-free chat server and terminal client using Python's `asyncio` and TCP. The client uses a black-and-green retro terminal theme when run in a terminal. The server broadcasts messages and join/leave notifications to every connected client.

## Requirements

Python 3.10 or later. No third-party packages are needed.

## Run

In one terminal:

```powershell
python chat_server.py
```

In one or more additional terminals:

```powershell
python chat_client.py Guest1
python chat_client.py Guest2
```

Enter a message to send it to the room. Enter `/quit` to disconnect. By default, the server listens only on `127.0.0.1:8765`. To allow connections from other devices on your network, bind to an appropriate interface, for example:

```powershell
python chat_server.py --host 0.0.0.0 --port 8765
python chat_client.py Guest1 --host 192.0.2.10
```

`192.0.2.10` is a documentation-only example address; replace it with the server's actual address.

Only expose the server on trusted networks. This basic example does not provide encryption or authentication, so do not expose it directly to the public internet.
