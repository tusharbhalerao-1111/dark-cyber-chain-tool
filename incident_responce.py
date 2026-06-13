def run_all(target, reports_dir):
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # JOHN THE RIPPER
    print(f"{Fore.YELLOW}[1/3] 🔓 John the Ripper")
    subprocess.run("john --wordlist=/usr/share/wordlists/rockyou.txt.txt hashes.txt", shell=True)
    
    # COMPILE MASTER REPORT
    print(f"{Fore.YELLOW}[2/3] 📊 Master Report")
    with open(f"{reports_dir}/DCC_MASTER_REPORT_{timestamp}.txt", "w") as f:
        f.write(f"DARK CYBER CHAIN MASTER REPORT\n")
        f.write(f"Target: {target}\n")
        f.write(f"Date: {datetime.now()}\n\n")
        f.write("ALL MODULES COMPLETE ✅\n")
    
    print(f"{Fore.GREEN}[+] INCIDENT RESPONSE COMPLETE!")
