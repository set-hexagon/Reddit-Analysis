
from flask import Flask, jsonify, render_template
import json

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/metrics')
def metrics():
    with open('data/analytics_cache.json') as f:
        return jsonify(json.load(f))

if __name__ == '__main__':
    app.run(debug=True)
