import os
import random
import time
import requests
import textwrap
from dotenv import load_dotenv
from openai import OpenAI
from PIL import Image, ImageDraw, ImageFont, ImageOps
from instagrapi import Client
import json
from src.config import CATEGORY_LIST, CONTENT_CONFIG, HASHTAGS
from src.utils.rest_api import RestAPI
from src.utils.rest_api import RestAPI 
from src.utils.history import load_history, save_topic
from src.utils.insta_login import login_user
from src.utils import video_utils
import re

from src.utils import telegram_utils

# Load API keys
load_dotenv()

# --- CONFIGURATION ---
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
LEONARDO_API_KEY = os.getenv("LEONARDO_API_KEY")
IG_USERNAME = os.getenv("INSTAGRAM_USERNAME")
IG_PASSWORD = os.getenv("INSTAGRAM_PASSWORD")


# --- STEP 1: GENERATE FRESH TOPIC (DYNAMIC) ---
def generate_fresh_topic(category, used_topics):
    print(f"🧠 Brainstorming new topic for category: '{category}'...")
    
    # FETCH THE SPECIFIC PROMPT FOR THIS CATEGORY
    try:
        raw_prompt = CONTENT_CONFIG[category]["topic_prompt"]
    except KeyError:
        print(f"❌ Error: Category '{category}' not found in config.")
        return None

    # Format the prompt
    avoid_list = ", ".join(used_topics[-50:]) 
    prompt = raw_prompt.replace("{avoid_list}", avoid_list)
    
    url = "https://api.groq.com/openai/v1/chat/completions"
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {GROQ_API_KEY}"
    }

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [{"role": "user", "content": prompt}]
    }

    response = RestAPI.request(url=url, method="POST", headers=headers, payload=payload)
    response.raise_for_status()
    
    new_topic = response.json()['choices'][0]['message']['content'].strip().replace('"', '')
    print(f"💡 New Topic Selected: {new_topic}")
    return new_topic


# --- FOLDER SETUP ---
def setup_folders(topic_name, category):
    # Organize by Category -> Topic
    safe_topic = "".join(x for x in topic_name if x.isalnum() or x in (' ', '-', '_')).strip().replace(' ', '_')
    safe_cat = category.replace(' ', '_')
    
    base_dir = os.path.join("output", safe_cat, safe_topic)
    raw_dir = os.path.join(base_dir, "Raw_images")
    final_dir = os.path.join(base_dir, "Final_images")
    
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(final_dir, exist_ok=True)
    return raw_dir, final_dir

# --- STEP 2: GENERATE CONTENT (DYNAMIC) ---
def get_carousel_content(topic, category):
    print(f"⚡ Writing story for '{topic}'...")

    # FETCH THE SPECIFIC SCRIPT PROMPT
    try:
        raw_prompt = CONTENT_CONFIG[category]["script_prompt"]
    except KeyError:
        return None

    # Format the prompt
    prompt_text = raw_prompt.replace("{topic}", topic)

    url = "https://api.groq.com/openai/v1/chat/completions"
    
    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {GROQ_API_KEY}"
    }

    
    # --- THE FIX IS HERE ---
    # We changed 'input' to 'messages'
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "user", "content": prompt_text}
        ]
    }

    try:
        # response = requests.post(url, json=payload, headers=headers)
        response = RestAPI.request(url=url, method="POST", headers=headers, payload=payload)
        response.raise_for_status() 
        
        data = response.json()
        
        # Parse the content
        content_string = data['choices'][0]['message']['content']
        
        # --- 🛠️ THE NUCLEAR CLEANER 🛠️ ---
        print("🧹 Cleaning AI Response...")
        
        # 1. Remove Markdown Code Blocks
        content_string = content_string.replace("```json", "").replace("```", "").strip()

        # 2. GLOBAL REPLACE: Turn ALL '{{' into '{' and '}}' into '}'
        # This fixes the nested objects inside the "slides" list
        if "{{" in content_string:
            print("⚠️ Detected double braces. Fixing globally...")
            content_string = content_string.replace("{{", "{").replace("}}", "}")

        # 3. Parse
        try:
            parsed_json = json.loads(content_string)
            return parsed_json
            
        except json.JSONDecodeError as e:
            print(f"❌ JSON Parse Failed: {e}")
            # Last Resort: Regex to find the first { and last }
            try:
                match = re.search(r'\{.*\}', content_string, re.DOTALL)
                if match:
                    fixed_str = match.group().replace("{{", "{").replace("}}", "}")
                    return json.loads(fixed_str)
            except:
                print(f"💀 Fatal Error. Raw output:\n{content_string}")
                raise ValueError("Could not parse JSON.")
    except Exception as e:
        print(f"❌ Error generating content: {e}")
        return None

