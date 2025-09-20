import sounddevice as sd
import numpy as np
import scipy.io.wavfile as wav
import subprocess
import json
import re

# Recording settings
DURATION = 4  # seconds
SAMPLE_RATE = 16000
DEVICE_ID = 1   # your mic index

# Paths
MODEL_PATH = r"C:\\Users\\Riddhima\\OneDrive\\Desktop\\Health Chatbot\\whisper.cpp\\models\\ggml-base.bin"
WHISPER_CLI = r"C:\\Users\\Riddhima\\OneDrive\\Desktop\\Health Chatbot\\whisper.cpp\\build\\bin\\Release\\whisper-cli.exe"
DATASET_PATH = "dataset.json"  # same folder as chat.py

def record_voice(filename="input.wav", prompt="🎤 Speak now..."):
    print(prompt)
    audio = sd.rec(
        int(DURATION * SAMPLE_RATE),
        samplerate=SAMPLE_RATE,
        channels=1,
        dtype=np.int16,
        device=DEVICE_ID
    )
    sd.wait()
    wav.write(filename, SAMPLE_RATE, audio)
    return filename

# def transcribe(filename="input.wav"):
#     cmd = [WHISPER_CLI, "-m", MODEL_PATH, "-f", filename, "--language", "en"]
#     result = subprocess.run(cmd, capture_output=True, text=True)
#     transcript = result.stdout.strip()
#     # Clean text
#     cleaned = re.sub(r"\[.*?\]", "", transcript)
#     cleaned = re.sub(r"[^a-zA-Z\s]", "", cleaned).strip().lower()
#     return cleaned
# def transcribe(filename="input.wav"):
#     cmd = [WHISPER_CLI, "-m", MODEL_PATH, "-f", filename, "--language", "en"]
#     result = subprocess.run(cmd, capture_output=True, text=True)
#     transcript = result.stdout.strip()

#     # Remove timestamps like [00:00:00.000 --> 00:00:02.600]
#     cleaned = re.sub(r"\[.*?\]", "", transcript)
#     cleaned = re.sub(r"\d{2}:\d{2}:\d{2}\.\d{3}\s-->\s\d{2}:\d{2}:\d{2}\.\d{3}", "", cleaned)

#     # Keep only letters and spaces
#     cleaned = re.sub(r"[^a-zA-Z\s]", "", cleaned).strip().lower()
#     return cleaned
def transcribe(filename="input.wav"):
    cmd = [WHISPER_CLI, "-m", MODEL_PATH, "-f", filename, "--language", "en"]
    result = subprocess.run(cmd, capture_output=True, text=True)
    transcript = result.stdout.strip()

    # Remove timestamps and [brackets]
    cleaned = re.sub(r"\[.*?\]", "", transcript)  # remove [....]
    cleaned = re.sub(r"\d{2}:\d{2}:\d{2}\.\d{3}", "", cleaned)  # remove times like 00:00:02.000
    cleaned = cleaned.replace("-->", "")  # remove arrow if left
    cleaned = re.sub(r"[^a-zA-Z\s]", "", cleaned)  # keep only words
    cleaned = cleaned.strip().lower()

    return cleaned

def search_dataset(symptom_text):
    with open(DATASET_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Direct match
    for item in data:
        if item["symptom"].lower() in symptom_text:
            return item

    # Word-based partial match
    for item in data:
        words = item["symptom"].lower().split()
        if any(word in symptom_text for word in words):
            return item

    return None

# def chatbot():
#     # Step 1: Ask for symptom
#     record_voice(prompt="🎤 Please say your symptom...")
#     symptom_text = transcribe()
#     print("📢 You said:", symptom_text)

#     item = search_dataset(symptom_text)
#     if not item:
#         print("❌ No matching disease found in dataset.")
#         return

#     # Step 2: Show summary + ask question
#     print("\n🤖 Chatbot Response:")
#     print("🦠 Disease:", item["disease"])
#     print("📄 Summary:", item["summary"])
#     print("❓ Question:", item["questions"])

#     # Step 3: Record user answer (optional)
#     record_voice("answer.wav", prompt="🎤 Please answer the question...")
#     answer_text = transcribe("answer.wav")
#     print("📢 You answered:", answer_text)

#     # Step 4: Give first aid
#     print("\n⛑ First Aid Advice:", item["first_aid"])


# def chatbot():
#     # Step 1: Ask for symptom
#     record_voice(prompt="🎤 Please say your symptom...")
#     symptom_text = transcribe()
#     print("📢 Raw text after cleaning:", symptom_text)  # debug print
def chatbot():
    # Step 1: Ask for symptom
    record_voice(prompt="🎤 Please say your symptom...")
    symptom_text = transcribe()
    print("📢 Raw text after cleaning:", symptom_text)

    # Step 2: Search in dataset
    item = search_dataset(symptom_text)
    if not item:
        print("❌ No matching disease found in dataset.")
        return

    print("\n🤖 Chatbot Response:")
    print("🦠 Disease:", item["disease"])
    print("📄 Summary:", item["summary"])
    print("❓ Question:", item["questions"])

    # Step 3: Record user answer
    record_voice("answer.wav", prompt="🎤 Please answer the question...")
    answer_text = transcribe("answer.wav")
    print("📢 You answered:", answer_text)

    # Step 4: First aid
    print("\n⛑ First Aid Advice:", item["first_aid"])



# ✅ Correct main block
if __name__ == "__main__":
    chatbot()
