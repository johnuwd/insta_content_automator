import os
from instagrapi import Client

SESSION_FILE = "session.json"

def login_user(username, password):
    """
    Logs in to Instagram using session caching to avoid bans.
    """
    cl = Client()
    
    # 1. Try to load past session
    if os.path.exists(SESSION_FILE):
        print("💾 Loading saved session...")
        try:
            cl.load_settings(SESSION_FILE)
            cl.login(username, password) # Validates session, doesn't re-login if valid
            print("✅ Session valid. Logged in without password!")
            return cl
        except Exception as e:
            print(f"⚠️ Saved session failed/expired: {e}")
            # If session fails, we fall through to fresh login below

    # 2. Fresh Login (if session didn't work)
    print("🔐 Attempting fresh login...")
    try:
        cl.login(username, password)
        print("✅ Fresh login successful!")
    except Exception as e:
        # HANDLE 2FA / CHALLENGE
        if "challenge_required" in str(e) or "feedback_required" in str(e):
            print("\n🚨 INSTAGRAM CHALLENGE REQUIRED 🚨")
            print("Instagram suspects a bot. Please follow these steps:")
            print("1. Log in to Instagram on your PHONE (connected to this same WiFi).")
            print("2. Confirm 'It was me' if a popup appears.")
            print("3. Wait 1-2 hours before retrying this script.")
            raise Exception("Manual verification required on phone.")
        else:
            raise e # Re-raise other errors

    # 3. Save Session for next time
    cl.dump_settings(SESSION_FILE)
    print("💾 Session settings saved to 'session.json'")
    
    return cl