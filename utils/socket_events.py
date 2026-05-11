from flask_socketio import join_room, leave_room, emit
from flask_login import current_user
from extensions import socketio


@socketio.on("connect")
def handle_connect():
    """
    When a client connects, join a personal room identified by their user ID.
    This ensures task events are only broadcast to the correct user.
    """
    if current_user.is_authenticated:
        join_room(str(current_user.id))
        emit("connected", {
            "message": f"Connected. Listening for real-time task updates.",
            "user_id": current_user.id
        })
    else:
        # Reject unauthenticated socket connections
        return False


@socketio.on("disconnect")
def handle_disconnect():
    if current_user.is_authenticated:
        leave_room(str(current_user.id))


@socketio.on("ping_server")
def handle_ping(data):
    """Simple ping/pong to verify the WebSocket connection is alive."""
    emit("pong_server", {"status": "ok"})
