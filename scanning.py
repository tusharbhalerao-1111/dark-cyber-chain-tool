def run_all(target, reports_dir):
    print(f"{Fore.CYAN}[+] 🔎 FULL VULNERABILITY SCANNING - {target}")
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. NMAP Complete (Direct)
    print(f"{Fore.YELLOW}[1/7] 🛡️ Nmap Full Scan")
    nmap_cmd = f"nmap -sS -sV -sC -O -p- -sU --script vuln,auth {target} -oA {reports_dir}/nmap_full_{timestamp}"
    subprocess.run(nmap_cmd, shell=True)
    
    # 2. NIKTO (Direct)
    print(f"{Fore.YELLOW}[2/7] 🌐 Nikto Web Scan")
    subprocess.run(f"nikto -h {target} -o {reports_dir}/nikto_{timestamp}.txt", shell=True)
    
    # 3. DIRB/GOBUSTER (Direct)
    print(f"{Fore.YELLOW}[3/7] 📁 Directory Bruteforce")
    subprocess.run(f"gobuster dir -u http://{target} -w /usr/share/wordlists/dirb/common.txt -o {reports_dir}/gobuster_{timestamp}.txt", shell=True)
    
    # 4. WHATWEB (Direct)
    print(f"{Fore.YELLOW}[4/7] 🔍 WhatWeb")
    subprocess.run(f"whatweb -v {target} | tee {reports_dir}/whatweb_{timestamp}.txt", shell=True)
    
    # 5. NUCLEI (Direct - modern scanner)
    print(f"{Fore.YELLOW}[5/7] ⚡ Nuclei")
    subprocess.run(f"nuclei -u {target} -o {reports_dir}/nuclei_{timestamp}.txt", shell=True)
    
    print(f"{Fore.GREEN}[+] ✅ SCANNING COMPLETE!")
