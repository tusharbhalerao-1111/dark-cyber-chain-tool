import os
import subprocess
from colorama import Fore
from datetime import datetime

def run_all(target, reports_dir):
    print(f"{Fore.CYAN}[+] 🚀 FULL INFORMATION GATHERING - {target}")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. THEHARVESTER (Direct tool)
    print(f"{Fore.YELLOW}[1/6] 🔍 OSINT - theHarvester")
    subprocess.run(f"theHarvester -d {target} -b all -f {reports_dir}/theharvester_{timestamp}.html", shell=True)
    
    # 2. RECON-NG (Direct tool)
    print(f"{Fore.YELLOW}[2/6] 🕵️ Recon-ng")
    recon_script = f"""use recon/domains-hosts/shodan_hostname
set SOURCE {target}
run
use recon/domains-contacts/whois_pocs
set SOURCE {target}
run
exit"""
    with open(f"{reports_dir}/recon_{timestamp}.txt", "w") as f:
        f.write(recon_script)
    subprocess.run(f"echo '{recon_script}' | recon-ng", shell=True)
    
    # 3. DNSRECON (Direct tool)
    print(f"{Fore.YELLOW}[3/6] 🌐 DNS Recon")
    subprocess.run(f"dnsrecon -d {target} -t axfr,std,brute -D /usr/share/dnsrecon/data/dnsmap.txt -csv {reports_dir}/dnsrecon_{timestamp}.csv", shell=True)
    
    # 4. NETDISCOVER (Local network)
    print(f"{Fore.YELLOW}[4/6] 📡 Network Discovery")
    subprocess.run("sudo netdiscover -r 192.168.1.0/24 -P", shell=True)
    
    # 5. WHOIS & DIG
    print(f"{Fore.YELLOW}[5/6] 📋 WHOIS/DIG")
    subprocess.run(f"whois {target} | tee {reports_dir}/whois_{timestamp}.txt", shell=True)
    subprocess.run(f"dig {target} ANY | tee -a {reports_dir}/whois_{timestamp}.txt", shell=True)
    
    print(f"{Fore.GREEN}[6/6] ✅ INFO GATHERING COMPLETE!")
