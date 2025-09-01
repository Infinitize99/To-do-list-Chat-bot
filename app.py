from flask import Flask, request, jsonify, render_template
import openai
import os
from dotenv import load_dotenv
import json

# ------------------------
# Setup
# ------------------------
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

app = Flask(__name__)

# ------------------------
# Homepage - serves frontend
# ------------------------
@app.route('/')
def home():
    return render_template('index.html')  # Chatbot page

# ------------------------
# Chatbot Endpoint
# ------------------------
@app.route('/chat', methods=['POST'])
def chat():
    data = request.get_json()
    user_message = data.get("message")
    
    if not user_message:
        return jsonify({"error": "Message is required"}), 400
    
    try:
        # OpenAI ChatCompletion for function call translation
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an AI assistant for a To-Do List application. "
                        "Your only purpose is to translate the user's natural language requests "
                        "into one of the following function calls:\n\n"
                        "addTask(description: string)\n"
                        "viewTasks()\n"
                        "completeTask(task_id: int)\n"
                        "deleteTask(task_id: int)\n\n"
                        "You must only respond with the function call in a JSON format. "
                        "Do not have a conversation."
                    )
                },
                {"role": "user", "content": user_message}
            ]
        )

        # Extract the assistant message
        reply = response.choices[0].message.content.strip()

        # Optional: Validate JSON
        try:
            json_reply = json.loads(reply)
        except:
            json_reply = {"error": "Invalid JSON returned by the model", "raw_response": reply}

        return jsonify(json_reply)
    
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# ------------------------
# Run the app
# ------------------------
if __name__ == '__main__':
    app.run(debug=True)