# --- STEP 2: GENERATE IMAGE (RestAPI + Fixed JSON) ---
def generate_image(prompt, index, folder_path):
    print(f"🎨 Generating image for Slide {index+1} (Budget Mode)...")
    
    url = "https://cloud.leonardo.ai/api/rest/v1/generations"
    headers = {
        "accept": "application/json",
        "content-type": "application/json",
        "authorization": f"Bearer {LEONARDO_API_KEY}"
    }
    
    # CHEAPEST SETTINGS POSSIBLE
    payload = {
        "alchemy": False,
        "photoReal": False,
        "promptMagic": False,     # Ensure this is OFF
        
        # Lower resolution (SD 1.5 Native Resolution)
        # 512x768 is a good vertical aspect ratio for phones
        "height": 512, 
        "width": 512,             
        
        # DreamShaper v3.2 (SD 1.5 based) - Much cheaper than v7 (SDXL)
        "modelId": "ac614f96-1082-45bf-be9d-757f2d31c174", 
        
        "prompt": prompt,
        "num_images": 1,
        "guidance_scale": 7
    }
    
    
    
    # 1. Start Generation (Using your RestAPI class)
    # The RestAPI class returns the parsed JSON dictionary directly
    data = RestAPI.request(url=url, method="POST", headers=headers, payload=payload).json()
    
    if not data:
        print("❌ Failed to start image generation.")
        return None

    # The POST response uses 'sdGenerationJob'
    try:
        generation_id = data['sdGenerationJob']['generationId']
        print(f"⏳ Job started (ID: {generation_id}). Waiting for completion...")
    except KeyError:
        print(f"❌ Error: Unexpected response format from Leonardo POST: {data}")
        return None

    # 2. Poll for Status
    for i in range(12): # Wait up to 60 seconds
        time.sleep(5)
        
        check_url = f"https://cloud.leonardo.ai/api/rest/v1/generations/{generation_id}"
        
        # Check status (Using your RestAPI class)
        check_data = RestAPI.request(url=check_url, method="GET", headers=headers).json()
        
        if check_data:
            # FIX: The GET response uses 'generations_by_pk'
            generation_info = check_data.get('generations_by_pk')
            
            if generation_info:
                images = generation_info.get('generated_images', [])
                
                # If images exist, the job is done
                if len(images) > 0:
                    image_url = images[0]['url']
                    print(f"⬇️ Downloading image...")
                    
                    # Note: We use standard requests here because RestAPI expects JSON response,
                    # but this returns binary image data.
                    img_data = requests.get(image_url).content
                    
                    filename = os.path.join(folder_path, f"slide_{index}.jpg")
                    with open(filename, 'wb') as handler:
                        handler.write(img_data)
                    return filename
                    
                elif generation_info.get('status') == 'FAILED':
                    print("❌ Generation Failed on Leonardo side.")
                    return None
        
    print("❌ Timeout: Image generation took too long.")
    return None

