"""Optional Python 3.9+ starter. Add your logic to prepare() and answer()."""
import argparse
import json
from pathlib import Path

TABLES = ['aliases', 'dispatch', 'mail', 'notes', 'staff']
GROUPS = ['identity', 'passage', 'decision', 'note']

def read(folder, name):
    with (folder / (name + ".jsonl")).open(encoding="utf-8") as records:
        for line in records:
            if line.strip():
                yield json.loads(line)

    def prepare(tables):
    tasks = {}
    for row in tables["tasks"]:
        tasks[(row["org"], row["id"])] = row  #task mach

    staff_email = {}
    for row in tables["staff"]:       
        staff_email[(row["org"], row["id"])] = row["email"].lower() #mach email up-low case

    rooms = {}
    for name in TABLES:
        if name == "tasks" or name == "staff":   #it contains all
            continue
        rooms[name] = {}
        for row in tables[name]:
           if "room" not in row:
                continue
           key = (row["org"], row["room"])
           rooms[name].setdefault(key, []).append(row)

    return {"tasks": tasks, "staff_email": staff_email, "rooms": rooms}

def answer(question, context):
    q_at = datetime.fromisoformat(question["at"])
    task = context["tasks"].get((question["org"], question["task"]))
    if not task or datetime.fromisoformat(task["at"]) > q_at:
        return {g: None for g in GROUPS}

    access_rows = context["rooms"].get("access", {}).get((question["org"], task["room"]), [])
    logs = [
        a for a in access_rows
        if a.get("viewer") == question["viewer"] and datetime.fromisoformat(a["at"]) <= q_at
    ]
    if not logs or max(logs, key=lambda a: datetime.fromisoformat(a["at"])).get("state") != "grant":
        return {g: None for g in GROUPS}

    return {}
    

def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path, help="Directory containing questions.jsonl")
    cli.add_argument("--inspect", action="store_true", help="List counts and exit")
    args = cli.parse_args()
    if args.inspect:
        for name in TABLES + ["questions"]:
            print(name, sum(1 for _ in read(args.folder, name)))
        print("Output fields", "q", *GROUPS)
        return
    context = prepare({name: list(read(args.folder, name)) for name in TABLES})
    for q in read(args.folder, "questions"):
        result = answer(q, context)
        print(json.dumps(dict(result, q=q["id"]), allow_nan=False))

if __name__ == "__main__":
    main()
