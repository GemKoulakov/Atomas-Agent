from flask import Flask, jsonify, request
from Agent.agent import get_move

app= Flask(__name__)
agent= "Agent//agent.py"

@app.route("/move", methods=["POST"])
def receive_data():
    data= request.get_json()

    try:
        move= get_move(data["board"], data["center"], data["moves"])
        response= {
            "status": "success",
            "reply": move
        }
    except Exception:        
        response= {
            "status": "success",
            "error": "Type of 'data' does not match required type for 'get_move(list, int, bool)"
        }

    return jsonify(response), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000)