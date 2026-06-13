#!/usr/bin/env python3
from flask import Flask, render_template_string, request, jsonify
import subprocess
import os
import json
from datetime import datetime
import threading
import time

app = Flask(__name__)
reports_dir = "reports"
os.makedirs(reports_dir, exist_ok=True)

class DCCWeb:
    def __init__(self):
        self.target = "127.0.0.1"
        self.status = {}
        self.logs = []
    
    def log(self, msg):
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs.append(f"[{timestamp}] {msg}")
        if len(self.logs) > 50: self.logs.pop(0)
    
    def run_scan(self, module):
        cmd_map = {
            'info': f"theHarvester -d {self.target} -l 50 -b google",
            'nmap': f"nmap -sV -sC {self.target}",
            'nikto': f"nikto -h http://{self.target}",
            'sqlmap': f"sqlmap -u http://{self.target} --batch",
            'hydra': f"hydra -l admin -P /usr/share/wordlists/rockyou.txt {self.target} http-get /"
        }
        self.log(f"Running {module}...")
        try:
            result = subprocess.run(cmd_map.get(module, "echo Test"), shell=True, 
                                  capture_output=True, text=True, timeout=120)
            self.log(f"{module} complete")
            return result.stdout + result.stderr
        except:
            self.log(f"{module} error")
            return "Command timeout/error"
    
    def generate_report(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        with open(f"{reports_dir}/web_report_{ts}.txt", "w") as f:
            f.write("DCC Web Dashboard Report\n")
            f.write(f"Target: {self.target}\n")
            f.write(f"Time: {datetime.now()}\n")
            f.write("\n".join(self.logs[-20:]))
        return f"reports/web_report_{ts}.txt"

dcc = DCCWeb()

@app.route('/')
def dashboard():
    return render_template_string('''
<!DOCTYPE html>
<html>
<head>
    <title>Dark Cyber Chain - Web Dashboard</title>
    <meta charset="utf-8">
    <style>
        body { font-family: 'Courier New', monospace; background: #0a0a0a; color: #00ff00; margin: 0; padding: 20px; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { text-align: center; background: #1a1a1a; padding: 20px; border-radius: 10px; margin-bottom: 20px; }
        .target { font-size: 24px; color: #ff4444; }
        .btn { background: #333; color: #00ff00; border: 2px solid #00ff00; padding: 12px 24px; 
               margin: 10px; cursor: pointer; border-radius: 5px; font-family: monospace; font-size: 16px; }
        .btn:hover { background: #00ff00; color: #000; }
        .btn-running { background: #ffaa00; color: #000; }
        .logs { background: #000; border: 1px solid #333; height: 400px; overflow-y: scroll; 
                padding: 15px; font-size: 14px; line-height: 1.4; white-space: pre-wrap; }
        .grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 20px; }
        .status { text-align: center; padding: 20px; background: #1a1a1a; border-radius: 10px; }
        .reports { background: #111; padding: 20px; border-radius: 10px; margin-top: 20px; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🕷️ Dark Cyber Chain v6.0</h1>
            <p class="target">Target: <strong>{{ target }}</strong> | <a href="/reports" target="_blank">📁 Reports</a></p>
        </div>
        
        <div class="grid">
            <div class="status">
                <h3>Status</h3>
                <pre>{{ logs[-5:] | join('\n') }}</pre>
            </div>
            
            <div>
                <h3>🔍 Modules</h3>
                <button class="btn" onclick="runModule('info')">OSINT Gathering</button>
                <button class="btn" onclick="runModule('nmap')">Nmap Scan</button>
                <button class="btn" onclick="runModule('nikto')">Nikto Web</button>
                <button class="btn" onclick="runModule('sqlmap')">SQLMap</button>
                <button class="btn" onclick="runModule('hydra')">Hydra Brute</button>
            </div>
        </div>
        
        <div class="logs" id="logs">
            Loading...
        </div>
        
        <div class="reports">
            <button class="btn" onclick="generateReport()">📊 Generate Report</button>
            <button class="btn" onclick="setTarget()">⚙️  Change Target</button>
        </div>
    </div>

    <script>
        const logsEl = document.getElementById('logs');
        
        function runModule(module) {
            const btn = event.target;
            btn.textContent = 'Running...';
            btn.classList.add('btn-running');
            
            fetch('/run/' + module, {method: 'POST'})
                .then(r => r.json())
                .then(data => {
                    logsEl.textContent += '\n' + data.log;
                    logsEl.scrollTop = logsEl.scrollHeight;
                })
                .finally(() => {
                    btn.textContent = module.toUpperCase();
                    btn.classList.remove('btn-running');
                });
        }
        
        function generateReport() {
            fetch('/report', {method: 'POST'})
                .then(r => r.json())
                .then(data => {
                    logsEl.textContent += '\nReport: ' + data.file;
                    window.open('/reports/' + data.file);
                });
        }
        
        function setTarget() {
            const target = prompt('Target IP/Domain:', '127.0.0.1');
            if (target) {
                fetch('/target', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({target: target})
                });
            }
        }
        
        // Auto refresh
        setInterval(() => {
            fetch('/status').then(r => r.json()).then(data => {
                document.querySelector('.target strong').textContent = data.target;
                logsEl.textContent = data.logs.slice(-20).join('\n');
            });
        }, 2000);
    </script>
</body>
</html>
    ''', target=dcc.target, logs=dcc.logs[-10:])
    
@app.route('/status')
def status():
    return jsonify({'target': dcc.target, 'logs': dcc.logs[-20:]})

@app.route('/run/<module>', methods=['POST'])
def run_module(module):
    log = dcc.run_scan(module)
    dcc.log(f"{module}: {log[:100]}...")
    return jsonify({'log': log[:500]})

@app.route('/target', methods=['POST'])
def set_target():
    data = request.json
    dcc.target = data.get('target', '127.0.0.1')
    dcc.log(f"Target changed to {dcc.target}")
    return jsonify({'status': 'ok'})

@app.route('/report', methods=['POST'])
def report():
    filename = dcc.generate_report()
    dcc.log(f"Report generated: {filename}")
    return jsonify({'file': filename})

@app.route('/reports/<path:filename>')
def serve_report(filename):
    return app.send_static_file(os.path.join(reports_dir, filename))

if __name__ == '__main__':
    print("🌐 Dark Cyber Chain Web Dashboard")
    print("🔗 Open Firefox: http://localhost:5000")
    print("📁 Reports: http://localhost:5000/reports/")
    app.run(host='0.0.0.0', port=5000, debug=False)
