"""
Entry point for Hugging Face Spaces and other hosts that run `python app.py`.
Exposes `demo` (Gradio convention) and binds to PORT / 0.0.0.0.
"""
import os

from gradio_app import iface as demo

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "7860"))
    demo.launch(server_name="0.0.0.0", server_port=port)
