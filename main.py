#!/usr/bin/env python3
import os
import subprocess
import sys
from datetime import datetime

# FIXED Colorama - Safe implementation
class Colors:
    def __init__(self):
        self.red = '\033[91m'
        self.green = '\033[92m'
        self.yellow = '\033[93m'
        self.blue = '\033[94m'
        self.cyan = '\033[96m'
        self.white = '\033[97m'
        self.end = '\033[0m'
        self.magenta = '\033[95m'

colors = Colors()

class DarkCyberChain:
    def __init__(self):
        self.target = "127.0.0.1"
        self.port = 80
        self.reports_dir = "reports"
        os.makedirs(self.reports_dir, exist_ok=True)
    
    def banner(self):
        print(f"""
{colors.red}██╗  ██╗███████╗███╗   ███╗███████╗  🌐 LOCALHOST MODE
{colors.yellow}Dark Cyber Chain v6.0 - Localhost Pentest Framework
{colors.cyan}Target: {self.target}:{self.port} | Reports: {self.reports_dir}/
        """)
    
    def clear(self):
        os.system('clear')
    
    def check_services(self):
        print(f"{colors.cyan}[+] Local Services Scan...")
        try:
            result = subprocess.check_output("netstat -tlnp 2>/dev/null | grep LISTEN || ss -tlnp | head -20", shell=True).decode()
            print(result[:800])
        except:
            print("netstat/ss not available")
    
    def run_cmd(self, cmd, desc=""):
        print(f"{colors.green}[+] {desc}")
        try:
            subprocess.run(cmd, shell=True, timeout=60)
            print(f"{colors.green}✅ Complete!")
        except:
            print(f"{colors.yellow}⚠️  Timeout/Skipped")
    
    def info_gathering(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        print(f"{colors.magenta}🔍 LOCALHOST INFO GATHERING")
        
        self.run_cmd("sudo netdiscover -i eth0 -r 192.168.1.0/24 -P || echo 'No netdiscover'", "Network Discovery")
        self.run_cmd("netstat -tlnp 2>/dev/null | tee reports/netstat.txt || ss -tlnp | tee reports/ss.txt", "Services")
        self.run_cmd("lsof -i -P -n | head -20 | tee reports/lsof.txt", "Open Ports")
        self.run_cmd(f"whois {self.target} | tee reports/whois.txt", "WHOIS")
    
    def scanning(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        print(f"{colors.magenta}🔎 LOCALHOST SCANNING")
        
        self.run_cmd(f"nmap -sS -sV -sC -p 1-1000 {self.target} -oN reports/nmap_{ts}.txt", "TCP Scan")
        self.run_cmd(f"nmap -sU -p 1-100 {self.target} -oN reports/udp_{ts}.txt", "UDP Scan")
        
        # Web tests
        self.run_cmd("curl -I http://localhost:80 2>&1 || curl -I http://127.0.0.1:8000 2>&1 || echo 'No web'", "Web Check")
        self.run_cmd("nikto -h http://localhost -o reports/nikto.txt 2>/dev/null || echo 'No web'", "Nikto")
        self.run_cmd("gobuster dir -u http://localhost -w /usr/share/wordlists/dirb/common.txt -q -o reports/gobuster.txt 2>/dev/null || echo 'No web'", "Dirs")
    
    def attacks(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        print(f"{colors.red}⚔️  LOCALHOST ATTACKS")
        
        self.run_cmd("sqlmap -u http://localhost --batch 2>/dev/null || echo 'No SQLi test'", "SQLMap")
        self.run_cmd("hydra -l admin -P /usr/share/wordlists/dirb/common.txt 127.0.0.1 http-get / 2>/dev/null || echo 'Brute test'", "Hydra")
        self.run_cmd("searchsploit localhost | head -10", "Exploits")
    
    def defense(self):
        print(f"{colors.blue}🛡️ LOCAL DEFENSE")
        os.system("wireshark -i lo -k -w reports/local.pcap &")
        os.system("sudo tcpdump -i lo -w reports/tcpdump.pcap 2>/dev/null &")
        print(f"{colors.yellow}🔴 Wireshark/TCPDump running on localhost interface")
        print("🔴 Burp: burpsuite &")
    
    def ir(self):
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        print(f"{colors.yellow}📊 INCIDENT RESPONSE")
        
        self.run_cmd("ps aux | head -20 | tee reports/processes.txt", "Processes")
        self.run_cmd("sudo iptables -L -n | tee reports/firewall.txt 2>/dev/null || echo 'No iptables'", "Firewall")
        self.run_cmd("df -h | tee reports/disk.txt", "Disk Usage")
        
        with open(f"reports/LOCAL_REPORT_{ts}.txt", "w") as f:
            f.write(f"LOCALHOST SECURITY REPORT\n")
            f.write(f"Target: {self.target}:{self.port}\n")
            f.write(f"Generated: {datetime.now()}\n\n")
            f.write("See reports/ for details\n")
        print(f"{colors.green}✅ MASTER REPORT: reports/LOCAL_REPORT_{ts}.txt")
    
    def menu(self):
        self.check_services()
        while True:
            self.clear()
            self.banner()
            print("\n1️⃣  Info Gathering")
            print("2️⃣  Scanning") 
            print("3️⃣  Attacks")
            print("4️⃣  Defense")
            print("5️⃣  Incident Response")
            print("6️⃣  Settings")
            print("7️⃣  Reports")
            print("0️⃣  Exit")
            
            c = input(f"\n{colors.cyan}DCC> ").strip()
            
            if c == "1": self.info_gathering()
            elif c == "2": self.scanning()
            elif c == "3": self.attacks()
            elif c == "4": self.defense()
            elif c == "5": self.ir()
            elif c == "6":
                self.target = input("Target (default 127.0.0.1): ").strip() or "127.0.0.1"
                self.port = input("Port (default 80): ").strip() or "80"
            elif c == "7":
                os.system("ls -la reports/ 2>/dev/null || echo 'No reports - run scans first'")
            elif c == "0": break
            
            input(f"\n{colors.yellow}⏎ Press Enter...")
    
    def run(self):
        try:
            self.menu()
        except KeyboardInterrupt:
            print(f"\n{colors.yellow}👋 Goodbye!")

if __name__ == "__main__":
    DarkCyberChain().run()
