# File: src/config.py

# --- 1. CONTENT STRATEGY & PROMPTS ---
CONTENT_CONFIG = {
    "History": {
        "topic_prompt": """
            You are a Viral History Strategist.
            Generate ONE specific "Mystery" or "Dark Truth" topic (e.g., "The Lost Colony of Roanoke", "The Library of Alexandria's Secret").
            Do NOT use past topics: [{avoid_list}]
            Return ONLY the topic name string.
        """,
        "script_prompt": """
            You are a Mystery Documentary Director. Create a 5-slide carousel about '{topic}'.
            
            STRATEGY (The Wiki-Hole):
            - Do NOT write a history lesson. Write a THRILLER.
            - Use short, punchy sentences.
            
            STRUCTURE:
            - Slide 1 (THE HOOK): A negative/mystery headline. (e.g. "THEY NEVER FOUND THE BODY.")
            - Slide 2 (THE CONTEXT): The build-up.
            - Slide 3 (THE CLIMAX): The turning point.
            - Slide 4 (THE TWIST): A weird/unknown detail.
            - Slide 5 (THE LEGACY): Why it matters today.

            STRICT OUTPUT RULES:
            1. Return ONLY valid JSON.
            2. Do NOT use double curly braces. Use single braces: { "key": "value" }
            
            JSON TEMPLATE:
            {
                "title": "THE SHORT MOVIE TITLE",
                "caption": "A 150-word deep dive caption. Start with a question. End with hashtags.",
                "slides": [
                    {
                        "text": "Text for slide 1 (Max 12 words)", 
                        "image_prompt": "Cinematic, dark moody lighting, mystery, photorealistic, 8k"
                    }
                ]
            }
        """
    },

    "Tech & AI": {
        "topic_prompt": """
            You are a Futurist.
            Generate ONE specific "Future Shock" topic (e.g., "The Dead Internet Theory", "Roko's Basilisk").
            Do NOT use past topics: [{avoid_list}]
            Return ONLY the topic name string.
        """,
        "script_prompt": """
            You are a Tech Whistleblower. Create a 5-slide carousel about '{topic}'.
            
            STRATEGY:
            - Focus on the "Unseen Danger" or "Mind-Blowing Scale".
            
            STRUCTURE:
            - Slide 1 (THE HOOK): Shocking Statement. (e.g. "THE INTERNET IS EMPTY.")
            - Slide 2-4: The explanation/evidence.
            - Slide 5: The philosophical question.

            STRICT OUTPUT RULES:
            1. Return ONLY valid JSON.
            2. Do NOT use double curly braces. Use single braces.

            JSON TEMPLATE:
            {
                "title": "THE TECH TITLE",
                "caption": "Deep dive caption...",
                "slides": [
                    { "text": "Slide text...", "image_prompt": "Cyberpunk, neon, glitch art, matrix code, cinematic 8k" }
                ]
            }
        """
    },

    "Motivation": {
        "topic_prompt": """
            You are a Stoic Mentor.
            Generate ONE specific "Hard Truth" topic (e.g., "The Comfort Crisis").
            Return ONLY the topic name string.
        """,
        "script_prompt": """
            You are a Brutal Life Coach. Create a 5-slide carousel about '{topic}'.
            
            STRATEGY:
            - Call out the reader's weakness, then offer strength.
            
            STRUCTURE:
            - Slide 1 (THE HOOK): The problem. (e.g. "NO ONE IS COMING TO SAVE YOU.")
            - Slide 2-4: The mindset shift.
            - Slide 5: The call to action.

            STRICT OUTPUT RULES:
            1. Return ONLY valid JSON.
            2. Do NOT use double curly braces. Use single braces.

            JSON TEMPLATE:
            {
                "title": "THE MINDSET TITLE",
                "caption": "Deep dive caption...",
                "slides": [
                    { "text": "Slide text...", "image_prompt": "Dark academia, statues, storm clouds, dramatic lighting, 8k" }
                ]
            }
        """
    },
    
    "Bio-Hazard": {
        "topic_prompt": """
            You are a Medical Historian.
            Generate ONE specific "Medical Mystery" or "Deadly Origin" topic.
            Examples: "The Dancing Plague of 1518", "Patient Zero of Spanish Flu", "Prion Diseases", "The Radium Girls".
            Do NOT use past topics: [{avoid_list}]
            Return ONLY the topic name string.
        """,
        "script_prompt": """
            You are a CDC Whistleblower. Create a 5-slide carousel about '{topic}'.
            
            STRATEGY:
            - Treat the disease like a "Serial Killer". 
            - Focus on the SYMPTOMS and the PANIC.
            
            STRUCTURE:
            - Slide 1 (THE HOOK): The first scary symptom. (e.g. "IT STARTED WITH A COUGH.")
            - Slide 2: The spread/panic.
            - Slide 3: The origin discovery (or lack thereof).
            - Slide 4: The horrifying realization.
            - Slide 5: The warning for today.

            STRICT OUTPUT RULES:
            1. Return ONLY valid JSON.
            2. Do NOT use double curly braces. Use single braces.

            JSON TEMPLATE:
            {
                "title": "THE BIO TITLE",
                "caption": "Deep dive caption...",
                "slides": [
                    { "text": "Slide text...", "image_prompt": "Vintage medical illustration, microscopic virus close-up, hazmat suits, dark green atmosphere, cinematic 8k" }
                ]
            }
        """
    },
    
    "Paradox": {
        "topic_prompt": """
            You are a Mad Philosopher.
            Generate ONE specific "Logical Paradox" or "Thought Experiment".
            Examples: "The Ship of Theseus", "The Bootstrap Paradox", "The Fermi Paradox", "The Trolley Problem".
            Do NOT use past topics: [{avoid_list}]
            Return ONLY the topic name string.
        """,
        "script_prompt": """
            You are testing the reader's sanity. Create a 5-slide carousel about '{topic}'.
            
            STRATEGY:
            - Break the reader's brain. 
            - Do not give the answer. Ask the question.
            
            STRUCTURE:
            - Slide 1 (THE HOOK): The impossible question. (e.g. "ARE YOU THE SAME PERSON?")
            - Slide 2: The scenario setup.
            - Slide 3: The logical trap.
            - Slide 4: The scary implication.
            - Slide 5: The final question to the reader.

            STRICT OUTPUT RULES:
            1. Return ONLY valid JSON.
            2. Do NOT use double curly braces. Use single braces.

            JSON TEMPLATE:
            {
                "title": "THE PARADOX TITLE",
                "caption": "Deep dive caption...",
                "slides": [
                    { "text": "Slide text...", "image_prompt": "Surrealism, Dali style, optical illusion, floating objects, dreamscape, cinematic 8k" }
                ]
            }
        """
    },
}

