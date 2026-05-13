#phase3: Setup voice of the doctor(Text to speech–TTS–model for transcription)
#step1A: Setup Text to speech–TTS–model(with gTTS)
import os
from gtts import gTTS

def text_to_speech_with_gtts_old(input_text,output_filepath):
    language="en"
    
    audioobj=gTTS(
        text=input_text,
        lang=language,
        slow=False
        )
    audioobj.save(output_filepath)

input_text="Hi this is AI with Manisha!"
output_filepath="gtts_testing.mp3"
#text_to_speech_with_gtts_old(input_text=input_text,output_filepath=output_filepath)

#step1B: Setup Text to speech–TTS–model(with ElevenLabs)
import elevenlabs
from elevenlabs.client import ElevenLabs
from elevenlabs import save
from dotenv import load_dotenv
load_dotenv()

ELEVENLABS_API_KEY=os.environ.get("ELEVENLABS_API_KEY")
client=ElevenLabs(api_key=ELEVENLABS_API_KEY)

def text_to_speech_with_elevenlabs_old(input_text,output_filepath):    
    audio=client.text_to_speech.convert(
        text=input_text,
        voice_id="EXAVITQu4vr4xnSDxMaL",
        output_format="mp3_22050_32",
        model_id="eleven_multilingual_v2",        
    )
    save(audio,output_filepath)
   
#text_to_speech_with_elevenlabs_old(input_text=input_text,output_filepath="elevenlabs_testing.mp3")
#print("Audio generated successfully")


#step2: use model to Text output to Voice
import subprocess
import platform


def text_to_speech_with_gtts(input_text,output_filepath):
    language="en"
    
    audioobj=gTTS(
        text=input_text,
        lang=language,
        slow=False
        )
    audioobj.save(output_filepath)
    os_name = platform.system()
    try:

        if os_name == "Darwin":
            subprocess.run(['afplay', output_filepath])

        elif os_name == "Windows":
            subprocess.run([
                'ffplay',
                '-nodisp',
                '-autoexit',
                output_filepath
            ])

        elif os_name == "Linux":
            subprocess.run([
                'ffplay',
                '-nodisp',
                '-autoexit',
                output_filepath
            ])

        else:
            raise OSError("Unsupported operating system")

    except Exception as e:
        print(f"Audio playback error: {e}")

input_text="Hi this is AI with Manisha! Auto play testing!!"
output_filepath="gtts_testing_autoplay.mp3"
#text_to_speech_with_gtts(input_text=input_text,output_filepath=output_filepath)

def text_to_speech_with_elevenlabs(input_text,output_filepath):    
    audio=client.text_to_speech.convert(
        text=input_text,
        voice_id="EXAVITQu4vr4xnSDxMaL",
        output_format="mp3_22050_32",
        model_id="eleven_multilingual_v2",        
    )
    save(audio,output_filepath)
    os_name = platform.system()
    try:

        if os_name == "Darwin":
            subprocess.run(['afplay', output_filepath])

        elif os_name == "Windows":
            subprocess.run([
                'ffplay',
                '-nodisp',
                '-autoexit',
                output_filepath
            ])

        elif os_name == "Linux":
            subprocess.run([
                'ffplay',
                '-nodisp',
                '-autoexit',
                output_filepath
            ])

        else:
            raise OSError("Unsupported operating system")

    except Exception as e:
        print(f"Audio playback error: {e}")


if __name__ == "__main__":
    text_to_speech_with_elevenlabs(
        input_text=input_text,
        output_filepath="elevenlabs_testing_autoplay.mp3",
    )
