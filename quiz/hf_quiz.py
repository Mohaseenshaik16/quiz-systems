import requests
import json
import random
from django.conf import settings

# 👇 ADD THIS LINE RIGHT HERE (line 6)
print("⚡ DEBUG: Checking for HF_API_TOKEN in settings...")
print("⚡ Token exists?", hasattr(settings, 'HF_API_TOKEN'))

def get_hf_token():
    """Safely get Hugging Face token from settings"""
    try:
        return settings.HUGGINGFACE_API_KEY
    except (AttributeError, ImportError):
        print("⚠️ HF_TOKEN not found in settings")
        return None

def generate_questions(topic, difficulty, num_questions=5):
    """
    Generate quiz questions using Hugging Face API.
    """
    print(f"🎯 Generating {difficulty} questions about {topic}...")
    
    HF_TOKEN = get_hf_token()
    if not HF_TOKEN:
        print("❌ No HF token found, using sample questions")
        return generate_sample_questions(topic, difficulty, num_questions)
    
    # Use a free text generation model
    API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    
    prompt = f"""Generate {num_questions} multiple choice questions about {topic} at {difficulty} difficulty level.
    
    Return ONLY a valid JSON array with this structure:
    [
        {{
            "question": "Question text",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct": 1,
            "explanation": "Explanation"
        }}
    ]"""
    
    try:
        response = requests.post(API_URL, headers=headers, json={
            "inputs": prompt,
            "parameters": {"max_new_tokens": 2000}
        })
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API call successful!")
            # Parse and return questions
            return parse_questions(result)
        else:
            print(f"❌ API Error: {response.status_code}")
            return generate_sample_questions(topic, difficulty, num_questions)
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
        return generate_sample_questions(topic, difficulty, num_questions)

def parse_questions(response):
    """Parse API response and extract questions"""
    try:
        # This is simplified - you'll need to adapt based on actual response format
        if isinstance(response, list) and len(response) > 0:
            generated_text = response[0].get('generated_text', '')
            # Parse JSON from text
            import re
            json_match = re.search(r'\[.*\]', generated_text, re.DOTALL)
            if json_match:
                return json.loads(json_match.group())
    except:
        pass
    return generate_sample_questions("", "", 5)

def generate_sample_questions(topic, difficulty, num_questions=5):
    """Generate sample questions as fallback"""
    print(f"📚 Using sample questions for {topic}")
    questions = []
    for i in range(1, num_questions + 1):
        questions.append({
            "question": f"Sample {difficulty} question {i} about {topic}?",
            "options": [
                f"Option A for {topic}",
                f"Option B for {topic}",
                f"Option C for {topic}",
                f"Option D for {topic}"
            ],
            "correct": random.randint(1, 4),
            "explanation": f"This is the explanation for question {i}."
        })
    return questions