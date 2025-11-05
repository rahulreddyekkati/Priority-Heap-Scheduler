# 📚 Import libraries
from flask import Flask, render_template_string, request, jsonify
import heapq
import time
# from pyngrok import ngrok

# 🛠️ Priority Heap Scheduler Class
class PriorityHeapScheduler:
    def __init__(self):
        self.heap = []
        self.entry_finder = {}
        self.counter = 0

    def add_task(self, task_name, priority):
        start_time = time.time()
        entry = [priority, self.counter, task_name]
        self.entry_finder[task_name] = entry
        heapq.heappush(self.heap, entry)
        self.counter += 1
        return round(time.time() - start_time, 6)

    def remove_task(self, task_name):
        start_time = time.time()
        entry = self.entry_finder.pop(task_name, None)
        if entry:
            entry[-1] = '<REMOVED>'
        return round(time.time() - start_time, 6)

    def pop_task(self):
        start_time = time.time()
        while self.heap:
            priority, count, task_name = heapq.heappop(self.heap)
            if task_name != '<REMOVED>':
                del self.entry_finder[task_name]
                return task_name, priority, round(time.time() - start_time, 6)
        raise KeyError('pop from an empty priority queue')

    def update_priority(self, task_name, new_priority):
        start_time = time.time()
        self.remove_task(task_name)
        self.add_task(task_name, new_priority)
        return round(time.time() - start_time, 6)

    def get_heap_order(self):
        return sorted(
            [(entry[2], entry[0]) for entry in self.heap if entry[2] != '<REMOVED>'],
            key=lambda x: x[1]
        )

# 🛠️ Flask App Initialization
app = Flask(__name__)
scheduler = PriorityHeapScheduler()

# 📜 API Endpoints
@app.route('/add_task', methods=['POST'])
def add_task():
    data = request.get_json()
    task_name = data['task_name']
    priority = int(data['priority'])
    exec_time = scheduler.add_task(task_name, priority)
    return jsonify({'message': f"Task '{task_name}' added.", 'execution_time': exec_time})

@app.route('/pop_task', methods=['POST'])
def pop_task():
    try:
        task_name, priority, exec_time = scheduler.pop_task()
        return jsonify({'message': f"Completed '{task_name}'.", 'execution_time': exec_time})
    except KeyError:
        return jsonify({'message': "No tasks left to complete."})

@app.route('/update_priority', methods=['POST'])
def update_priority():
    data = request.get_json()
    task_name = data['task_name']
    new_priority = int(data['new_priority'])
    exec_time = scheduler.update_priority(task_name, new_priority)
    return jsonify({'message': f"Updated priority of '{task_name}'.", 'execution_time': exec_time})

@app.route('/get_heap', methods=['GET'])
def get_heap():
    return jsonify({'heap': scheduler.get_heap_order()})

# 🖥️ HTML + JavaScript for Frontend
HTML_PAGE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Priority Heap Scheduler</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 40px; }
        h1 { color: #333; }
        .top-right { position: absolute; top: 20px; right: 30px; font-weight: bold; font-size: 18px; }
        .container { max-width: 600px; margin: auto; }
        .task-list { margin-top: 20px; padding: 10px; background: #f4f4f4; border-radius: 5px; }
        input, button { padding: 10px; margin: 5px; }
    </style>
</head>
<body>

<div class="top-right" id="execTime">Last Operation Time: 0.000000s (O(log₂n))</div>

<div class="container">
    <h1>Priority Heap Scheduler</h1>
    
    <h3>Add New Task</h3>
    <input type="text" id="task_name" placeholder="Task Name">
    <input type="number" id="priority" placeholder="Priority (lower = higher priority)">
    <button onclick="addTask()">Add Task</button>

    <h3>Update Task Priority</h3>
    <input type="text" id="update_task_name" placeholder="Task Name">
    <input type="number" id="new_priority" placeholder="New Priority">
    <button onclick="updatePriority()">Update Priority</button>

    <h3>Complete Top Priority Task</h3>
    <button onclick="popTask()">Complete Task</button>

    <h3>Current Heap Order</h3>
    <div class="task-list" id="heapDisplay">
        Loading heap...
    </div>
</div>

<script>
async function addTask() {
    const taskName = document.getElementById('task_name').value;
    const priority = document.getElementById('priority').value;

    const response = await fetch('/add_task', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task_name: taskName, priority: priority })
    });
    const result = await response.json();
    document.getElementById("execTime").innerText = `Last Operation Time: ${result.execution_time}s (O(log₂n))`;
    alert(result.message);
    loadHeap();
}

async function updatePriority() {
    const taskName = document.getElementById('update_task_name').value;
    const newPriority = document.getElementById('new_priority').value;

    const response = await fetch('/update_priority', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ task_name: taskName, new_priority: newPriority })
    });
    const result = await response.json();
    document.getElementById("execTime").innerText = `Last Operation Time: ${result.execution_time}s (O(log₂n))`;
    alert(result.message);
    loadHeap();
}

async function popTask() {
    const response = await fetch('/pop_task', { method: 'POST' });
    const result = await response.json();
    if (result.execution_time) {
        document.getElementById("execTime").innerText = `Last Operation Time: ${result.execution_time}s (O(log₂n))`;
    }
    alert(result.message);
    loadHeap();
}

async function loadHeap() {
    const response = await fetch('/get_heap');
    const result = await response.json();
    const heapList = result.heap;
    
    const heapDisplay = document.getElementById('heapDisplay');
    if (heapList.length === 0) {
        heapDisplay.innerHTML = "<i>No tasks in heap</i>";
    } else {
        heapDisplay.innerHTML = heapList.map(item => `Task: ${item[0]}, Priority: ${item[1]}`).join('<br>');
    }
}

// Initial heap load
loadHeap();
</script>

</body>
</html>
'''

# 🛠️ Serve the HTML page
@app.route('/')
def main_page():
    return render_template_string(HTML_PAGE)

# # 🔥 Setup ngrok tunnel
# public_url = ngrok.connect(5000)
# print(f"Public URL: {public_url}")

# 🚀 Run the Flask app
if __name__ == '__main__':
    app.run(port=5000)
