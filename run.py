
import os

from app import create_app

app = create_app()

if __name__ == "__main__":
    debug_mode = os.getenv("FLASK_DEBUG", "false").lower() in (
        "true", "1", "yes"
    )

    port = int(os.getenv("PORT", 5000))

    app.run(
        host="127.0.0.1",
        port=port,
        debug=debug_mode
    )
