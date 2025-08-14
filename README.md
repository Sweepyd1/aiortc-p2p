# WebRTC 1-on-1 Video Calling via Browser with FastAPI & aiortc

Welcome to this project! It enables **one-to-one video calls directly from your browser using your camera**, leveraging FastAPI and aiortc for WebRTC signaling and media handling. You can also call between devices (e.g., from phone to desktop or between browsers), all through a simple web interface.

***

## Features

- **Real-time 1-on-1 video calls** with camera and microphone support.
- Works cross-device: call from phone browsers to desktop browsers and vice versa.
- Powered by [FastAPI](https://fastapi.tiangolo.com/) backend and [aiortc](https://aiortc.readthedocs.io/en/latest/) WebRTC library.
- Uses WebSockets for signaling and secure HTTPS for media and communication.
- Easy to extend for future video conferencing capabilities.

***

## Getting Started

Follow these steps to run the project locally with HTTPS enabled:

### 1. Install dependencies

```bash
pip install uvicorn aiohttp aiortc fastapi python-dotenv uvloop
```

*(Make sure you have Python 3.8+ installed.)*

***

### 2. Prepare SSL certificates (for local HTTPS)

Secure WebRTC requires HTTPS. Use [mkcert](https://github.com/FiloSottile/mkcert) to create trusted SSL certs for your local IP and localhost:

```bash
mkdir keys
cd keys
mkcert your_address localhost
cd ..
```

This will generate certificate files like:

- `192.168.x.xxx.pem`
- `192.168.x.xxx-key.pem`

Place them inside the `keys` folder.

***

### 3. Run the servers

Start the static HTTPS file server:

```bash
python https_server.py
```

Then start the FastAPI signaling server:

```bash
python main.py
```
### Open in your browser

Go to the following URL to open the web app:

***

## How It Works

- The browser loads the frontend served by the HTTPS server.
- When a user joins a room via WebSocket, the FastAPI backend handles signaling.
- aiortc establishes WebRTC peer connections and manages ICE candidates.
- Video and audio streams are sent peer-to-peer directly between browsers/devices.
- The project is designed with async Python code for scalability and responsiveness.

***

## Future Plans

- **Optimization & performance improvements** for smoother video streaming.
- Support for **multi-party video conferencing** (beyond 1-on-1 calls).
- UI enhancements with better controls and layouts.
- Integration with TURN servers for better connection reliability.
- Possible mobile app support and deeper device compatibility.

***

## Notes

- For full functionality, use modern browsers supporting WebRTC (Chrome, Firefox, Edge).
- HTTPS is mandatory for camera and microphone access due to browser security policies.
- This project is open for contributions and improvements!

