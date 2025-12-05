import pyaudio
import wave
import time
from datetime import datetime
from typing import Optional
import sys
import os # Import os module
# No longer directly importing select as it will be conditionally imported

def wait_for_enter():
    """Waits for the Enter key to be pressed in a cross-platform way."""
    if os.name == 'nt':  # Windows
        import msvcrt
        while True:
            # Check if a key has been pressed and if it's the Enter key (ASCII 13)
            if msvcrt.kbhit():
                key = msvcrt.getch()
                if key == b'\r' or key == b'\n': # Check for both carriage return and newline
                    break
            time.sleep(0.1) # Reduce CPU usage
    else:  # Unix-like (Linux, macOS)
        import select
        while True:
            # Check if Enter key was pressed
            if select.select([sys.stdin], [], [], 0.1)[0]:
                sys.stdin.readline()
                break
            time.sleep(0.1)  # Reduce CPU usage

def record_audio() -> Optional[str]:
    """Records audio from microphone when user presses Enter and stops when Enter is pressed again.
    
    Returns:
        str: Path to the saved WAV file, or None if recording failed
    """
    CHUNK = 1024
    FORMAT = pyaudio.paInt16
    CHANNELS = 1
    RATE = 44100
    
    audio = pyaudio.PyAudio()
    frames = []
    recording = False
    
    def callback(in_data, frame_count, time_info, status):
        if recording:
            frames.append(in_data)
        return (in_data, pyaudio.paContinue)
    
    try:
        stream = audio.open(
            format=FORMAT,
            channels=CHANNELS, 
            rate=RATE,
            input=True,
            frames_per_buffer=CHUNK,
            stream_callback=callback
        )
        
        stream.start_stream()
        print("Press Enter to start recording, press Enter again to stop...")
        
        while True:
            # Call the cross-platform wait_for_enter function
            wait_for_enter()
            if not recording:
                recording = True
                print("Recording...")
            else:
                break
                
        stream.stop_stream()
        stream.close()
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"recording_{timestamp}.wav"
        
        with wave.open(filename, 'wb') as wf:
            wf.setnchannels(CHANNELS)
            wf.setsampwidth(audio.get_sample_size(FORMAT))
            wf.setframerate(RATE)
            wf.writeframes(b''.join(frames))
            
        return filename
        
    finally:
        audio.terminate()
        
    return None
