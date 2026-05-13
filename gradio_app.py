#phase4: voicebot ui with gradio
import logging
import os
import tempfile

import gradio as gr

from brain_of_the_doctor import encode_image,analyze_image_with_query
from voice_of_the_patient import record_audio,transcribe_with_groq
from voice_of_the_doctor import (
    text_to_speech_with_edge_tts,
    text_to_speech_with_elevenlabs,
    text_to_speech_with_gtts,
)

from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger(__name__)
system_prompt="""You have to act as a professional doctor, i know you are not but this is for learning purpose. 
            What's in this image?. Do you find anything wrong with it medically? 
            If you make a differential, suggest some remedies for them. Donot add any numbers or special characters in 
            your response. Your response should be in one long paragraph. Also always answer as if you are answering to a real person.
            Donot say 'In the image I see' but say 'With what I see, I think you have ....'
            Dont respond as an AI model in markdown, your answer should mimic that of an actual doctor not an AI bot, 
            Keep your answer concise (max 2 sentences). No preamble, start your answer right away please"""


def _doctor_voice_to_mp3(doctor_response: str) -> str:
    """TTS chain for cloud: ElevenLabs (if key) → gTTS → edge-tts.

    - ElevenLabs often 401s from HF IPs or free-tier blocks.
    - gTTS often fails on datacenter IPs (Google).
    - edge-tts (Microsoft neural) usually works on Spaces without keys.
    """
    def _mk() -> str:
        fd, path = tempfile.mkstemp(suffix=".mp3")
        os.close(fd)
        return path

    def _unlink(path: str) -> None:
        try:
            os.unlink(path)
        except OSError:
            pass

    key = os.environ.get("ELEVENLABS_API_KEY")
    if key:
        p = _mk()
        try:
            return text_to_speech_with_elevenlabs(
                input_text=doctor_response, output_filepath=p
            )
        except Exception as exc:
            logger.warning("ElevenLabs TTS failed (%s); trying gTTS.", exc)
            _unlink(p)

    p = _mk()
    try:
        return text_to_speech_with_gtts(
            input_text=doctor_response, output_filepath=p
        )
    except Exception as exc:
        logger.warning("gTTS failed (%s); trying edge-tts.", exc)
        _unlink(p)

    p = _mk()
    return text_to_speech_with_edge_tts(
        input_text=doctor_response, output_filepath=p
    )


def process_inputs(audio_filepath, image_filepath):
    speech_to_text_output = transcribe_with_groq(GROQ_API_KEY=os.environ.get("GROQ_API_KEY"), 
                                                 audio_filepath=audio_filepath,
                                                 stt_model="whisper-large-v3")

    # Handle the image input
    if image_filepath:
        doctor_response = analyze_image_with_query(query=system_prompt+speech_to_text_output, encoded_image=encode_image(image_filepath), model="meta-llama/llama-4-scout-17b-16e-instruct") #model="meta-llama/llama-4-maverick-17b-128e-instruct") 
    else:
        doctor_response = "No image provided for me to analyze"

    voice_of_doctor = _doctor_voice_to_mp3(doctor_response)

    return speech_to_text_output, doctor_response, voice_of_doctor

# Create the interface
iface = gr.Interface(
    fn=process_inputs,
    inputs=[
        gr.Audio(sources=["microphone"], type="filepath"),
        gr.Image(type="filepath")
    ],
    outputs=[
        gr.Textbox(label="Speech to Text"),
        gr.Textbox(label="Doctor's Response"),
        gr.Audio(label="Doctor's voice", type="filepath", autoplay=True),
    ],
    title="AI Doctor with Vision and Voice"
)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "7860"))
    iface.launch(server_name="0.0.0.0", server_port=port, debug=os.environ.get("GRADIO_DEBUG") == "1")


#http://127.0.0.1:7860
#Q:  Hi Doctor, there is something wrong with my head. Can you tell me what it is? There is something wrong with my scalp.
#Q: Hi Doctor,there is something wrong with my hand, I see lot of redness. can you tell me what it is?