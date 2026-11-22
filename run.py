import subprocess
import os
import sys

agent = sys.argv[1] if len(sys.argv) > 1 else "RandomAI"
close_on_game_over = sys.argv[2].lower() == "true" if len(sys.argv) > 2 else False
show_visual = sys.argv[3].lower() == "true" if len(sys.argv) > 3 else False

root_dir = os.path.dirname(os.path.abspath(__file__))

api_file = os.path.join(root_dir, "Agent", "API.py")

# Start the Python API
api_process = subprocess.Popen(
    [sys.executable, api_file],
    cwd=root_dir
)

# Start the game
try:
    subprocess.run(
        ["java", "-cp", os.path.join("AtomasCORE", "out"), "controller.Main", agent, str(close_on_game_over).lower(), str(show_visual).lower()],
        cwd=root_dir,
        check=True
    )
finally:
    # Stop the API when the game exits
    api_process.terminate()
    api_process.wait()