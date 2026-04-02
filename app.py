from flask import Flask, render_template, request, redirect, url_for
import requests
from bs4 import BeautifulSoup
import hashlib
import datetime

app = Flask(__name__)

# Website monitoring (single site)
old_hash = None
history = []

# Exam monitoring
violations = []

# Get website content
def get_content(url):
    try:
        response = requests.get(url, timeout=5)
        soup = BeautifulSoup(response.text, 'html.parser')

        # Remove scripts and styles
        for tag in soup(["script", "style"]):
            tag.extract()

        return soup.get_text()
    except:
        return None

# Generate hash
def get_hash(content):
    return hashlib.md5(content.encode()).hexdigest()

# Main route
@app.route('/', methods=['GET', 'POST'])
def index():
    global old_hash
    message = ""

    if request.method == 'POST':
        url = request.form['url']

        content = get_content(url)

        if content is None:
            message = "❌ Invalid URL or Network Error"
            return render_template('index.html', message=message, history=history, violations=violations)

        new_hash = get_hash(content)

        if old_hash is None:
            status = "🟢 Monitoring Started"
        else:
            if old_hash != new_hash:
                status = "🔴 Website Content Changed"
            else:
                status = "✅ No Change Detected"

        old_hash = new_hash

        time_now = datetime.datetime.now().strftime("%H:%M:%S")
        message = f"{url} → {status} | ⏰ {time_now}"

        history.append(message)

    return render_template('index.html', message=message, history=history, violations=violations)

# Log violations (tab switch, copy, right-click)
@app.route('/log', methods=['POST'])
def log():
    event = request.form.get('event')
    if event:
        time_now = datetime.datetime.now().strftime("%H:%M:%S")
        violations.append(f"{event} | ⏰ {time_now}")
    return "OK"

# Clear all data
@app.route('/clear', methods=['POST'])
def clear():
    global history, violations, old_hash
    history = []
    violations = []
    old_hash = None
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)