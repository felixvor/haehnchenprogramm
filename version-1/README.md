# Hähnchenprogramm

An interface to manage the selling of chickens for my parents local store. A simple tool for private use. Also my first independent React project after a learning the framework. Dont expect high quality code (instead expect Bootstrap). Uses a localhost flask backend with a sqlite databse. Run the server with `python server.py` and the frontend with `npm start`.

# Build Process

Requires [Node.js](https://nodejs.org/) and Python (with `pip install -r requirements.txt`) installed.

Run:
```
powershell -ExecutionPolicy Bypass -File build.ps1
```
(or `npm run package`)

This installs npm dependencies, builds the React frontend, builds `server.exe` with PyInstaller,
and assembles everything into `dist/` (`dist/server.exe`, `dist/static/`, `dist/database/`).
Existing databases in `dist/database` are never touched or deleted.

You can now start server.exe to run the program and it will open the web frontend automatically.