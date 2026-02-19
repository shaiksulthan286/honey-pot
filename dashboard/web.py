"""Flask web dashboard for honeypot events."""

from flask import Flask, render_template, jsonify
from event_logging.logger import get_recent_events, get_statistics, get_events_by_ip

app = Flask(__name__)


@app.route('/')
def index():
    """Main dashboard page."""
    return render_template('index.html')


@app.route('/api/events')
def api_events():
    """API endpoint for recent events."""
    limit = 50
    events = get_recent_events(limit)
    return jsonify(events)


@app.route('/api/stats')
def api_stats():
    """API endpoint for statistics."""
    stats = get_statistics()
    return jsonify(stats)


@app.route('/api/events/<ip>')
def api_events_by_ip(ip):
    """API endpoint for events by IP."""
    events = get_events_by_ip(ip)
    return jsonify(events)


if __name__ == '__main__':
    print("[*] Starting dashboard on http://127.0.0.1:5000")
    app.run(host='127.0.0.1', port=5000, debug=False)