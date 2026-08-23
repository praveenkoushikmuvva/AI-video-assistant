from utils.audio_processor import process_input
from core.transcriber import transcribe_all
source = "https://youtu.be/Lg-meK5IU8Q?si=JPb9DGZgPButzWqc"
chunks = process_input(source)
print(transcribe_all(chunks))