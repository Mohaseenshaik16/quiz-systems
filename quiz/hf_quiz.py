import requests
import json
import random
from django.conf import settings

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
    
    # CORRECT Hugging Face Inference API format
    API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"
    headers = {"Authorization": f"Bearer {HF_TOKEN}"}
    
    # Simplified prompt for better results
    prompt = f"Generate a {difficulty} multiple choice question about {topic}. Format: Question|Option1|Option2|Option3|Option4|CorrectOptionNumber|Explanation"
    
    try:
        print("📡 Calling Hugging Face API...")
        response = requests.post(
            API_URL, 
            headers=headers, 
            json={
                "inputs": prompt,
                "parameters": {
                    "max_length": 200,
                    "temperature": 0.7
                }
            },
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ API call successful!")
            
            # Parse the response
            if isinstance(result, list) and len(result) > 0:
                generated_text = result[0].get('generated_text', '')
                print(f"Generated: {generated_text}")
                
                # Try to parse the generated text into a question
                return parse_generated_text(generated_text, topic, difficulty)
            else:
                print("Unexpected response format")
                
        else:
            print(f"❌ API Error: {response.status_code}")
            print(f"Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Error: {str(e)}")
    
    print("📚 Falling back to sample questions")
    return generate_sample_questions(topic, difficulty, 1)

def parse_generated_text(text, topic, difficulty):
    """Parse the generated text into question format"""
    try:
        # Split by | character
        parts = text.split('|')
        if len(parts) >= 7:
            question = {
                "question": parts[0].strip(),
                "options": [
                    parts[1].strip(),
                    parts[2].strip(),
                    parts[3].strip(),
                    parts[4].strip()
                ],
                "correct": int(parts[5].strip()),
                "explanation": parts[6].strip()
            }
            return [question]
    except:
        pass
    
    # If parsing fails, create a simple question from the text
    return [{
        "question": text[:100] + "..." if len(text) > 100 else text,
        "options": ["Option A", "Option B", "Option C", "Option D"],
        "correct": 1,
        "explanation": f"This is a {difficulty} level question about {topic}."
    }]

def generate_sample_questions(topic, difficulty, num_questions=1):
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