def create_standard_portrait_post(image_path, text, topic_title, save_folder, index, is_last_slide=False):
    """
    Creates a High-Quality Instagram Portrait (1080x1350).
    FIXED: Title is now smaller and spreads horizontally.
    """
    # --- 1. CONFIGURATION ---
    TARGET_WIDTH = 1080
    TARGET_HEIGHT = 1350
    
    # Colors
    COLOR_BG = "black"
    COLOR_TITLE = "#FFD700"  # Gold
    COLOR_TEXT = "white"
    COLOR_CTA = "#FFFF00"    # Yellow
    
    # Fonts
    FONT_PATH = "impact.ttf" 
    # CHANGE 1: Reduced Title Font Size (was 75)
    TITLE_FONT_SIZE = 55     
    BODY_FONT_SIZE = 45      
    CTA_FONT_SIZE = 30
    
    # Dimensions
    TITLE_AREA_H = 180       # Space reserved for Title on Slide 1
    TEXT_AREA_H = 350        # Space reserved for Text at bottom
    TEXT_PADDING = 60
    
    # --- 2. IMAGE PROCESSING (UPSCALING) ---
    raw_img = Image.open(image_path).convert("RGB")
    
    if index == 0:
        img_target_h = TARGET_HEIGHT - TITLE_AREA_H - TEXT_AREA_H
        paste_y = TITLE_AREA_H
    else:
        img_target_h = TARGET_HEIGHT - TEXT_AREA_H
        paste_y = 0

    resized_img = ImageOps.fit(
        raw_img, 
        (TARGET_WIDTH, img_target_h), 
        method=Image.Resampling.LANCZOS,
        centering=(0.5, 0.5)
    )

    # --- 3. CREATE CANVAS ---
    final_img = Image.new("RGB", (TARGET_WIDTH, TARGET_HEIGHT), COLOR_BG)
    draw = ImageDraw.Draw(final_img)
    final_img.paste(resized_img, (0, paste_y))

    # --- 4. TEXT PREPARATION ---
    try:
        title_font = ImageFont.truetype(FONT_PATH, TITLE_FONT_SIZE)
        body_font = ImageFont.truetype(FONT_PATH, BODY_FONT_SIZE)
        cta_font = ImageFont.truetype(FONT_PATH, CTA_FONT_SIZE)
    except:
        title_font = ImageFont.load_default()
        body_font = ImageFont.load_default()
        cta_font = ImageFont.load_default()

    # Clean Body Text
    clean_text = text.strip().upper()
    for phrase in ["DID YOU KNOW?", "DID U KNOW"]:
        if clean_text.startswith(phrase):
            clean_text = clean_text.replace(phrase, "").strip()
    clean_text = clean_text.lstrip(":,-. ")

    # Wrap Body Text
    max_text_width = TARGET_WIDTH - (TEXT_PADDING * 2)
    avg_char_w = BODY_FONT_SIZE * 0.45
    body_lines = textwrap.wrap(clean_text, width=int(max_text_width / avg_char_w))

    # --- 5. DRAWING ---

    # A. DRAW TITLE (Slide 1 Only) - FIXED
    if index == 0:
        clean_title = topic_title.upper()
        
        # CHANGE 2: Calculate dynamic width for title (make it horizontal)
        avg_title_char_w = TITLE_FONT_SIZE * 0.5 
        title_wrap_width = int(max_text_width / avg_title_char_w)
        
        # CHANGE 3: Use the wider wrap (was fixed at 18, now likely ~35-40)
        title_lines = textwrap.wrap(clean_title, width=title_wrap_width)
        
        # Center title vertically in the top area
        total_title_h = len(title_lines) * TITLE_FONT_SIZE
        # Ensure it doesn't overlap if title is still too long
        if total_title_h > TITLE_AREA_H:
             current_title_y = 10 # Start near top if huge
        else:
             current_title_y = (TITLE_AREA_H - total_title_h) / 2
        
        for line in title_lines:
            bbox = draw.textbbox((0, 0), line, font=title_font)
            w = bbox[2] - bbox[0]
            x = (TARGET_WIDTH - w) / 2
            draw.text((x, current_title_y), line, font=title_font, fill=COLOR_TITLE)
            current_title_y += TITLE_FONT_SIZE + 5

    # B. DRAW BODY TEXT
    total_body_h = len(body_lines) * (BODY_FONT_SIZE + 10)
    bottom_area_start = TARGET_HEIGHT - TEXT_AREA_H
    text_start_y = bottom_area_start + (TEXT_AREA_H - total_body_h) / 2
    
    for line in body_lines:
        bbox = draw.textbbox((0, 0), line, font=body_font)
        w = bbox[2] - bbox[0]
        x = (TARGET_WIDTH - w) / 2
        draw.text((x, text_start_y), line, font=body_font, fill=COLOR_TEXT)
        text_start_y += BODY_FONT_SIZE + 10

    # --- 6. SAVE ---
    output_filename = os.path.join(save_folder, f"final_slide_{index}.jpg")
    final_img.save(output_filename, quality=95, subsampling=0)
    return output_filename

