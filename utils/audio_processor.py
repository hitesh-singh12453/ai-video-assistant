import yt_dlp  # github repo
from pydub import AudioSegment # use during chunking
import os

DOWNLOAD_DIR ='downloads' # store downloaded items
os.makedirs(DOWNLOAD_DIR , exist_ok = True)

def download_youtube_audio(url :str) ->str:
    output_path = os.path.join(DOWNLOAD_DIR, "%(title)s.%(ext)s")
    ydl_opts = {                                # config of youtube vdo
        "format": "bestaudio/best",
        "outtmpl": output_path,
        "postprocessors": [
            {
                "key": "FFmpegExtractAudio",
                "preferredcodec": "wav",
                "preferredquality": "192",
            }
        ],
        "quiet": True,   # supress download progress in logs
        "verbose": True,
        "remote_components": ["ejs:github"],
        "force_ipv4": True,
        "extractor_args": {
            
            "youtube": ["player_client=visionos"]
            },
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        print("Starting yt-dlp download...")
        info = ydl.extract_info(url, download=True)
        filename = ydl.prepare_filename(info).replace(".webm", ".wav").replace(".m4a", ".wav")
    return filename

#data = download_youtube_audio("https://www.youtube.com/watch?v=T__1QViXUxk")


# converting input audio to wav format  bcz whisper uses these
def convert_to_wav(input_path: str) -> str:
    """Convert any audio/video file to WAV format using pydub."""
    output_path = os.path.splitext(input_path)[0] + "_converted.wav"
    audio = AudioSegment.from_file(input_path)     #auto detect type of file(mp3/mp4..)
    audio = audio.set_channels(1).set_frame_rate(16000) #16khz  # set_channels(1) -> set to monoaudio
    audio.export(output_path, format="wav")  # saving in clean wav format
    return output_path

#data_final = convert_to_wav(data)

# chunking audio 
def chunk_audio(wav_path : str , chunk_minutes : int = 10) -> list:
    audio = AudioSegment.from_wav(wav_path)
    chunk_ms = chunk_minutes * 60 * 1000  # milisecond

    chunks = []

    for i, start in enumerate(range(0,len(audio),chunk_ms)):
        chunk = audio[start : start + chunk_ms]
        chunk_path = f"{wav_path}_chunk_{i}.wav"
        chunk.export(chunk_path , format = "wav")  # save chunk path

        chunks.append(chunk_path)
    
    return chunks

#print(chunk_audio(data_final))


# trigger 
def process_input(source: str) -> list:
    if source.startswith("http://") or source.startswith("https://"):
        print("Detected YouTube URL. Downloading audio...")
        wav_path = download_youtube_audio(source)
    else:
        print("Detected local file. Converting to WAV...")
        wav_path = convert_to_wav(source)

    print("Chunking audio...")
    chunks = chunk_audio(wav_path)
    print(f"Audio ready — {len(chunks)} chunk(s) created.")
    return chunks

