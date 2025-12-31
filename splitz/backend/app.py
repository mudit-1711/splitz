from flask import Flask, request, jsonify
from flask_cors import CORS
from collections import defaultdict

app = Flask(__name__)
CORS(app)

groups = defaultdict(list)

@app.route("/add", methods=["POST"])
def add_person():
    data = request.json
    group = data.get("group", "").strip()
    name = data.get("name", "").strip()
    amount = float(data.get("amount", 0))

    if not group or not name:
        return jsonify({"error": "Group and name required"}), 400

    groups[group].append({
        "name": name,
        "amount": amount
    })

    return jsonify({"status": "added"})

@app.route("/distribute/<group>")
def distribute(group):
    if group not in groups or len(groups[group]) == 0:
        return jsonify(["No people added yet in this group"])

    people = groups[group]
    total = sum(p["amount"] for p in people)
    share = total / len(people)

    net = []
    for p in people:
        net.append({"name": p["name"], "balance": p["amount"] - share})

    result = []

    while True:
        giver = min(net, key=lambda x: x["balance"])
        taker = max(net, key=lambda x: x["balance"])

        if giver["balance"] >= 0 or taker["balance"] <= 0:
            break

        amt = min(-giver["balance"], taker["balance"])
        result.append(f"{giver['name']} pays {taker['name']} : {round(amt,2)}")

        giver["balance"] += amt
        taker["balance"] -= amt

    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
