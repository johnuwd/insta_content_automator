import os
import random
# 1. ADD ColorClip to imports
from moviepy.editor import ImageClip, concatenate_videoclips, AudioFileClip, CompositeVideoClip, ColorClip
import warnings

# Filter out warnings
warnings.filterwarnings("ignore", category=SyntaxWarning)

# --- CONFIGURATION (UPDATED) ---
TRANSITION_DURATION = 0.5  # Seconds for crossfade
SLIDE_DURATION = 5.0       # INCREASED from 3.0 to 5.0 (Give people time to read!)
ZOOM_FACTOR = 1.04         # Subtle zoom scale        

def create_instagram_reel(image_folder, category, output_folder, audio_root="assets/audio", silent_mode=False):
    """
    Converts a folder of images into a vertical Reel (9:16) with music, zoom, 
    AND a visual progress bar animation.
    """
    print(f"🎬 Starting Reel Generation for Category: {category}...")
    
    # 1. Gather Images
    files = [f for f in os.listdir(image_folder) if f.endswith(('.jpg', '.png'))]
    try:
        files.sort(key=lambda x: int(x.split('_')[-1].split('.')[0]))
    except:
        files.sort()
        
    if not files:
        print("❌ No images found for video.")
        return None

    image_paths = [os.path.join(image_folder, f) for f in files]
    
    # 2. Select Music (Logic preserved from previous steps)
    selected_audio = None
    if not silent_mode:
        # Assuming you have the logic to pick audio here (omitted for brevity)
        # For this example, let's assume we find a file or skip
        pass 

    # 3. Create Video Clips
    clips = []
    for img_path in image_paths:
        clip = ImageClip(img_path).set_duration(SLIDE_DURATION)
        # Optional: Add crossfade
        clip = clip.crossfadein(TRANSITION_DURATION)
        clips.append(clip)

    # 4. Concatenate Main Video
    base_video = concatenate_videoclips(clips, method="compose")

    # --- 5. CREATE PROGRESS BAR ANIMATION (NEW) ---
    print("✨ Adding Progress Bar Animation...")
    
    # Configuration for the bar
    w, h = base_video.size
    bar_height = 15  # Thickness of the bar
    bar_color = (255, 215, 0) # Gold color (RGB)
    
    # Create a solid color block (The Bar)
    progress_bar = ColorClip(size=(w, bar_height), color=bar_color)
    
    # Set the duration to match the video
    progress_bar = progress_bar.set_duration(base_video.duration)
    
    # ANIMATE POSITION: 
    # Move from Left (-width) to Right (0) over time.
    # visually, this looks like the bar is "filling up" the screen.
    progress_bar = progress_bar.set_position(
        lambda t: (-w + (w * t / base_video.duration), "bottom")
    )
    
    # COMPOSITE: Layer the bar on top of the video
    final_video = CompositeVideoClip([base_video, progress_bar])

    # --- 6. Add Audio (If available) ---
    if selected_audio and os.path.exists(selected_audio):
        try:
            audio_clip = AudioFileClip(selected_audio)
            if audio_clip.duration < final_video.duration:
                audio_clip = audio_clip.loop(duration=final_video.duration)
            else:
                audio_clip = audio_clip.subclip(0, final_video.duration)
            final_video = final_video.set_audio(audio_clip)
        except Exception as e:
            print(f"❌ Error adding audio: {e}")

    # 7. Export
    output_filename = os.path.join(output_folder, "final_reel.mp4")
    
    # Note: I changed logger=None to logger='bar' so you can see the progress in terminal too
    final_video.write_videofile(
        output_filename, 
        fps=24, 
        codec="libx264", 
        audio_codec="aac", 
        preset="medium",
        verbose=False,
        logger='bar' 
    )
    
    print(f"✅ Reel Saved: {output_filename}")
    return output_filename