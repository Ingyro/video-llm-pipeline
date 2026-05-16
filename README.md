# 🎥 Video Summarizer Tool

This tool automates the process of generating a concise summary from a video file. It leverages FFmpeg for audio extraction, Faster-Whisper (GPU accelerated) for transcription, and an LLM via Ollama for summarization.

⚙️ How It Works

1.  **Input:** Prompts the user for the absolute path to the video file (`.mp4`).
2.  **Extraction:** Uses FFmpeg to extract the audio stream quickly without re-encoding.
3.  **Transcription:** Uses Faster-Whisper on an NVIDIA GPU (utilizing `cuda` and `float16`) to convert audio to text via the `medium.en` model.
4.  **Summarization:** Sends the full transcript to a local LLM (`gemma3:12b-it-qat`) running on Ollama to generate a structured bullet-point summary.
5.  **Cleanup:** Automatically removes the temporary audio file (`temp_audio.mp4`) upon completion.

## 🛠️ Setup and Prerequisites

### 1. System Dependencies

* **FFmpeg:** Required for audio extraction.
    ```bash
    sudo apt update && sudo apt install ffmpeg
    ```
* **NVIDIA GPU & Drivers:** Required for Faster-Whisper's GPU acceleration (`device="cuda"`). Ensure your CUDA toolkit is properly configured.
* **Ollama:** Must be installed and running. Pull the required LLM model before running the script:
    ```bash
    ollama pull gemma3:12b-it-qat
    ```

### 2. Python Environment Setup

Create and activate a virtual environment to manage dependencies:

```bash
# 1. Create the virtual environment
python3 -m venv venv

# 2. Activate the environment
source venv/bin/activate

# 3. Install required Python packages
pip install faster-whisper requests

# 4. Make the execution script executable
chmod +x run.sh
```

## 🚀 Execution Guide

The entire process is managed by the run.sh script, which handles environment activation and script execution.

1. Start the Ollama Service

```bash
# Make sure the Ollama server is running in the background:
ollama serve
```
2. Run the Summarizer Script

```bash
# Execute the run.sh script from your terminal:
./run.sh
```
3. Provide Input

The script will:

    Activate the virtual environment.
    Prompt you to enter the absolute path to your video file:
    🎬 Enter the absolute path to the video file: /your/path/to/video/here.mp4

4. Review Output

The script will proceed through the extraction, transcription, and summarization steps, culminating in the final output printed directly to the terminal:
```
##################################################
✨ FINAL SUMMARY ✨
##################################################
* Keynote speaker discussed the shift to serverless architectures...
* Action Item: Research cost implications of cloud migration for Q3...
* Conclusion: The team must prioritize technical debt reduction.
```

5. Deactivate Environment

After the process finishes, the run.sh script automatically deactivates the environment. If you run the Python script manually, remember to deactivate:

```Bash
deactivate
```
## 🔍 Troubleshooting & Technical Notes

**CUDA / Shared Library Issues (`LD_LIBRARY_PATH`)**

Faster-Whisper relies on specific NVIDIA libraries (like cuBLAS) installed via `pip`. If you encounter initialization errors regarding missing `.so` libraries, note that `video_summary.py` includes a hardcoded fix to append the virtual environment's library directory to your path:
```Python
os.environ["LD_LIBRARY_PATH"] = os.environ.get("LD_LIBRARY_PATH", "") + ":/path/to/your/venv/lib/python3.x/site-packages/nvidia/cublas/lib"
```
*Note: If you use a python version other than 3.10+, make sure to update the `python3.x` path in `video_summary.py` to match your environment layout.*

**Repository Cleanliness**

To prevent committing local environment files or temporary media to GitHub, ensure you have a `.gitignore` file in the root directory containing at least:

```Plaintext
venv/
__pycache__/
temp_audio.mp4
```