import sys
import time

def hash(text):
    h = 0
    for ch in text:
        h = (h * 131 + ord(ch)) % (2**61 - 1)
    return h

class Node:
    def __init__(self, name, content, fhash, left=None, right=None):
        self.name = name
        self.content = content
        self.fhash = fhash
        self.left = left
        self.right = right
        hl = left.height if left else 0
        hr = right.height if right else 0
        self.height = max(hl, hr) + 1
        self.bf = hl - hr

def rotate_right(y):
    x = y.left
    new_y = Node(y.name, y.content, y.fhash, x.right, y.right)
    return Node(x.name, x.content, x.fhash, x.left, new_y)

def rotate_left(x):
    y = x.right
    new_x = Node(x.name, x.content, x.fhash, x.left, y.left)
    return Node(y.name, y.content, y.fhash, new_x, y.right)

def balance(n):
    if n.bf > 1:
        if n.left.bf < 0:
            n = Node(n.name, n.content, n.fhash, rotate_left(n.left), n.right)
        return rotate_right(n)
    if n.bf < -1:
        if n.right.bf > 0:
            n = Node(n.name, n.content, n.fhash, n.left, rotate_right(n.right))
        return rotate_left(n)
    return n

def find(n, name):
    while n and n.name != name:
        n = n.left if name < n.name else n.right
    return n

def insert(n, name, content):
    if n is None:
        return Node(name, content, hash(content))
    if name < n.name:
        return balance(Node(n.name, n.content, n.fhash, insert(n.left, name, content), n.right))
    return balance(Node(n.name, n.content, n.fhash, n.left, insert(n.right, name, content)))

def delete(n, name):
    if name < n.name:
        return balance(Node(n.name, n.content, n.fhash, delete(n.left, name), n.right))
    if name > n.name:
        return balance(Node(n.name, n.content, n.fhash, n.left, delete(n.right, name)))
    if n.left is None:
        return n.right
    if n.right is None:
        return n.left
    s = n.right
    while s.left:
        s = s.left
    return balance(Node(s.name, s.content, s.fhash, n.left, delete(n.right, s.name)))

def modify(n, name, content):
    if name < n.name:
        return Node(n.name, n.content, n.fhash, modify(n.left, name, content), n.right)
    if name > n.name:
        return Node(n.name, n.content, n.fhash, n.left, modify(n.right, name, content))
    return Node(name, content, hash(content), n.left, n.right)

def collect(n, files):
    if n:
        collect(n.left, files)
        files[n.name] = n.fhash
        collect(n.right, files)

root = None               
current = None             
branch = "main"
branches = {"main": None}  
commits = {}              
next_id = 1
for line in sys.stdin:
    line = line.strip()
    if not line:
        continue
    parts = line.split()
    cmd = parts[0]
    text = line[line.find('"') + 1:line.rfind('"')]  
    if cmd == "ADD":
        if find(root, parts[1]):
            print("Error: File already exists")
        else:
            root = insert(root, parts[1], text)
            print("File added:", parts[1])
    elif cmd == "DELETE":
        if find(root, parts[1]):
            root = delete(root, parts[1])
            print("File deleted:", parts[1])
        else:
            print("Error: File not found")
    elif cmd == "MODIFY":
        if find(root, parts[1]):
            root = modify(root, parts[1], text)
            print("File modified:", parts[1])
        else:
            print("Error: File not found")
    elif cmd == "COMMIT":
        commits[next_id] = {"id": next_id, "message": text, "time": time.ctime(),
                            "root": root, "parent": current}
        current = next_id
        branches[branch] = current
        print("Commit created:", current)
        next_id += 1
    elif cmd == "CREATE_BRANCH":
        if parts[1] in branches:
            print("Error: Branch already exists")
        else:
            branches[parts[1]] = current
            branch = parts[1]  # also switch to the new branch
            print("Branch created:", parts[1])
    elif cmd == "CHANGE_BRANCH":
        if parts[1] in branches:
            branch = parts[1]
            current = branches[branch]
            root = commits[current]["root"] if current else None
            print("Switched to branch:", branch)
        else:
            print("Error: Branch does not exist")
    elif cmd == "CHECKOUT":
        cid = int(parts[1]) if parts[1].isdigit() else 0
        if cid in commits:
            current = cid
            root = commits[cid]["root"]
            print("Checked out commit:", cid)
        else:
            print("Error: Commit does not exist")
    elif cmd == "DIFF":
        a = int(parts[1]) if parts[1].isdigit() else 0
        b = int(parts[2]) if parts[2].isdigit() else 0
        if a not in commits:
            print("Error: First commit does not exist")
        if b not in commits:
            print("Error: Second commit does not exist")
        if a in commits and b in commits:
            old, new = {}, {}
            collect(commits[a]["root"], old)
            collect(commits[b]["root"], new)
            changes = []
            for name in sorted(set(old) | set(new)):
                if name not in new:
                    changes.append(name + " DELETED")
                elif name not in old:
                    changes.append(name + " ADDED")
                elif old[name] != new[name]:  # different hash -> content changed
                    changes.append(name + " MODIFIED")
            print("\n".join(changes) if changes else "No differences")
    elif cmd == "LIST":
        if root is None:
            print("Repository is empty")
        else:
            files = {}
            collect(root, files)
            print("Files:")
            for name in files:
                print(name)