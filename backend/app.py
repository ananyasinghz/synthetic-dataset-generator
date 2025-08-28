# app.py
from database.db import SessionLocal, Dataset
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
from database.db import init_db, save_dataset, get_datasets
from generators.text_generator import generate_text_samples
import os
import csv
import io
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

print("HF_API_KEY:", os.getenv("HF_API_KEY"))

app = Flask(__name__)
CORS(app)

# Initialize database
init_db()

# Root route (health check)
@app.route("/", methods=["GET"])
def home():
    return jsonify({"message": "Synthetic Dataset API is running 🚀"})

# Get all datasets
@app.route("/datasets", methods=["GET"])
def list_datasets():
    datasets = get_datasets()
    return jsonify([
        {"id": d.id, "name": d.name, "description": d.description, "content": d.content}
        for d in datasets
    ])

# Create a dataset manually
@app.route("/datasets", methods=["POST"])
def create_dataset():
    data = request.json
    dataset = save_dataset(data["name"], data["description"], data["content"])
    return jsonify({
        "id": dataset.id,
        "name": dataset.name,
        "description": dataset.description,
        "content": dataset.content
    })

# Download dataset
@app.route("/datasets/<int:dataset_id>", methods=["GET"])
def download_dataset(dataset_id):
    session = SessionLocal()
    try:
        dataset = session.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not dataset:
            return jsonify({"error": "Dataset not found"}), 404

        return Response(
            dataset.content,
            mimetype="text/csv",
            headers={"Content-Disposition": f"attachment; filename={dataset.name}.csv"}
        )
    finally:
        session.close()

# Delete dataset
@app.route('/datasets/<int:dataset_id>', methods=['DELETE'])
def delete_dataset(dataset_id):
    session = SessionLocal()
    try:
        dataset = session.query(Dataset).filter(Dataset.id == dataset_id).first()
        if not dataset:
            return jsonify({"success": False, "message": f"Dataset {dataset_id} not found"}), 404

        session.delete(dataset)
        session.commit()
        return jsonify({"success": True, "message": f"Dataset {dataset_id} deleted"})
    finally:
        session.close()

# Generate synthetic dataset
@app.route("/generate-dataset", methods=["POST"])
def generate_dataset():
    data = request.get_json()
    prompt = data.get("prompt")
    num_samples = int(data.get("num_samples", 5))  # how many datapoints
    max_new_tokens = int(data.get("max_new_tokens", 96))  # optional: tokens per generation
    per_model_timeout = int(data.get("timeout", 60))      # optional: per model timeout

    if not prompt:
        return jsonify({"error": "Missing 'prompt' in request body"}), 400

    logger.info(f"Generating dataset: prompt='{prompt[:50]}...', num_samples={num_samples}")

    # Generate text samples (now returns dict with results and errors)
    generation_output = generate_text_samples(
        prompt=prompt,
        num_samples=num_samples,
        max_new_tokens=max_new_tokens,
        per_model_timeout=per_model_timeout
    )

    raw_results = generation_output.get("results", [])
    errors = generation_output.get("errors", [])

    # Log any errors
    if errors:
        logger.warning(f"Generation errors: {errors}")

    # Prepare CSV rows and compute average score
    rows = []
    for item in raw_results:
        text = item.get("text", "").strip()
        score = float(item.get("score", 0.0))
        rows.append([text, score])

    if not rows:
        return jsonify({
            "error": "Failed to generate any valid samples",
            "errors": errors
        }), 500

    # Save CSV string
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["Datapoint", "Score"])
    writer.writerows(rows)
    csv_content = output.getvalue()

    # Save dataset in DB
    dataset = save_dataset(
        name=f"Generated Dataset ({prompt[:15]}...)",
        description=f"Auto-generated dataset with {len(rows)} rows",
        content=csv_content
    )

    # Compute average score
    avg_score = round(sum(r[1] for r in rows) / len(rows), 3) if rows else 0.0

    logger.info(f"Generated {len(rows)} samples with avg score {avg_score}")

    return jsonify({
        "id": dataset.id,
        "name": dataset.name,
        "description": dataset.description,
        "content": dataset.content,
        "samples": rows,
        "average_score": avg_score,
        "errors": errors,
        "total_generated": len(rows),
        "requested": num_samples
    })


if __name__ == "__main__":
    app.run(debug=True)