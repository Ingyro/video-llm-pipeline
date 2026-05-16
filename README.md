# video-llm-pipeline
Automates video-to-summary pipeline on Linux. Extracts audio via FFmpeg, transcribes using Faster-Whisper (NVIDIA CUDA), and generates bulleted summaries with a local Ollama LLM (gemma3:12b-it-qat). Just run ./run.sh and provide the video path.