def upload_stories_with_highlight(folder_path, category_name):
    print(f"🚀 Preparing to upload Stories to Category: '{category_name}'")
    
    # 1. Get and sort images
    # We sort by number (slide_0, slide_1) so the story order is correct
    files = os.listdir(folder_path)
    image_files = [f for f in files if f.endswith(('.jpg', '.png'))]
    
    if not image_files:
        print("❌ No images found in folder!")
        return

    try:
        # Sort based on the number in the filename (e.g., final_slide_0.jpg)
        image_files.sort(key=lambda x: int(x.split('_')[-1].split('.')[0]))
    except:
        image_files.sort() # Fallback to alphabetical

    image_paths = [os.path.join(folder_path, f) for f in image_files]

    cl = login_user(IG_USERNAME, IG_PASSWORD)
    
    # # 2. Login
    # cl = Client()
    # try:
    #     cl.login(IG_USERNAME, IG_PASSWORD)
    # except Exception as e:
    #     print(f"❌ Login failed: {e}")
    #     return

    # 3. Check for existing Highlight
    highlight_id = get_highlight_id(cl, category_name)
    
    posted_story_ids = []

    # 4. Upload Loop
    for img_path in image_paths:
        print(f"📤 Uploading Story: {os.path.basename(img_path)}...")
        
        try:
            # Upload as Story
            media = cl.photo_upload_to_story(img_path)
            story_id = media.pk
            posted_story_ids.append(story_id)
            
            # If Highlight exists, add immediately
            if highlight_id:
                print(f"   ↳ Adding to '{category_name}' highlight...")
                cl.highlight_add_story(highlight_id, story_id)
                time.sleep(3) # Safety pause
            
            time.sleep(5) # Pause between uploads to avoid spam detection
            
        except Exception as e:
            print(f"❌ Error uploading {img_path}: {e}")

    # 5. Create NEW Highlight (if it didn't exist)
    # We can only create a highlight if we have successfully posted stories
    if not highlight_id and len(posted_story_ids) > 0:
        print(f"✨ Creating NEW Highlight '{category_name}'...")
        try:
            # Create highlight using the stories we just posted
            # Note: Cover image will default to the first story
            cl.highlight_create(category_name, posted_story_ids)
            print(f"🎉 Created new highlight: {category_name}")
        except Exception as e:
            print(f"❌ Failed to create highlight: {e}")

    print(f"🏁 Process complete for '{category_name}'!")


