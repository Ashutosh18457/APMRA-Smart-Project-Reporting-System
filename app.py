from flask import Flask, request, jsonify, send_file
from flask_jwt_extended import JWTManager, create_access_token, jwt_required
from flask_cors import CORS
import bcrypt

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = "secret123"
CORS(app)
jwt = JWTManager(app)
# In-memory data for demo (no MongoDB required)
tasks_data = []

@app.route('/')
def index():
    return send_file('index.html')


def get_tasks():
    return tasks_data.copy()

def add_task(data):
    tasks_data.append(data)
    return True

def analyze():
    mismatches = []
    for task in tasks_data:
        sys_pct = 100 if task.get('status') == 'Completed' else min(100, (task.get('time_spent', 0) / task.get('estimated_time', 1)) * 100)
        man_pct = task.get('manual_progress', 0)
        diff = abs(man_pct - sys_pct)
        if diff > 15:
            mismatches.append({'task': task['name'], 'diff': round(diff, 1)})
    return {'mismatches': mismatches, 'total_tasks': len(tasks_data)}

def dashboard():
    tasks = get_tasks()
    completed = len([t for t in tasks if t.get('status') == 'Completed'])
    total = len(tasks)
    overall = round((completed / total * 100) if total else 0)
    return {'overall_progress': overall, 'completed': completed, 'total': total, 'tasks': tasks}

# In-memory users for auth demo
users_data = []

@app.route('/tasks', methods=['GET'])
@jwt_required()
def get_tasks_route():
    return jsonify(get_tasks())

@app.route('/task', methods=['POST'])
@jwt_required()
def add_task_route():
    data = request.json
    add_task(data)
    return jsonify({"msg": "Task added"}), 201

@app.route('/analyze', methods=['GET'])
@jwt_required()
def analyze_route():
    return jsonify(analyze())

@app.route('/dashboard', methods=['GET'])
@jwt_required()
def dashboard_route():
    return jsonify(dashboard())

# -----------------------------
# Register
# -----------------------------
@app.route('/register', methods=['POST'])
def register():
    data = request.json

    hashed_pw = bcrypt.hashpw(data["password"].encode(), bcrypt.gensalt())

    users_data.append({
        "username": data["username"],
        "password": hashed_pw
    })

    return jsonify({"msg": "User registered"})

# -----------------------------
# Login
# -----------------------------
@app.route('/login', methods=['POST'])
def login():
    data = request.json

    user = next((u for u in users_data if u["username"] == data["username"]), None)

    if user and bcrypt.checkpw(data["password"].encode(), user["password"]):
        token = create_access_token(identity=data["username"])
        return jsonify({"token": token})

    return jsonify({"msg": "Invalid credentials"}), 401

# -----------------------------
# Tasks API for Frontend
# -----------------------------


if __name__ == '__main__':
    app.run(debug=True, port=5000)

