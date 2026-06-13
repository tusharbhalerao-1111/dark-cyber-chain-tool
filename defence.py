def run_all(reports_dir):
    print(f"{Fore.BLUE}[+] 🛡️ DEFENSE & MONITORING")
    
    # WIRESHARK
    print(f"{Fore.YELLOW}[1/3] 📡 Wireshark")
    subprocess.Popen(["wireshark", "-i", "eth0", "-k", "-w", f"{reports_dir}/live_capture.pcap"])
    
    # BURPSUITE
    print(f"{Fore.YELLOW}[2/3] 🕷️ Burp Suite")
    subprocess.Popen(["burpsuite"])
    
    # BEEF
    print(f"{Fore.YELLOW}[3/3] 🥩 BeEF XSS")
    subprocess.Popen(["beef-xss"])
    
    print(f"{Fore.GREEN}[+] Defense tools launched!")