def get_highlight_id(cl, category_name):
    """
    Searches for an existing highlight by name.
    Returns the Highlight ID if found, otherwise returns None.
    """
    try:
        # Get your own user ID
        my_user_id = cl.user_id
        
        # Fetch all your highlights
        highlights = cl.user_highlights(my_user_id)
        
        print(f"🔍 Searching {len(highlights)} highlights for '{category_name}'...")
        
        for h in highlights:
            # Check title (case-insensitive)
            if h.title.lower() == category_name.lower():
                print(f"✅ Found existing highlight: {h.title} (ID: {h.pk})")
                return h.pk
                
        print(f"🆕 No highlight found for '{category_name}'. A new one will be created.")
        return None
        
    except Exception as e:
        print(f"⚠️ Error fetching highlights: {e}")
        return None

# --- STEP 4: UPLOAD TO FEED (CAROUSEL) ---
def upload_carousel_to_feed(folder_path, caption):
    print(f"🚀 Preparing to upload Carousel to Feed...")
    
    # 1. Get and sort images
    files = os.listdir(folder_path)
    image_files = [f for f in files if f.endswith(('.jpg', '.png'))]
    
    if not image_files:
        print("❌ No images found!")
        return

    # Sort numerically
    try:
        image_files.sort(key=lambda x: int(x.split('_')[-1].split('.')[0]))
    except:
        image_files.sort()

    image_paths = [os.path.join(folder_path, f) for f in image_files]
    
    cl = login_user(IG_USERNAME, IG_PASSWORD)

    # 3. Upload Album
    print(f"📤 Uploading {len(image_paths)} images to Feed...")
    try:
        media = cl.album_upload(
            paths=image_paths,
            caption=caption
        )
        print(f"🎉 Posted to Feed successfully! Link: https://www.instagram.com/p/{media.code}/")
        return media
    except Exception as e:
        print(f"❌ Upload failed: {e}")



# --- MAIN EXECUTION ---
if __name__ == "__main__":
    try:
        # 1. Randomizer: Pick from the LIST keys
        selected_category = random.choice(CATEGORY_LIST)
        # selected_category = "Motivation"
        print(f"🎲 Random Category Selected: {selected_category}")

        # 2. Load History
        used_topics = load_history()
        
        # 3. Generate Topic (Uses the category-specific prompt)
        topic = generate_fresh_topic(selected_category, used_topics)
        
        # 3. Setup Folders
        raw_folder, final_folder = setup_folders(topic,selected_category)
        
        # 4. Get Content
        content = get_carousel_content(topic, selected_category)
        
        raw_caption = content.get('caption', f"Deep dive into {topic}")
        
        # B. Get the "Power Set" hashtags for this category
        # This automatically pulls the #upsc or #techindia tags
        category_tags = HASHTAGS.get(selected_category, "")
        
        # C. Combine them
        full_caption = f"{raw_caption}\n\n{category_tags}"
        
        print(f"📝 Final Caption Preview:\n{full_caption[:100]}...")
        
        final_images_list = []
        
        for i, slide in enumerate(content['slides']):
            print(f"\n--- Processing Slide {i+1}")
            raw_img_path = generate_image(slide['image_prompt'], i, raw_folder)
            
            if raw_img_path:
                # Check if this is the last slide
                is_last = (i == len(content['slides']) - 1)
                # USE THE NEW FUNCTION
                final_img_path = create_standard_portrait_post(raw_img_path, slide['text'], topic, final_folder, i, is_last)
                final_images_list.append(final_img_path)
                print(f"✅ Created final image: {os.path.basename(final_img_path)}")
            else:
                print("Skipping slide due to generation error.")

       # 6. Save History & Upload
        if len(final_images_list) > 0:
            print(f"\n✅ Saving '{topic}' to history file...")
            save_topic(topic)  # <--- SAVES HERE
            
            print(f"✅ Ready to upload!")
            # upload_stories_with_highlight(final_folder, selected_category)
            upload_carousel_to_feed(final_folder, full_caption)
            
            reel_path = video_utils.create_instagram_reel(final_folder, selected_category, final_folder,"src/resources/audio")
            if reel_path:
                telegram_utils.send_file_to_telegram(reel_path, caption=topic)
        
    except Exception as e:
        print(f"❌ Error: {e}")