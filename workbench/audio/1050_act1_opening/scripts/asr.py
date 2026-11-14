import sys, json
from faster_whisper import WhisperModel
m = WhisperModel(sys.argv[1], device="cpu", compute_type="int8")
for f in sys.argv[2:]:
    segs, info = m.transcribe(f, language="ko", vad_filter=False, word_timestamps=False, beam_size=5)
    print("==", f)
    for s in segs:
        print(f"  {s.start:6.2f} {s.end:6.2f} {s.text}")
