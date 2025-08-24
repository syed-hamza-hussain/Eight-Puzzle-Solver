import tkinter as tk
from tkinter import messagebox
import heapq
from collections import deque

# ---------------- Node Class ----------------
class Node:
    def __init__(self, state, parent=None, cost=0, heuristic=0):
        self.state = state
        self.parent = parent
        self.cost = cost
        self.heuristic = heuristic

    def __lt__(self, other):
        return (self.cost + self.heuristic) < (other.cost + other.heuristic)

# ---------------- Utility Functions ----------------
def node_to_path(node):
    path = []
    while node:
        path.append(node.state)
        node = node.parent
    return path[::-1]

def goal_test(node, goal):
    return node.state == goal

def successors(state):
    def swap(s, p1, p2):
        new = [row[:] for row in s]
        new[p1[0]][p1[1]], new[p2[0]][p2[1]] = new[p2[0]][p2[1]], new[p1[0]][p1[1]]
        return new

    zero = [(i, j) for i in range(3) for j in range(3) if state[i][j] == 0][0]
    moves = [(-1,0),(1,0),(0,-1),(0,1)]
    neighbors = []
    
    for dx, dy in moves:
        x, y = zero[0] + dx, zero[1] + dy
        if 0 <= x < 3 and 0 <= y < 3:
            neighbors.append(swap(state, zero, (x, y)))
    return neighbors

def manhattan_distance(state):
    goal = {1:(0,0),2:(0,1),3:(0,2),4:(1,0),5:(1,1),6:(1,2),7:(2,0),8:(2,1),0:(2,2)}
    dist = 0
    for i in range(3):
        for j in range(3):
            val = state[i][j]
            if val != 0:
                x, y = goal[val]
                dist += abs(i - x) + abs(j - y)
    return dist

def is_solvable(state):
    flat = sum(state, [])  # flatten the 3x3 list
    inv_count = 0
    for i in range(len(flat)):
        for j in range(i + 1, len(flat)):
            if flat[i] and flat[j] and flat[i] > flat[j]:
                inv_count += 1
    return inv_count % 2 == 0

# ---------------- Search Algorithms ----------------
def bfs(initial, goal):
    visited = set()
    queue = deque([Node(initial)])
    visited.add(str(initial))

    while queue:
        node = queue.popleft()
        if goal_test(node, goal):
            return node_to_path(node)
        for neighbor in successors(node.state):
            if str(neighbor) not in visited:
                visited.add(str(neighbor))
                queue.append(Node(neighbor, node))
    return None

def dfs(initial_state, goal_state, max_depth=50):
    start_node = Node(initial_state)
    stack = [(start_node, 0)]  # (node, depth)
    visited = set()

    while stack:
        current_node, depth = stack.pop()

        # Convert to tuple to make it hashable
        state_tuple = tuple(tuple(row) for row in current_node.state)

        if state_tuple in visited:
            continue
        visited.add(state_tuple)

        if current_node.state == goal_state:
            return node_to_path(current_node)

        if depth < max_depth:
            for child_state in reversed(successors(current_node.state)):
                child_node = Node(child_state, parent=current_node)
                stack.append((child_node, depth + 1))

    return None  # No solution found within depth limit

def gbfs(initial, goal):
    frontier = []
    node = Node(initial, None, 0, manhattan_distance(initial))
    heapq.heappush(frontier, (node.heuristic, node))
    visited = set()

    while frontier:
        _, node = heapq.heappop(frontier)
        if goal_test(node, goal):
            return node_to_path(node)
        visited.add(str(node.state))
        for neighbor in successors(node.state):
            if str(neighbor) not in visited:
                h = manhattan_distance(neighbor)
                heapq.heappush(frontier, (h, Node(neighbor, node, 0, h)))
    return None

def astar(initial, goal):
    frontier = []
    node = Node(initial, None, 0, manhattan_distance(initial))
    heapq.heappush(frontier, (node.cost + node.heuristic, node))
    visited = {}

    while frontier:
        _, node = heapq.heappop(frontier)
        if goal_test(node, goal):
            return node_to_path(node)
        visited[str(node.state)] = node.cost
        for neighbor in successors(node.state):
            new_cost = node.cost + 1
            s = str(neighbor)
            if s not in visited or new_cost < visited[s]:
                h = manhattan_distance(neighbor)
                heapq.heappush(frontier, (new_cost + h, Node(neighbor, node, new_cost, h)))
                visited[s] = new_cost
    return None

# ---------------- GUI Functions ----------------
def get_input_state():
    try:
        values = [int(entry.get()) for entry in entries]
        if sorted(values) != list(range(9)):
            raise ValueError("Numbers must be from 0 to 8 without duplicates")
        return [values[i:i+3] for i in range(0, 9, 3)]
    except Exception as e:
        messagebox.showerror("Input Error", str(e))
        return None

def show_solution(path):
    if path is None:
        messagebox.showinfo("Result", "No solution found!")
        return
    print("\n--- Solution Steps ---")
    for step, state in enumerate(path):
        print(f"Step {step}:")
        for row in state:
            print(row)
        print()

def run_search(algorithm):
    initial = get_input_state()
    if not initial:
        return

    if not is_solvable(initial):
        messagebox.showerror("Unsolvable", "This puzzle configuration is unsolvable.")
        return

    goal = [[1, 2, 3], [4, 5, 6], [7, 8, 0]]

    if algorithm == 'BFS':
        path = bfs(initial, goal)
    elif algorithm == 'DFS':
        path = dfs(initial, goal)
    elif algorithm == 'GBFS':
        path = gbfs(initial, goal)
    elif algorithm == 'A*':
        path = astar(initial, goal)
    else:
        path = None

    show_solution(path)

# ---------------- Tkinter GUI ----------------
root = tk.Tk()
root.title("8 Puzzle Solver")
root.geometry("300x360")
root.resizable(False, False)

tk.Label(root, text="Enter Initial State (0–8):", font=("Arial", 12)).pack(pady=10)

entries = []
frame = tk.Frame(root)
frame.pack()

for i in range(3):
    for j in range(3):
        e = tk.Entry(frame, width=3, font=("Arial", 18), justify='center')
        e.grid(row=i, column=j, padx=5, pady=5)
        entries.append(e)

tk.Label(root, text="Choose Search Algorithm:", font=("Arial", 12)).pack(pady=10)

btn_frame = tk.Frame(root)
btn_frame.pack()

tk.Button(btn_frame, text="BFS", width=6, command=lambda: run_search('BFS')).grid(row=0, column=0, padx=5)
tk.Button(btn_frame, text="DFS", width=6, command=lambda: run_search('DFS')).grid(row=0, column=1, padx=5)
tk.Button(btn_frame, text="GBFS", width=6, command=lambda: run_search('GBFS')).grid(row=0, column=2, padx=5)
tk.Button(btn_frame, text="A*", width=6, command=lambda: run_search('A*')).grid(row=0, column=3, padx=5)

tk.Label(root, text="Check console for solution steps", font=("Arial", 10), fg="gray").pack(pady=10)

root.mainloop()
