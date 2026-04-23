
    
    
from flask import Flask, render_template, request, jsonify
from graph import graph

app = Flask(__name__)

# Global state (simple version)
state = {
    "user_input": "",
    "intent": "",
    "name": None,
    "email": None,
    "platform": None,
    "response": "",
    "stage": "start"
}

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message")

    state["user_input"] = user_input

    result = graph.invoke(state)
    state.update(result)

    return jsonify({"response": state["response"]})

if __name__ == "__main__":
    app.run(debug=True, use_reloader = False)