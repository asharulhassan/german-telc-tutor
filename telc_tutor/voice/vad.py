"""Simple voice activity detection: treat audio chunks; optional webrtcvad later."""
# Placeholder: for WebSocket we can use client-side VAD or a simple energy threshold.
# For now, the client sends "done" or we use a fixed max chunk length.

def is_speech(audio_chunk: bytes, sample_rate: int = 16000) -> bool:
    """Very simple: any non-silent chunk counts as speech. Override with webrtcvad later."""
    if len(audio_chunk) < 320:  # 20 ms at 16kHz mono 16bit
        return False
    import struct
    try:
        samples = struct.unpack_from("<" + "h" * (len(audio_chunk) // 2), audio_chunk)
        rms = (sum(s * s for s in samples) / len(samples)) ** 0.5
        return rms > 100
    except Exception:
        return False
