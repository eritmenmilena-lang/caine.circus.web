from flask import Flask, render_template
from flask_socketio import SocketIO, emit

app = Flask(__name__)
socketio = SocketIO(app, cors_allowed_origins="*")

players = {}

@app.route('/')
def index():
    return render_template('index.html')

@socketio.on('join')
def on_join(data):
    players[request.sid] = data
    emit('player_joined', {**data, 'id': request.sid}, broadcast=True)

@socketio.on('move')
def on_move(data):
    if request.sid in players:
        players[request.sid].update(data)
        emit('player_moved', {**data, 'id': request.sid}, broadcast=True, include_self=False)

@socketio.on('chat_msg')
def handle_chat(data):
    emit('new_chat', data, broadcast=True)

@socketio.on('admin_command')
def handle_admin(data):
    # Special logic for Kick All
    if data['type'] == 'kick_all':
        emit('force_kick', {}, broadcast=True)
    else:
        emit('sync_world', data, broadcast=True)

@socketio.on('disconnect')
def on_disconnect():
    if request.sid in players:
        del players[request.sid]
        emit('player_left', {'id': request.sid}, broadcast=True)

if __name__ == '__main__':
    socketio.run(app, host='0.0.0.0', port=8080, debug=True)