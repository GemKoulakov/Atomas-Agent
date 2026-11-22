
from flask import Flask, request
from Agent import agent

app = Flask(__name__)

@app.route("/move", methods=["POST"])
def receive_data():
    data = request.get_json()

    try:
        agent_name= data["agent"]
        selected_agent= getattr(agent, agent_name)

        move = selected_agent.get_move(
            data["board"],
            data["center"],
            data["moves"]
        )
        return str(move), 200

    except Exception as error:
        app.logger.exception("Agent failed")
        return str(error), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
