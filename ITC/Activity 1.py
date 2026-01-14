from config import HF_API_KEY
import requests
from PIL import Image
import io
import os
from colorama import init, Fore, Style
import json

F = Fore
S = Style

def query_hf_api(api_url, payload=None, files=None, method="post"):
    headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    try:
        if method.lower() == "post":
            response = requests.post(api_url, headers=headers, json=payload, files=files)
        else:
            response = requests.get(api_url, headers=headers, params=payload)
        if response.status_code != 200:
            raise Exception(f"Status {response.status_code}: {response.text}")
        return response.content
    except Exception as e:
        print(f"{F.RED} Error while calling API: {e}")
        raise

def get_basic_caption(image, model="nlpconnect/vit-gpt2-image-captioning"):
    print (f"{F.YELLOW} Generating basic caption...")
    api_url = f"https://api-inference.huggingface.co/models/{model}"
    buffered = io.BytesIO()
    image.save(buffered, format = "JPEG")
    buffered.seek(0)
    headers = {"Authorization": f"Bearer {HF_API_KEY}"}
    response = requests.post(api_url, headers=headers, data=buffered.read())
    result = response.json()
    if isinstance(result, dict) and "error" in result:
        return f"[Error] {result['error']}"
    caption = result[0].get("generated.text", "No caption generated.")
    return caption

def generate_text(prompt, model="gpt2", max_new_tokens=60):
    print(f"{F.CYAN} Generating text with prompt: {prompt}")
    api_url = f"https://api-inference.huggingface.co/models/{model}"
    payload = {"inputs": prompt, "parameters": {"max_new_tokens": max_new_tokens}}
    text_bytes = query_hf_api(api_url, payload=payload)
    try:
        result = json.loads(text_bytes.decode("utf-8"))
    except Exception as e:
        raise Exception ("Failed to decode text generation response.")
    if isinstance(result, dict) and "error" in result:
        raise Exception(result["error"])
    generated = result[0].get("generated_text", "")
    return generated

def truncate_words(text, word_limit):
    words = text.strip().split()
    return " ".join(words[:word_limit])

def print_menu():
    print(f"""{S.BRIGHT}
          {F.GREEN}=============iMAGE tEXT cONVERSION=============
          Select Output type:
          1. Caption (5 words)
          2. Description (30 words)
          3. Summary (50 words)
          4. Exit
          ========================================================
          """)
    
def main():
    image_path = input(F"{F.BLUE} Enter the path of the image for text generation. {S.RESET_ALL}")
    if not os.path.exists(image_path):
        print(f"{F.RED} The file '{image_path}' does not exist.")
        return
    try:
        image = Image.open(image_path)
    except Exception as e:
        print (f"{F.RED} Failed to open image: {e}")
        return
    
    basic_caption = get_basic_caption(image)
    print(f"{F.YELLOW} Basic caption; {S.BRIGHT}{basic_caption}\n")

    while True:
        print_menu()
        choice = input(f"{F.CYAN}Enter your choice (1-4): {S.RESET_ALL}")
        if choice == "1":
           caption = truncate_words(basic_caption, 5)
           print(f"{F.GREEN} Caption (5 words): {S.BRIGHT}{caption}\n")
        elif choice == "2":
            prompt_text = f"Expand the following caption into a detailed description in exactly 30 words: {basic_caption}"
            try:
                generated = generate_text(prompt_text, max_new_tokens=40)
                description = truncate_words(generated, 30)
                print (f"{F.GREEN} Description (30 words): {S.BRIGHT} {description}\n")
            except Exception as e:
                print(f"{F.RED} Failed to generate description: {e}")
        elif choice == "3":
            prompt_text = f"Expand the following caption into a detailed description in exactly 50 words: {basic_caption}"
            try:
                generated = generate_text(prompt_text, max_new_tokens=60)
                description = truncate_words(generated, 30)
                print (f"{F.GREEN} Summary (50 words): {S.BRIGHT} {description}\n")
            except Exception as e:
                print(f"{F.RED} Failed to generate description: {e}")
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print ("please enter a number between 1 and 4.")

if __name__ == "__main__":
    main()