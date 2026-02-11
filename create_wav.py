from piper import PiperVoice
from piper import SynthesisConfig
import wave
import winsound  # play wav


## Config
# voice_path = "voices/en_US-amy-medium.onnx"
# voice_path = "voices/en_US-kusal-medium.onnx"
# voice_path = "voices/en_US-ryan-low.onnx"
# voice_path = "voices/en_US-ryan-medium.onnx"
voice_path = "voices/en_US-ryan-high.onnx"

config = SynthesisConfig(
    # volume=1.0,
    length_scale=1.1,
    noise_scale=0.15,
    noise_w_scale=0.15,
)

text = "...so great Odysseus buried himself in leaves and Athena showered sleep upon his eyes. Sleep in a swift wave delivering him from all his pains and labors, blessed sleep that sealed his eyes at last."


## Code
voice = PiperVoice.load(voice_path)


def run(text):

    print(text)

    with wave.open("test.wav", "wb") as wav_file:
        voice.synthesize_wav(text, wav_file, syn_config=config)

    winsound.PlaySound("test.wav", winsound.SND_FILENAME)


# play
run(text)
