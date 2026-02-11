import sounddevice as sd
import numpy as np  # bytes to audio arrays
from piper import PiperVoice, SynthesisConfig
import threading
import os
import sys
import time
import re

## Config

# model_path = "voices/en_US-ryan-high.onnx"
model_path = "voices/en_US-ryan-medium.onnx"

if getattr(sys, "frozen", False):  # when release
    model_path = os.path.join(sys._MEIPASS, model_path)

SENTENCE_WAIT = 0.85
config = SynthesisConfig(
    # volume=1.0,
    length_scale=1.4,
    noise_scale=0.15,
    noise_w_scale=0.15,
)


## Code
voice = PiperVoice.load(model_path)

current_stream = None
stop_event = threading.Event()
stream_lock = threading.Lock()


def __read(text):
    global current_stream
    global config

    # 1. Split text into individual sentences
    # This regex splits by . ! or ? while keeping the punctuation
    sentences = re.split(r"(?<=[.!?]) +", text.replace("—", ", ").replace(" - ", ", "))

    stream = None

    try:
        for sentence in sentences:
            if stop_event.is_set():
                break

            chunks = voice.synthesize(sentence, syn_config=config)

            # Get the first chunk to setup the stream if it's not open
            try:
                first_chunk = next(chunks)
            except StopIteration:
                continue

            dtype_str = f"int{first_chunk.sample_width * 8}"
            np_dtype = np.dtype(dtype_str)

            # 2. Setup the stream (Open once, keep open for all sentences)
            with stream_lock:
                if stop_event.is_set():
                    return
                if not current_stream:
                    stream = sd.OutputStream(
                        samplerate=first_chunk.sample_rate,
                        channels=first_chunk.sample_channels,
                        dtype=dtype_str,
                    )
                    stream.start()
                    current_stream = stream
                else:
                    stream = current_stream

            # 3. Play the current sentence
            stream.write(np.frombuffer(first_chunk.audio_int16_bytes, dtype=np_dtype))
            for chunk in chunks:
                if stop_event.is_set():
                    break
                stream.write(np.frombuffer(chunk.audio_int16_bytes, dtype=np_dtype))

            # 4. Wait BETWEEN sentences
            if not stop_event.is_set():
                time.sleep(SENTENCE_WAIT)  #

    except Exception as e:
        print(f"Error: {e}")
    finally:
        with stream_lock:
            if current_stream:
                # Let the remaining buffer play out before closing
                time.sleep(0.5)
                current_stream.stop()
                current_stream.close()
                current_stream = None
        stop_event.clear()  # Reset for next use


def read(text):
    stop_reading()
    stop_event.clear()
    threading.Thread(target=__read, args=(text,)).start()


def stop_reading():
    with stream_lock:
        stop_event.set()
        global current_stream
        if current_stream:
            current_stream.stop()
            current_stream.close()
            current_stream = None
