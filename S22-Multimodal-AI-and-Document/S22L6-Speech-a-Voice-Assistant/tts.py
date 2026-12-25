"""Text-to-speech behind one function.
- print : offline stand-in, prints what would be spoken
- local : the operating system's voices through pyttsx3 (SAPI5 on Windows, NSSpeechSynthesizer on macOS, eSpeak on Linux)
- openai: OpenAI Speech API. tts-1, tts-1-hd and gpt-4o-mini-tts are deprecated (shutdown 2027-01-06); OpenAI points to
          gpt-realtime-2.1-mini on the Realtime API instead. Tell users the voice is AI-generated (OpenAI usage policy)."""


def speak(text: str, engine: str = "print", out: str = "reply.wav") -> str:
    if engine == "print":
        print(f"[assistant says] {text}")
        return ""
    if engine == "local":
        import pyttsx3                                              # pip install pyttsx3
        e = pyttsx3.init()
        e.say(text)                                                 # play it on the speakers
        e.save_to_file(text, out)                                   # and keep a copy
        e.runAndWait()
        return out
    if engine == "openai":
        from openai import OpenAI
        with OpenAI().audio.speech.with_streaming_response.create(model="gpt-4o-mini-tts", voice="alloy", input=text) as r:
            r.stream_to_file(out)
        return out
    raise ValueError(engine)
