import re # Add this import at the top

def __read(text):
    global current_stream
    global config

    # 1. Split text into individual sentences
    # This regex splits by . ! or ? while keeping the punctuation
    sentences = re.split(r'(?<=[.!?]) +', text.replace("—", ", ").replace(" - ", ", "))
    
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
                time.sleep(SENTENCE_WAIT) #

    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Cleanup code...