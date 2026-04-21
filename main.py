import os
import random
import time

import elasticapm
from elasticapm.contrib.flask import ElasticAPM
from flask import Flask, jsonify

app = Flask(__name__)

# APM agent is configured entirely from ELASTIC_APM_* environment variables.
# ElasticAPM(app) hooks into Flask's request lifecycle automatically.
apm = ElasticAPM(app)


@app.route("/")
def home():
    return jsonify(message="Elastic APM Python test app is running.")


@app.route("/slow")
def slow():
    """Simulates variable latency so you can see it in APM traces."""
    delay = random.uniform(0.1, 0.5)
    time.sleep(delay)
    return jsonify(message=f"Slept for {delay:.3f}s")


@app.route("/error")
def error():
    """Captures a handled exception and sends it to APM."""
    try:
        raise ValueError("intentional test error from /error endpoint")
    except ValueError:
        apm.capture_exception()
    return jsonify(message="error captured and sent to APM"), 500


@app.route("/unhandled-error")
def unhandled_error():
    """Raises an unhandled exception — Flask/APM middleware captures it."""
    raise RuntimeError("intentional unhandled error from /unhandled-error endpoint")


@app.route("/transaction")
def transaction():
    """Creates nested custom spans so you can inspect the trace waterfall."""
    with elasticapm.capture_span("db.query", span_type="db", span_subtype="postgresql"):
        time.sleep(random.uniform(0.02, 0.1))

    with elasticapm.capture_span("http.external", span_type="external", span_subtype="http"):
        time.sleep(random.uniform(0.01, 0.05))

    return jsonify(message="transaction with 2 spans sent to APM.")


@app.route("/custom-labels")
def custom_labels():
    """Adds custom labels to the transaction — searchable in APM UI."""
    elasticapm.label(
        user_id="user-42",
        tenant="churchdesk",
        feature_flag="new-dashboard",
    )
    return jsonify(message="transaction with custom labels sent to APM.")


if __name__ == "__main__":
    print("Starting test server on :8080")
    print("Routes:")
    print("  GET /               — simple request, fast response")
    print("  GET /slow           — simulates a slow operation (100–500ms)")
    print("  GET /error          — reports a handled exception to APM")
    print("  GET /unhandled-error — unhandled exception, captured by middleware")
    print("  GET /transaction    — creates nested spans inside a transaction")
    print("  GET /custom-labels  — adds searchable labels to the transaction")
    app.run(host="0.0.0.0", port=8080, debug=False)
