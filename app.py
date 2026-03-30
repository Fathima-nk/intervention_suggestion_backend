from flask import Flask, jsonify
from services.intervention import student_intervention_recommendation

app = Flask(__name__)
app.json.sort_keys = False

@app.route("/student/intervention/<int:student_id>", methods=["GET"])
def get_intervention(student_id):
    result = student_intervention_recommendation(student_id)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)