
import openai
from django.conf import settings

# Set your OpenAI API key (get it from https://platform.openai.com)
openai.api_key = 'YOUR_OPENAI_API_KEY_HERE'

def generate_questions(topic, difficulty, num_questions=5):
    """
    Generate quiz questions using ChatGPT
    """
    prompt = f"""Generate {num_questions} multiple choice questions about {topic} at {difficulty} difficulty level.
    
    For each question, provide:
    1. The question text
    2. Four options (A, B, C, D)
    3. The correct answer (A, B, C, or D)
    4. A brief explanation of why it's correct
    
    Format the response as JSON like this:
    [
        {{
            "question": "Question text here",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "correct": 1,  // 1 for A, 2 for B, etc.
            "explanation": "Explanation here"
        }}
    ]
    """
    
    try:
        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are a quiz generator that creates educational questions."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=2000
        )
        
        # Parse the response
        import json
        questions_data = json.loads(response.choices[0].message.content)
        return questions_data
        
    except Exception as e:
        print(f"Error generating questions: {e}")
        return None