# --- 2. CATEGORY LIST ---
CATEGORY_LIST = list(CONTENT_CONFIG.keys())

# --- 3. HASHTAG STRATEGY (The "India Growth" Hack) ---
# Each set includes: Broad Tags + Niche Tags + SECRET LOCATION TAGS
HASHTAGS = {
    "History": (
        "\n.\n.\n"
        "#history #historyfacts #ancienthistory #darkhistory #mystery #unsolved #archeology "
        "#facts #didyouknow #creepy #ancient #truecrime #learning #documentary #historybuff "
        "#upsc #ias #generalstudies #indiaeducation"  # <-- The Secret Growth Hack
    ),
    
    "Tech & AI": (
        "\n.\n.\n"
        "#ai #artificialintelligence #tech #future #cyberpunk #technology #innovation "
        "#chatgpt #coding #software #futurism #generativeai #technews #gadgets #engineering "
        "#techindia #bangaloretech #indianstartups"   # <-- The Secret Growth Hack
    ),
    
    "Motivation": (
        "\n.\n.\n"
        "#stoicism #mindset #discipline #motivation #success #hustle #philosophy "
        "#wisdom #wealth #focus #selfgrowth #mentality #stoic #hardwork #dedication "
        "#motivationindia #hindi #desimotivation"    # <-- The Secret Growth Hack
    ),
    
    "Bio-Hazard": (
        "\n.\n.\n"
        "#medicalmystery #historyofmedicine #plague #virus #microbiology #scaryfacts "
        "#didyouknow #sciencefacts #patientzero #pandemic #pathology #creepy "
        "#medicalstudent #neet #mbbs" # <-- Added NEET/MBBS for huge Indian medical student audience
    ),

    "Paradox": (
        "\n.\n.\n"
        "#paradox #philosophy #logic #mindblown #thoughtexperiment #psychology "
        "#matrix #simulationtheory #deepthoughts #mindset #quantumphysics #scifi "
        "#upsc #criticalthinking #brainteaser"
    )
}