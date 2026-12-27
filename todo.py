import json
import os
from pathlib import Path

DATA_FILE = Path(__file__).with_name("tasks.json")


# ---------- Model: data logic only, no input() or print() ----------

def load_tasks(path=DATA_FILE):
    """Return the saved tasks, or an empty list on the first run."""
    try:
        with open(path, encoding="utf-8") as file:
            tasks = json.load(file)
    except FileNotFoundError:
        return []

    valid = isinstance(tasks, list) and all(
        isinstance(t, dict)
        and isinstance(t.get("id"), int)
        and isinstance(t.get("task"), str)
        and isinstance(t.get("done"), bool)
        for t in tasks
    )
    if not valid:
        raise ValueError("unexpected data format")
    return tasks


def save_tasks(tasks, path=DATA_FILE):
    """Write to a temporary file first, so a crash can't corrupt the data."""
    temp = path.with_suffix(".tmp")
    with open(temp, "w", encoding="utf-8") as file:
        json.dump(tasks, file, indent=2, ensure_ascii=False)
    os.replace(temp, path)


def add_task(tasks, text):
    """Append a new task with a unique ID and return it."""
    text = text.strip()
    if not text:
        raise ValueError("Task cannot be empty.")
    new_id = max((t["id"] for t in tasks), default=0) + 1
    task = {"id": new_id, "task": text, "done": False}
    tasks.append(task)
    return task


def find_task(tasks, task_id):
    """Return the task with this ID, or None."""
    return next((t for t in tasks if t["id"] == task_id), None)


# ---------- View: everything the user sees and types ----------

def show_tasks(tasks):
    if not tasks:
        print("\nNo tasks yet. Add one!")
        return
    print("\n ID  Status  Task")
    print("-" * 36)
    for task in tasks:
        status = "[x]" if task["done"] else "[ ]"
        print(f"{task['id']:>3}  {status:<6}  {task['task']}")


def ask_for_task(tasks):
    """Ask for an ID and return the matching task, or None."""
    show_tasks(tasks)
    if not tasks:
        return None
    try:
        task = find_task(tasks, int(input("Enter task ID: ")))
    except ValueError:
        print("Please enter a number.")
        return None
    if task is None:
        print("No task has that ID.")
    return task


def main():
    try:
        tasks = load_tasks()
    except (OSError, ValueError) as error:
        print(f"Could not read {DATA_FILE.name}: {error}")
        print("Fix or rename the file, then run the program again.")
        return

    menu = (
        "\n=== TO-DO LIST ===\n"
        "1. Add task\n"
        "2. View tasks\n"
        "3. Mark task as done\n"
        "4. Delete task\n"
        "5. Exit"
    )

    try:
        while True:
            print(menu)
            choice = input("Choose (1-5): ").strip()
            changed = False

            if choice == "1":
                try:
                    task = add_task(tasks, input("Enter task: "))
                    print(f"Added task #{task['id']}.")
                    changed = True
                except ValueError as error:
                    print(error)
            elif choice == "2":
                show_tasks(tasks)
            elif choice == "3":
                task = ask_for_task(tasks)
                if task:
                    task["done"] = True
                    print(f"Completed: {task['task']}")
                    changed = True
            elif choice == "4":
                task = ask_for_task(tasks)
                if task:
                    tasks.remove(task)
                    print(f"Deleted: {task['task']}")
                    changed = True
            elif choice == "5":
                break
            else:
                print("Invalid choice. Enter a number from 1 to 5.")

            if changed:
                try:
                    save_tasks(tasks)
                except OSError as error:
                    print(f"Warning: change not saved to disk ({error}).")
    except (KeyboardInterrupt, EOFError):
        print()

    print("Goodbye!")


if __name__ == "__main__":
    main()




"""
---------- SAMPLE OUTPUT ----------

=== TO-DO LIST ===
1. Add task
2. View tasks
3. Mark task as done
4. Delete task
5. Exit
Choose (1-5): 1
Enter task: Finish Python assignment
Added task #1.

=== TO-DO LIST ===
1. Add task
2. View tasks
3. Mark task as done
4. Delete task
5. Exit
Choose (1-5): 1
Enter task: Revise DSA
Added task #2.

=== TO-DO LIST ===
1. Add task
2. View tasks
3. Mark task as done
4. Delete task
5. Exit
Choose (1-5): 2

 ID  Status  Task
------------------------------------
  1  [ ]     Finish Python assignment
  2  [ ]     Revise DSA

=== TO-DO LIST ===
1. Add task
2. View tasks
3. Mark task as done
4. Delete task
5. Exit
Choose (1-5): 3

 ID  Status  Task
------------------------------------
  1  [ ]     Finish Python assignment
  2  [ ]     Revise DSA
Enter task ID: 1
Completed: Finish Python assignment

=== TO-DO LIST ===
1. Add task
2. View tasks
3. Mark task as done
4. Delete task
5. Exit
Choose (1-5): 4

 ID  Status  Task
------------------------------------
  1  [x]     Finish Python assignment
  2  [ ]     Revise DSA
Enter task ID: 2
Deleted: Revise DSA

=== TO-DO LIST ===
1. Add task
2. View tasks
3. Mark task as done
4. Delete task
5. Exit
Choose (1-5): 2

 ID  Status  Task
------------------------------------
  1  [x]     Finish Python assignment

=== TO-DO LIST ===
1. Add task
2. View tasks
3. Mark task as done
4. Delete task
5. Exit
Choose (1-5): 5
Goodbye!
"""
