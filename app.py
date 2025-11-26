#  Imports, Setup, and API Key Loading
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
import nltk
import openai
import os
from nltk.tokenize import word_tokenize
from dotenv import load_dotenv
from openai import OpenAI

nltk.download('punkt')

# Load environment variables from .env
# and gets the API key from the
load_dotenv()
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))


app = Flask(__name__)
CORS(app)  # Allow frontend to connect

## -- routing --
@app.route("/")
def home():
    return render_template("index.html")



# NLP Intent Detection
def get_intent(message):
    tokens = word_tokenize(message.lower())
    if any(word in tokens for word in ["hello", "hi", "hey"]):
        return "greeting"
    elif any(word in tokens for word in ["bye", "goodbye", "see you"]):
        return "farewell"
    elif "thanks" in tokens or "thank" in tokens:
        return "thanks"
    else:
        return "unknown"


# Intent → Response Mapping
intent_map = {
    "greeting": "Hello! How can I help you today?",
    "farewell": "Goodbye! Have a great day!",
    "thanks": "You're welcome!",
    "unknown": "I'm not sure how to respond to that yet."
}




# Fallback — Ask GPT if we don't understand
def ask_openai(prompt):
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "user", "content": prompt}
            ],
            max_tokens=100
        )
        return response.choices[0].message.content.strip()
    except Exception as e:
        print("OpenAI API Error:")
        return "Sorry, I couldn’t get an answer right now."


# Hybrid Logic with OpenAI Fallback
def get_reply(message):
    msg = message.lower()
    # Rule-based logic
    if "clear" in msg:
        return "Chat cleared!"
    elif "joke" in msg:
        return "Why don’t robots panic? Because they’re rebooted!"
    elif "help" in msg:
        return "Try asking me a question or say something like 'hello', 'joke', or 'clear'."

    # NLP intent fallback
    intent = get_intent(msg)

    # If the intent is known, use the mapped response
    if intent != "unknown":
        return intent_map[intent]

    # Otherwise, let OpenAI try to answer
    return ask_openai(message)


# /chat Route
@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json()
    user_message=data.get("message", "")
    reply = get_reply(user_message)
    return jsonify({"reply": reply})


# Run the Server
if __name__ == "__main__":

    app.run(debug=True)