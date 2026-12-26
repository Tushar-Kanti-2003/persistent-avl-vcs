# Version Control System on Persistent AVL Trees

A small Git-like version control system: add, modify and delete files, commit, branch, check out old commits, and compare versions. Python 3, no external libraries.

Individual project at IIT Delhi.

## How it works

- Files are stored in an AVL tree ordered by filename.
- The tree is persistent: nodes are never changed after they are created. An update builds new nodes only along the path it touches, and shares every other subtree with the previous version.
- A commit stores the root of the tree, its parent commit, a message and a timestamp. Nothing is copied, so committing takes constant time and old commits never change.
- A branch is a name pointing to its latest commit.

## Run

```
python vcs.py
```

Type commands one per line, or put them in a file and pipe it in. On Windows PowerShell:

```
Get-Content example.txt | python vcs.py
```

On Linux or macOS:

```
python3 vcs.py < example.txt
```

## Commands

| Command | What it does |
|---|---|
| `ADD name "content"` | Add a file |
| `MODIFY name "content"` | Change a file's content |
| `DELETE name` | Delete a file |
| `COMMIT "message"` | Save the current version |
| `CREATE_BRANCH name` | Create a branch and switch to it |
| `CHANGE_BRANCH name` | Switch to a branch |
| `CHECKOUT id` | Go back to a commit |
| `DIFF id1 id2` | List files added, deleted or modified between two commits |
| `LIST` | List files in sorted order |

## Example

`example.txt`:

```
ADD notes.txt "first draft"
ADD todo.txt "buy milk"
COMMIT "start"
CREATE_BRANCH edit
MODIFY notes.txt "second draft"
DELETE todo.txt
ADD ideas.txt "new project"
COMMIT "edits"
DIFF 1 2
CHANGE_BRANCH main
LIST
```

Output:

```
File added: notes.txt
File added: todo.txt
Commit created: 1
Branch created: edit
File modified: notes.txt
File deleted: todo.txt
File added: ideas.txt
Commit created: 2
ideas.txt ADDED
notes.txt MODIFIED
todo.txt DELETED
Switched to branch: main
Files:
notes.txt
todo.txt
```

## Complexity

For N files:

| Operation | Time | New nodes |
|---|---|---|
| Add, modify, delete | O(log N) | O(log N) |
| Commit, branch, checkout | O(1) | none |
| List | O(N) | none |
| Diff | O(N log N) | none |

## Limitations

- Everything is kept in memory, so history is lost when the program exits.
- Switching branch or checking out a commit discards uncommitted changes without a warning.
- There is no merge.
- `DIFF` compares a 61-bit hash of each file's content, not the content itself.
