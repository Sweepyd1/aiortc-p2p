import asyncio
import json

import uvicorn
import uvloop
from aiortc import RTCIceCandidate, RTCPeerConnection, RTCSessionDescription
from fastapi import FastAPI, WebSocket, WebSocketDisconnect

from config import (
    backend_host,
    ssl_certfile,
    ssl_keyfile,
)

app = FastAPI()

rooms = {}
ice_servers = [{"urls": "stun:stun.l.google.com:19302"}]


class Room:
    def __init__(self, room_id):
        self.id = room_id
        self.participants = {}
        self.user_tracks = {}
        self.renegotiate_task = None
        self.negotiation_locks = {}

    async def debounced_renegotiate_all(self):
        if self.renegotiate_task:
            self.renegotiate_task.cancel()

        async def _task():
            await asyncio.sleep(0.1)
            await self.renegotiate_all()

        self.renegotiate_task = asyncio.create_task(_task())

    async def renegotiate_all(self):
        for user_id in self.participants:
            await self.renegotiate(user_id)

    async def renegotiate(self, user_id):
        participant = self.participants[user_id]
        pc = participant["pc"]
        ws = participant["ws"]

        offer = await pc.createOffer()
        await pc.setLocalDescription(offer)

        await ws.send_json(
            {
                "type": "offer",
                "sdp": pc.localDescription.sdp,
                "userId": user_id,
            }
        )

    async def add_participant(self, user_id, websocket):
        pc = RTCPeerConnection()
        self.participants[user_id] = {"pc": pc, "ws": websocket, "added_tracks": set()}
        all_tracks = [t for tracks in self.user_tracks.values() for t in tracks]
        for track in all_tracks:
            pc.addTrack(track)

        @pc.on("icecandidate")
        async def on_ice_candidate(candidate):
            await websocket.send_json(
                {
                    "type": "ice-candidate",
                    "candidate": {
                        "candidate": candidate.candidate,
                        "sdpMid": candidate.sdpMid,
                        "sdpMLineIndex": candidate.sdpMLineIndex,
                    },
                    "userId": user_id,
                }
            )

        @pc.on("track")
        async def on_track(track):
            print(f"Track received: {track.kind} from {user_id}")
            stream_id = f"{user_id}_media"
            track.stream_id = stream_id
            await self.renegotiate_all()

            if user_id not in self.user_tracks:
                self.user_tracks[user_id] = []
            self.user_tracks[user_id].append(track)

            for pid, participant in self.participants.items():
                if pid != user_id and track not in participant["added_tracks"]:
                    participant["pc"].addTrack(track)
                    participant["added_tracks"].add(track)

            for pid in self.participants:
                if pid != user_id:
                    asyncio.create_task(self.renegotiate(pid))

        return pc


@app.websocket("/ws/{room_id}/{user_id}")
async def websocket_endpoint(websocket: WebSocket, room_id: str, user_id: str):
    await websocket.accept()
    if room_id not in rooms:
        rooms[room_id] = Room(room_id)
    room = rooms[room_id]
    try:
        pc = await room.add_participant(user_id, websocket)
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)

            if message["type"] == "offer":
                offer = RTCSessionDescription(sdp=message["sdp"], type="offer")
                await pc.setRemoteDescription(offer)

                answer = await pc.createAnswer()
                await pc.setLocalDescription(answer)

                await websocket.send_json(
                    {
                        "type": "answer",
                        "sdp": pc.localDescription.sdp,
                        "userId": user_id,
                    }
                )

            elif message["type"] == "answer":
                answer = RTCSessionDescription(sdp=message["sdp"], type="answer")
                await pc.setRemoteDescription(answer)

            elif message["type"] == "ice-candidate":
                candidate_str = message["candidate"]["candidate"]
                import re

                pattern = re.compile(
                    r"candidate:(?P<foundation>\S+) (?P<component>\d+) (?P<protocol>\S+) (?P<priority>\d+) "
                    r"(?P<ip>\S+) (?P<port>\d+) typ (?P<type>\S+)"
                )

                match = pattern.match(candidate_str)
                if not match:
                    pass

                candidate_fields = match.groupdict()

                candidate = RTCIceCandidate(
                    foundation=candidate_fields["foundation"],
                    component=int(candidate_fields["component"]),
                    protocol=candidate_fields["protocol"],
                    priority=int(candidate_fields["priority"]),
                    ip=candidate_fields["ip"],
                    port=int(candidate_fields["port"]),
                    type=candidate_fields["type"],
                    sdpMid=message["candidate"]["sdpMid"],
                    sdpMLineIndex=message["candidate"]["sdpMLineIndex"],
                )
                await pc.addIceCandidate(candidate)

    except WebSocketDisconnect:
        if room_id in rooms and user_id in rooms[room_id].participants:
            if user_id in rooms[room_id].user_tracks:
                del rooms[room_id].user_tracks[user_id]

            await rooms[room_id].participants[user_id]["pc"].close()
            del rooms[room_id].participants[user_id]


@app.get("/ice-servers")
async def get_ice_servers():
    return {"iceServers": ice_servers}


async def main():
    config = uvicorn.Config(
        "main:app",
        host=backend_host,
        port=8000,
        ssl_keyfile=ssl_keyfile,
        ssl_certfile=ssl_certfile,
        loop="asyncio",
        lifespan="on",
    )
    server = uvicorn.Server(config)
    await server.serve()


if __name__ == "__main__":
    asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())
    asyncio.run(main())
