#!/usr/bin/env python3
from flask import Flask, render_template, request, jsonify, send_from_directory
import subprocess
import os
from datetime import datetime
import json

app = Flask(__name__, template_folder='templates', static_folder='static')
os.makedirs('reports', exist_ok=True)

class CyberShieldEnterprise:
    def __init__(self):
        self.target = "127.0.0.1"
        self.company = "CyberShield Enterprises"
        self.live_logs = []
        self.settings = {'theme': 'dark', 'auto_save': True}
    
    def log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self.live_logs.append(f"[{ts}] {msg}")
        if len(self.live_logs) > 200:
            self.live_logs.pop(0)
    
    def run_command(self, tool):
        commands = {
            # RECON
            'osint': f"theHarvester -d {self.target} -l 100 -b all 2>&1 | head -50",
            'dnsrecon': f"dnsrecon -d {self.target} -t std 2>&1 | head -50",
            'netdiscover': "netdiscover -r 192.168.1.0/24 -P 2>&1 | head -20",
            
            # SCANNING
            'nmap': f"nmap -sS -sV -sC {self.target} 2>&1 | head -50",
            'nikto': f"nikto -h http://{self.target} 2>&1 | head -50",
            'gobuster': f"gobuster dir -u http://{self.target} -w /usr/share/wordlists/dirb/common.txt -q 2>&1 | head -30",
            
            # EXPLOIT
            'sqlmap': f"sqlmap -u http://{self.target} --batch 2>&1 | head -50",
            'hydra': f"hydra -l admin -P /usr/share/wordlists/rockyou.txt {self.target} http-get / 2>&1 | head -30",
            'searchsploit': f"searchsploit {self.target} 2>&1 | head -30",
            
            # DEFENSE
            'wireshark': "echo 'Wireshark: wireshark -i lo -k -w reports/capture.pcap'",
            'beef': "echo 'BeEF: beef-xss &'",
            
            # IR
            'john': "echo 'John: john --wordlist=/usr/share/wordlists/rockyou.txt reports/hashes.txt'",
            'volatility': "echo 'Volatility Memory Analysis Ready'"
        }
        
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        cmd = commands.get(tool, "echo 'Tool ready'")
        
        try:
            result = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=90)
            filename = f"reports/{tool}_{ts}.txt"
            
            with open(filename, 'w') as f:
                f.write(f"CYBERSHIELD ENTERPRISES\n")
                f.write(f"Tool: {tool.upper()}\n")
                f.write(f"Target: {self.target}\n")
                f.write(f"Time: {datetime.now()}\n\n")
                f.write(result.stdout + result.stderr)
            
            self.log(f"✅ {tool.upper()} completed → {filename}")
            return {'status': 'success', 'file': filename, 'output': result.stdout[:800]}
        except Exception as e:
            self.log(f"❌ {tool}: {str(e)}")
            return {'status': 'error', 'message': str(e)}

dcc = CyberShieldEnterprise()

# Routes - ALL PAGES
@app.route('/')
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html', target=dcc.target, logs=dcc.live_logs[-15:])

@app.route('/recon')
def recon():
    return render_template('recon.html', target=dcc.target)

@app.route('/scan')
def scan():
    return render_template('scan.html', target=dcc.target)

@app.route('/exploit')
def exploit():
    return render_template('exploit.html', target=dcc.target)

@app.route('/defense')
def defense():
    return render_template('defense.html')

@app.route('/incident')
def incident():
    return render_template('incident.html')

@app.route('/settings')
def settings():
    return render_template('settings.html', settings=dcc.settings)

@app.route('/reports')
def reports():
    files = [f for f in os.listdir('reports') if f.endswith('.txt')][-10:]
    return render_template('reports.html', files=files)

# API Endpoints
@app.route('/api/run/<tool>')
def api_run(tool):
    result = dcc.run_command(tool)
    return jsonify(result)

@app.route('/api/target', methods=['POST'])
def api_target():
    dcc.target = request.json.get('target', dcc.target)
    dcc.log(f"🎯 Target → {dcc.target}")
    return jsonify({'target': dcc.target})

@app.route('/api/logs')
def api_logs():
    return jsonify({'logs': dcc.live_logs[-30:]})

@app.route('/reports/<filename>')
def download_report(filename):
    return send_from_directory('reports', filename, as_attachment=True)

if __name__ == '__main__':
    print("🌟 CYBERSHIELD ENTERPRISES - FULL DASHBOARD")
    print("🔗 http://localhost:5000/dashboard")
    print("📁 http://localhost:5000/reports")
    print("⚙️  http://localhost:5000/settings")
    app.run(host='0.0.0.0', port=5000, debug=False)
