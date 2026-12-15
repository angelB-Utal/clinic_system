import threading
import uvicorn
# uvicorn is the server program that actually runs the FastAPI app.
from api.app_api import app
from view.menu import Menu

# threading
# lets the API server run in the background while the menu runs in the foreground.

# Start the API server in a separate thread at http://127.0.0.1:8000.
# daemon=True : the thread stops automatically when the menu exits (option 8).
# log_level='warning' : hides the annoying request logs so the console stays clean.
threading.Thread(
    target=lambda: uvicorn.run(app, host="127.0.0.1", port=8000, log_level="warning"),
    daemon=True,
).start()

menu_instance = Menu()
menu_instance.show_menu()
