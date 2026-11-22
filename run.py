import subprocess
import os
import sys
import socket
import time
import argparse
import matplotlib.pyplot as plt

parser = argparse.ArgumentParser(description="Run Atomas AI experiments")

parser.add_argument("--agent", type=str, default="RandomAI")
parser.add_argument("--close-on-game-over", action="store_true")
parser.add_argument("--show-visual", action="store_true")

parser.add_argument("--episodes", type=int, default=100)
parser.add_argument("--alpha", type=float, default=0.1)
parser.add_argument("--gamma", type=float, default=0.99)
parser.add_argument("--epsilon", type=float, default=0.1)

args = parser.parse_args()

agent = args.agent
close_on_game_over = args.close_on_game_over
show_visual = args.show_visual

episodes = args.episodes
alpha = args.alpha
gamma = args.gamma
epsilon = args.epsilon

root_dir = os.path.dirname(os.path.abspath(__file__))

api_file = os.path.join(root_dir, "Agent", "API.py")

# Start the Python API
api_process = subprocess.Popen(
    [
        sys.executable,
        api_file,
        str(alpha),
        str(gamma),
        str(epsilon)
    ],
    cwd=root_dir
)

for _ in range(50):
    try:
        with socket.create_connection(("127.0.0.1", 8000), timeout=1):
            print("Python API is ready.")
            break
    except OSError:
        time.sleep(0.1)
else:
    raise RuntimeError("Python API failed to start.")

episode_scores = []

# Start the game
try:
    for episode in range(episodes):
        print(f"\nStarting episode {episode + 1}/{episodes}")

        result = subprocess.run(
        [
            "java",
            "-cp", os.path.join("AtomasCORE", "out"),
            "controller.Main",
            agent,
            "true",
            str(show_visual).lower()
        ],
        cwd=root_dir,
        capture_output=True,
        text=True,
        check=True
    )
        for line in result.stdout.splitlines():
            if line.startswith("EPISODE_SCORE="):
                score = int(line.split("=")[1])
                episode_scores.append(score)
                break

finally:

    episodes_x = range(1, len(episode_scores) + 1)

    plt.figure(figsize=(10, 5))
    plt.plot(episodes_x, episode_scores, label="Score per episode")

    plt.xlabel("Episode")
    plt.ylabel("Score")
    plt.title(f"{agent}: Score per Episode")
    plt.grid(True)

    plt.tight_layout()
    plt.savefig(f"{agent}.png", dpi=300)
    plt.show()

    api_process.terminate()
    api_process.wait()