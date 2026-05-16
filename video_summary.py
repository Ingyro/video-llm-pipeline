import subprocess
import requests
import json
import os
import time 
import sys # Import sys for clean exits
from faster_whisper import WhisperModel # Import for GPU transcription
import os

# This helps the script find the libraries if you installed them via pip
os.environ["LD_LIBRARY_PATH"] = os.environ.get("LD_LIBRARY_PATH", "") + ":/path/to/your/venv/lib/python3.x/site-packages/nvidia/cublas/lib"

try:
    from faster_whisper import WhisperModel
    print("Checking for GPU...")
    # Add your model init here
except Exception as e:
    print(f"Still failing: {e}")
# --- Configuration ---
# NOTE: INPUT_VIDEO_PATH is now gathered interactively in the main block.
OUTPUT_AUDIO_PATH = "temp_audio.mp4" 
OLLAMA_URL = "http://localhost:11434/api"
OLLAMA_MODEL = "gemma3:12b-it-qat" # Ensure you have 'ollama pull llama3'

# --- Core Functions ---

def extract_audio(video_path, audio_path):
    """Uses FFmpeg to extract the audio stream from a video file."""
    print(f"🎬 Starting audio extraction from: {video_path}...")
    try:
        # Command: ffmpeg -i input_video.mp4 -vn -c:a copy temp_audio.mp4
        command = [
            "ffmpeg",
            "-i", video_path,
            "-vn",          # Strip video stream
            "-c:a", "copy", # Copy audio stream without re-encoding (faster)
            audio_path
        ]
        
        subprocess.run(command, check=True, capture_output=False, text=True)
        print("✅ Audio extraction complete.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ FFmpeg error during audio extraction: {e.stderr}")
        return False
    except FileNotFoundError:
        print("❌ Error: FFmpeg command not found. Please ensure FFmpeg is installed.")
        return False

def transcribe_audio_faster(audio_path):
    """Uses faster-whisper on the GPU for efficient transcription."""
    print(f"👂 Starting transcription using faster-whisper on GPU (RTX 4060 Ti)...")
    start_time = time.time()
    
    # Use 'cuda' to leverage your RTX 4060 Ti (Requires CUDA)
    # 'large-v3' is accurate. Use 'medium.en' for faster speed if needed.
    model_size = "medium.en" 
    device = "cuda"
    
    try:
        # Initialize the model on the GPU. The first run downloads the model weights.
        model = WhisperModel(model_size, device=device, compute_type="float16")

        segments, info = model.transcribe(audio_path, beam_size=5)
        
        # Combine transcribed segments into a single string
        transcript_text = "".join(segment.text for segment in segments)
        
        end_time = time.time()
        print(f"✅ Transcription complete in {end_time - start_time:.2f} seconds.")
        return transcript_text
        
    except Exception as e:
        print(f"❌ Faster-Whisper error: {e}")
        return None

def summarize_text(transcript, model_name):
    """Uses the Ollama API with an LLM for summarization."""
    print(f"🧠 Starting summarization using Ollama model: {model_name}...")
    
    # Prompt instructing the LLM on its task
    summarize_prompt = f"""
    You are a professional summarizer. Analyze the following meeting or video transcript.
    Provide a concise summary in bullet points, focusing on key topics, action items, and main conclusions.
    
    TRANSCRIPT:
    ---
    {transcript}
    ---
    """
    
    try:
        response = requests.post(
            f"{OLLAMA_URL}/generate",
            json={
                "model": model_name,
                "prompt": summarize_prompt,
                "stream": False
            }
        )
        response.raise_for_status()
        data = response.json()

        if 'response' in data:
            print("✅ Summarization complete.")
            return data['response'].strip()
        else:
            print(f"❌ Summarization failed. Ollama response: {data}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Error communicating with Ollama (Summarization): {e}")
        print("Ensure Ollama is running and the LLM model is pulled.")
        return None

# --- Main Execution ---

if __name__ == "__main__":
    
    # Prompt the user for the input video path
    INPUT_VIDEO_PATH = input("🎬 Enter the absolute path to the video file: ")
    
    if not os.path.exists(INPUT_VIDEO_PATH):
        print(f"🛑 Error: Input video file not found at: {INPUT_VIDEO_PATH}")
        sys.exit(1) # Exit cleanly if file is not found
    else:
        # Check if Ollama is running before starting the long processes
        try:
            requests.get(f"{OLLAMA_URL}/tags")
        except requests.exceptions.RequestException:
            print("🛑 Error: Ollama server not reachable. Please ensure Ollama is running on port 11434.")
            sys.exit(1) # Exit cleanly if Ollama is not running

        # Step 1: Extract Audio
        if extract_audio(INPUT_VIDEO_PATH, OUTPUT_AUDIO_PATH):
            
            # Step 2: Transcribe Audio using Faster-Whisper
            transcript = transcribe_audio_faster(OUTPUT_AUDIO_PATH)
            
            if transcript:
                print("\n" + "="*50)
                print("📝 RAW TRANSCRIPT (First 500 characters):")
                print(transcript[:500] + "...")
                print("="*50)

                # Step 3: Summarize Transcript using Ollama
                summary = summarize_text(transcript, OLLAMA_MODEL)
                
                if summary:
                    print("\n" + "#"*50)
                    print("✨ FINAL SUMMARY ✨")
                    print("#"*50)
                    print(summary)
            
            # Cleanup: Remove the temporary audio file
            print(f"\n🗑️ Cleaning up temporary file: {OUTPUT_AUDIO_PATH}")
            if os.path.exists(OUTPUT_AUDIO_PATH):
                os.remove(OUTPUT_AUDIO_PATH)
