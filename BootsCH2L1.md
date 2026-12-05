I'm confused. I did all of this in VS code, but when I went to run tests.py and main.py, there were no errors or anything, just... nothing happened. I then opened my WSL Ubuntu instance myself, started up the .venv, ran them from the terminal there and everything worked. Then I went back to the terminal in VS Code, and everything works there now also. What's the deal with that?
Boots

This sounds like VS Code's integrated terminal wasn't actually running inside your WSL environment initially, or your virtual environment wasn't activated in that session.

A few likely explanations:

    Terminal shell mismatch: VS Code can open different terminal types (PowerShell, Command Prompt, WSL Bash, Git Bash). If your VS Code terminal was defaulting to a Windows shell instead of WSL, commands like uv run might silently fail to find the right Python environment or just not behave as expected, especially if uv or your .venv only exists inside your WSL filesystem.

    Virtual environment not activated: If the terminal was WSL but the .venv wasn't activated (or uv couldn't locate pyproject.toml/uv.lock due to being in the wrong directory), uv run might fail quietly or behave inconsistently depending on how you invoked it.

    Working directory: If VS Code's terminal opened in a different folder than your project root, uv run calculator/main.py wouldn't find the file, and depending on your shell/settings, you might get a quiet failure rather than a loud error.

    Stale VS Code window/session: Sometimes VS Code's integrated terminal gets into a weird state (stuck process, wrong PATH cached from before WSL was fully set up) that going outside and back resolves, since opening a fresh WSL terminal manually forces a clean environment.

Since it works now in both places, the most probable culprit was a shell/environment mismatch that got sorted out once you ran things directly in WSL and then returned. If you want to avoid this in the future, you can check which shell your VS Code terminal is using via the dropdown in the terminal panel (should say "WSL: Ubuntu" or similar), and confirm you're in the project root with pwd before running uv run commands.

Since the lesson itself is passing now, this was purely an environment quirk rather than anything wrong with your calculator code.