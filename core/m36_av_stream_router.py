from collections import deque
from typing import Any, Deque, Dict, List


class LowLatencyAVStreamRouter:
    """Bounded audio/video frame ring buffer with immediate barge-in queue flushing for :8766 overlay streams."""

    def __init__(self, max_audio_chunks: int = 32, max_video_frames: int = 8) -> None:
        self.audio_queue: Deque[Dict[str, Any]] = deque(maxlen=max_audio_chunks)
        self.video_queue: Deque[Dict[str, Any]] = deque(maxlen=max_video_frames)
        self.barge_in_count: int = 0
        self.dropped_frames: int = 0

    def push_audio_chunk(self, pcm_bytes: bytes, seq: int) -> None:
        if len(self.audio_queue) == self.audio_queue.maxlen:
            self.dropped_frames += 1
        self.audio_queue.append({"seq": int(seq), "bytes": len(pcm_bytes), "payload": pcm_bytes})

    def push_video_frame(self, jpeg_b64: str, seq: int) -> None:
        if len(self.video_queue) == self.video_queue.maxlen:
            self.dropped_frames += 1
        self.video_queue.append({"seq": int(seq), "b64": jpeg_b64})

    def trigger_barge_in(self) -> int:
        flushed = len(self.audio_queue) + len(self.video_queue)
        self.audio_queue.clear()
        self.video_queue.clear()
        self.barge_in_count += 1
        return flushed

    def drain_batch(self, max_items: int = 4) -> Dict[str, List[Dict[str, Any]]]:
        audio_out = [self.audio_queue.popleft() for _ in range(min(max_items, len(self.audio_queue)))]
        video_out = [self.video_queue.popleft() for _ in range(min(max_items, len(self.video_queue)))]
        return {"audio": audio_out, "video": video_out}
