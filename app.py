from flask import Flask, jsonify, render_template, request
import json
import os

app = Flask(__name__)

# Master list of reviewers
all_reviewers = ["Aniket", "Amit", "Amey", "Durgesh", "Ruchika", "Smitha","Shubhika"]

# Password for access control
PASSWORD = "review123"

# JSON file to store reviewer rotation state
state_file = "/home/qatest/team-qa/reviewer_index.json"


def load_state():
    if os.path.exists(state_file):
        with open(state_file, "r") as f:
            return json.load(f)
    return {"last": -1}


def save_state(rotation, previous_reviewers):
    with open(state_file, "w") as f:
        json.dump(rotation, f)


def get_next_reviewers(requester_name, review_count):
    state = load_state()
    last_index = state.get("last", -1)
    # Find next reviewers, skipping requester
    assigned = []
    count = 0
    idx = last_index
    while count < review_count:
        idx = (idx + 1) % len(all_reviewers)
        reviewer = all_reviewers[idx]
        if reviewer.lower() != requester_name.lower():
            assigned.append(reviewer)
            count += 1
    # Save new last index
    save_state({"last": idx}, None)
    return assigned, []


@app.route('/')
def index():
    return render_template('index.html')


@app.route('/get-reviewer', methods=['POST'])
def get_reviewer():
    data = request.get_json()
    password = data.get("password", "").strip()
    requester = data.get("requester", "").strip()
    review_count = int(data.get("review_count", 1))

    if password != PASSWORD:
        return jsonify({"success": False, "message": "Invalid password!"})

    # Case-insensitive check
    if not requester or requester.lower() not in [r.lower() for r in all_reviewers]:
        return jsonify({"success": False, "message": "Invalid requester name!"})

    if review_count < 1 or review_count > 2:
        return jsonify({"success": False, "message": "Review count must be 1 or 2."})

    reviewers, previous_reviewers = get_next_reviewers(requester, review_count)
    if not reviewers or len(reviewers) < review_count:
        return jsonify({"success": False, "message": "Unable to assign enough reviewers."})

    # Capitalize names for display
    reviewers_cap = [r.capitalize() for r in reviewers]
    previous_cap = [r.capitalize() for r in previous_reviewers] if previous_reviewers else ["None"]

    return jsonify({
        "success": True,
        "reviewers": reviewers_cap,
        "previous_reviewers": previous_cap
    })


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)