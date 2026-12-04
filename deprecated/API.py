from flask import Flask, request
from Agent import agent
import logging

app = Flask(__name__)
agent_instances = {}

log = logging.getLogger("werkzeug")
log.setLevel(logging.ERROR)

@app.route("/move", methods=["POST"])
def receive_data():
    data = request.get_json()

    try:
        agent_name= data["agent"]
        if agent_name not in agent_instances:
            agent_class = getattr(agent, agent_name)
            agent_instances[agent_name] = agent_class(
                alpha=0.1,
                gamma=0.99,
                epsilon=0.1
            )

        selected_agent = agent_instances[agent_name]

        move = selected_agent.get_move(
            data["board"],
            data["center"],
            data["moves"],
            data["score"]
        )
        return str(move), 200

    except Exception as error:
        app.logger.exception("Agent failed")
        return str(error), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8000)
