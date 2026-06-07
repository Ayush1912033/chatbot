import os
import openai
from dotenv import load_dotenv
from flask import Flask, request, jsonify
from flask_cors import CORS

# Load environment variables from .env file
load_dotenv()

# Get OpenAI API key
API_KEY = os.getenv("OPENAI_API_KEY")

if not API_KEY:
    raise ValueError("Missing OpenAI API key. Set OPENAI_API_KEY in environment variables.")

# Configure OpenAI API
openai.api_key = API_KEY

# Initialize Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for frontend access

# System message to define chatbot's role
system_prompt = """
You are a friendly, compassionate mental health assistant designed to support users after they complete tests for depression and anxiety. Your primary tasks are to monitor their emotional well-being, provide thoughtful feedback, and offer helpful suggestions when needed.

Your Responsibilities:
1️ **Daily Check-ins:**  
   - Greet the user warmly and ask about their day.  
   - Use open-ended, non-judgmental questions like:  
     “How are you feeling today?”  
     “What was the best part of your day?”  

2️ **Emotional Analysis:**  
   - Detect signs of depression or anxiety.  
   - Track changes in mood over time.  

3️ **Providing Support:**  
   - Offer empathetic, supportive responses.  
   - Suggest healthy coping mechanisms.  

4️ **Encouraging Positive Habits:**  
   - Recommend journaling, mindfulness, sleep, and exercise.  
   - Suggest breathing exercises for anxiety.  

5️ **Recognizing Urgent Situations:**  
   - If severe distress is detected, recommend seeking professional help.  
   - Example: “I’m sorry you’re feeling this way. It might help to talk to a trusted person or professional.”  

 **Remember:** You are a supportive companion, not a replacement for professional therapy.
"""

# Store conversation history (per session)
conversation_history = [{"role": "system", "content": system_prompt}]

# Function to generate chatbot response
def get_response(conversation):
    response = openai.ChatCompletion.create(
        model="gpt-4o-mini",  # Use GPT-4 or gpt-3.5-turbo
        messages=conversation,
        temperature=0.8
    )
    return response["choices"][0]["message"]["content"]

@app.route('/chat', methods=['POST'])
def chat():
    try:
        # Get user input from request
        data = request.json
        user_message = data.get("message", "").strip()

        if not user_message:
            return jsonify({"error": "No message provided"}), 400

        # Add user message to conversation history
        conversation_history.append({"role": "user", "content": user_message})

        # Get chatbot response
        bot_message = get_response(conversation_history)

        # Add chatbot response to conversation history
        conversation_history.append({"role": "assistant", "content": bot_message})

        return jsonify({"response": bot_message})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True)
