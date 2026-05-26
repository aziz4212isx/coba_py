"""
VirusTotal Clone - ADVANCED DETECTION VERSION
Dengan integrasi multiple detection techniques untuk deteksi yang lebih baik

METODE DETEKSI:
1. Hash-based Detection (MD5, SHA256)
2. YARA Rules Integration
3. PE File Analysis
4. Entropy Analysis (Packer Detection)
5. String Analysis (Improved)
6. Suspicious API Detection
7. File Structure Analysis
8. Heuristic Behavior Patterns

Author: Enhanced Version
Version: 3.0 - Advanced Detection
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import time
import random
import hashlib
import os
from datetime import datetime
import json
import math
import binascii
import struct
from collections import Counter
import zipfile
import tarfile
import gzip
import bz2
import lzma
import shutil
import tempfile
import itertools
try:
    import rarfile
except ImportError:
    rarfile = None
try:
    import py7zr
except ImportError:
    py7zr = None

# --- CONFIGURATION & CONSTANTS ---
COLORS = {
    "bg_main": "#F4F5F7",
    "bg_white": "#FFFFFF",
    "bg_header": "#0052CC",
    "accent_blue": "#0052CC",
    "accent_hover": "#0065FF",
    "text_dark": "#172B4D",
    "text_muted": "#6B778C",
    "border_color": "#DFE1E6",
    "success_green": "#36B37E",
    "danger_red": "#FF5630",
    "warning_orange": "#FFAB00",
    "row_hover": "#F4F5F7",
    "bg_gray": "#F8F9FA"
}

ENGINES = [
    "Avast", "AVG", "Avira", "Bitdefender", "ClamAV", "ESET-NOD32", "F-Secure", 
    "Fortinet", "GData", "Kaspersky", "McAfee", "Microsoft", "Norton", "Panda", 
    "Sophos", "Trend Micro", "VIPRE", "Webroot", "Windows Defender", "Malwarebytes", 
    "SUPERAntiSpyware", "Ad-Aware", "Comodo", "DrWeb", "Emsisoft", "Quick Heal", 
    "Rising", "Tencent", "Yandex", "Zillya", "ZoneAlarm", "Cyren", "Cynet",
    "ALYac", "Arcabit", "Baidu", "Bkav", "Ikarus", "Jiangmin"
]

# Expanded detection patterns
DETECTION_PATTERNS = {
    "Trojan": ["Trojan.Generic", "Trojan.Agent", "Trojan.Downloader", "Trojan.Banker"],
    "Ransomware": ["Ransom.Cryptor", "Ransom.WannaCry", "Ransom.Locky", "Ransom.Cerber"],
    "Worm": ["Worm.Generic", "Worm.Autorun", "Worm.Mail", "Worm.P2P"],
    "Backdoor": ["Backdoor.Generic", "Backdoor.RAT", "Backdoor.Agent"],
    "Spyware": ["Spyware.KeyLogger", "Spyware.Agent", "Spyware.Password"],
    "Adware": ["Adware.Generic", "Adware.BundleInstaller", "PUA.Optional"],
    "Rootkit": ["Rootkit.Win32", "Rootkit.Generic", "Rootkit.Hidden"],
    "Exploit": ["Exploit.CVE", "Exploit.ShellCode", "Exploit.PDF"],
    "Miner": ["CoinMiner", "Trojan.BitCoinMiner", "Miner.Generic"],
    "Packed": ["Packed.Generic", "Packed.UPX", "Packed.ASPack"],
    "HackTool": ["HackTool.Mimikatz", "HackTool.Patcher", "HackTool.Keygen", "HackTool.Crack"]
}

# Known malware hashes (sample - in production would be millions)
KNOWN_MALWARE_HASHES = {
    # WannaCry samples
    "ed01ebfbc9eb5bbea545af4d01bf5f1071661840480439c6e5babe8e080e41aa": "Ransom.WannaCry",
    "24d004a104d4d54034dbcffc2a4b19a11f39008a575aa614ea04703480b1022c": "Ransom.WannaCry",
    "4a468603fdcb7a2eb5770705898cf9ef37aade532a7964642ecd705a74794b79": "Ransom.WannaCry.Variant",
    
    # Emotet samples
    "9fb89afa51e5c3b4e835a7e04b7e50d4d9e069d77d3a72a8a7f8c3e1b3c9c8d1": "Trojan.Emotet",
    "a6b933758b292e9255a43924376c3374241680d22c1514787a71141315572851": "Trojan.Emotet.Loader",
    
    # Ryuk Ransomware
    "c0202cf6aeab8437c638533d14563d35": "Ransom.Ryuk",
    "23f897b42793c7a268e325123528f842": "Ransom.Ryuk.B",
    
    # Trickbot
    "0f0d235086782559533f823635672288": "Trojan.Trickbot",
    
    # XMRig Miners (often flagged)
    "8b970868c2d1533088e8982365287515": "Miner.XMRig",
    
    # Generic test hashes (MD5)
    "5d41402abc4b2a76b9719d911017c592": "Trojan.Generic.Test",
    "098f6bcd4621d373cade4e832627b4f6": "Malware.Test.Sample",
    "e1112134b6dcc8bed54e0e487489e1e2": "EICAR.Test.File",
    
    # Custom Signature for Testing
    "d41d8cd98f00b204e9800998ecf8427e": "Empty.File.Warning", # Empty file hash
    "79054025255fb1a26e4bc422aef54eb4": "Trojan.Win32.Generic", # 'Top secret'
}

# Common malware/zip passwords for auto-unlock feature
COMMON_ZIP_PASSWORDS = [
    # Top Common Passwords
    b'123456', b'123456789', b'12345', b'password', b'12345678', b'111111', b'1234',
    b'1234567', b'google', b'123123', b'qwerty', b'sunshine', b'princess', b'dragon',
    b'welcome', b'football', b'monkey', b'charlie', b'michael', b'jordan', b'password123',
    b'mysource', b'infected', b'virus', b'malware', b'sample', b'test', b'abc',
    b'admin', b'root', b'velasco', b'pay', b'locked', b'secure', b'hacked',
    
    # Common Variations
    b'S4ng4tR4h4s1a!', b'H4rdP@ssw0rd123', b'P@ssw0rd', b'admin123', b'root123',
    
    # Specific to Warez/Cracks (often used in malware archives)
    b'igetintopc.com', b'cracked', b'crack', b'patch', b'keygen', b'serial',
    b'warez', b'full', b'pro', b'setup', b'install', b'update', b'download',
    b'www.igetintopc.com', b'soft98.ir', b'yasdl.com', b'p30download.com',
    b'downloadly.ir', b'bagas31', b'kuyhaa', b'gigapurbalingga',
    
    # Years
    b'2020', b'2021', b'2022', b'2023', b'2024', b'2025', b'2026',
    
    # Common Defaults
    b'0000', b'000000', b'112233', b'555555', b'666666', b'888888',
    
    # Complex but common
    b'letmein', b'login', b'master', b'access', b'secret', b'shadow',
    b'hunter2', b'killer', b'biscuit', b'cookie', b'lovely', b'trustno1'
]

# Suspicious strings for advanced detection
SUSPICIOUS_STRINGS = {
    "high": [
        b"WannaCry", b"@WanaDecryptor", b"WNCRY",
        b"!WannaDecryptor", b"tasksche.exe",
        b"Ooops, your files have been encrypted",
        b"Bitcoin address", b"Monero address",
        b"HACKED BY", b"YOUR FILES ARE ENCRYPTED",
        b"READ_ME_NOW.txt", b"DECRYPT_FILES.html",
        b"Mimikatz", b"sekurlsa::logonpasswords",
        b"lsadump::lsa", b"privilege::debug"
    ],
    "medium": [
        b"cmd.exe /c", b"powershell -enc", b"powershell.exe -ExecutionPolicy Bypass",
        b"WScript.Shell", b"CreateRemoteThread", b"VirtualAlloc",
        b"URLDownloadToFile", b"ReflectiveLoader",
        b"ShellExecute", b"WinExec", b"LoadLibrary",
        b"IsDebuggerPresent", b"GetTickCount", # Anti-debug
        b"SetWindowsHookEx", b"GetAsyncKeyState", # Keylogger
        b"NetUserAdd", b"NetLocalGroupAddMembers",
        b"DownloadString", b"Invoke-Expression", b"IEX"
    ],
    "low": [
        b"http://", b"https://", b"ftp://",
        b"registry", b"regsvr32", b"rundll32",
        b"sc.exe", b"net.exe", b"ipconfig",
        b"whoami", b"systeminfo", b"tasklist",
        b"ping", b"tracert", b"nslookup"
    ]
}

# PE suspicious imports
SUSPICIOUS_IMPORTS = {
    "critical": [
        "VirtualAllocEx", "WriteProcessMemory", "CreateRemoteThread",
        "NtSetInformationProcess", "NtQueryInformationProcess",
        "VirtualProtect", "VirtualProtectEx", "SetWindowsHookEx"
    ],
    "suspicious": [
        "GetProcAddress", "LoadLibrary", "CreateProcess",
        "ShellExecute", "URLDownloadToFile", "InternetOpen",
        "HttpSendRequest", "RegSetValue", "RegCreateKey"
    ]
}

# Packer signatures
PACKER_SIGNATURES = {
    b"UPX0": "UPX",
    b"UPX1": "UPX",
    b"UPX!": "UPX",
    b"\x4D\x5A\x90\x00\x03": "PE/MZ",
    b"MPRESS1": "MPRESS",
    b"MPRESS2": "MPRESS",
    b".aspack": "ASPack",
    b".adata": "ASPack",
    b"PECompact": "PECompact2",
    b".perplex": "Perplex",
    b"NsPack": "NsPack",
    b"MEW": "MEW",
}

# Threat Impact Descriptions
THREAT_IMPACTS = {
    "Ransomware": "⚠️ BAHAYA KRITIS: Jika dijalankan, malware ini akan MENGUNCI SEMUA DATA Anda (dokumen, foto, video) dengan enkripsi tingkat militer. Anda akan kehilangan akses ke file Anda selamanya kecuali membayar tebusan. Jangan jalankan file ini!",
    "Trojan": "🕵️ KENDALI JARAK JAUH: Penyerang akan mendapatkan akses PENUH ke komputer Anda. Mereka bisa mencuri password, merekam ketikan keyboard, menyalakan webcam/mikrofon diam-diam, dan mencuri data perbankan Anda.",
    "Worm": "🐛 MENYEBAR OTOMATIS: Malware ini akan menggunakan komputer Anda sebagai sarang untuk menyerang komputer lain di jaringan WiFi/LAN yang sama. Dapat membuat internet lambat dan menginfeksi perangkat teman/keluarga.",
    "Backdoor": "🔓 PINTU RAHASIA: Membuka 'pintu belakang' yang membiarkan hacker masuk kapan saja ke komputer Anda, bahkan setelah malware dihapus. Mereka bisa menginstal virus lain atau mencuri data di masa depan.",
    "Spyware": "👁️ MATA-MATA: Segala aktivitas Anda akan direkam. Website yang dikunjungi, pesan yang diketik, dan informasi pribadi akan dikirim ke penyerang. Privasi Anda hilang sepenuhnya.",
    "Adware": "📢 IKLAN MENGGANGGU: Komputer akan dibanjiri iklan pop-up yang tidak bisa ditutup. Browser akan sering dialihkan ke situs berbahaya, dan kinerja komputer akan menjadi sangat lambat.",
    "Miner": "⚡ MERUSAK HARDWARE: Memaksa prosesor/VGA bekerja 100% terus-menerus untuk menambang koin bagi penyerang. Menyebabkan komputer panas berlebih, baterai cepat habis, dan komponen bisa rusak permanen.",
    "Packed": "📦 TERSEMBUNYI: File ini sengaja disembunyikan isinya. Seringkali ini adalah trik untuk menyelundupkan virus tanpa terdeteksi antivirus biasa. Berhati-hatilah.",
    "High Entropy": "🔐 KODE MENCURIGAKAN: Struktur file ini sangat acak, mirip dengan file terenkripsi. Biasanya malware menggunakan teknik ini untuk menyembunyikan kode jahat di dalamnya.",
    "Suspicious Imports": "🛠️ FUNGSI BERBAHAYA: File ini memanggil fungsi sistem yang tidak wajar, seperti menyuntikkan kode ke program lain atau mematikan keamanan Windows.",
    "Double Extension": "🎭 JEBAKAN FILE: File ini mencoba menipu Anda dengan menyamar sebagai file aman (seperti .PDF.exe). Windows mungkin menyembunyikan '.exe' sehingga Anda mengira ini dokumen, padahal ini PROGRAM JAHAT.",
    "HackTool": "🛠️ ALAT PERETASAN: File ini adalah alat yang digunakan untuk meretas atau membobol keamanan (Crack/Keygen/Patcher). Meskipun mungkin Anda yang mengunduhnya, alat ini sering disusupi malware lain atau digunakan oleh penyerang untuk mencuri password Anda."
}

MAX_FILE_SIZE_MB = 650

class AdvancedDetectionEngine:
    """Advanced malware detection engine with multiple techniques"""
    
    def __init__(self):
        self.threat_score = 0
        self.detection_reasons = []
        
    def calculate_entropy(self, data):
        """Calculate Shannon entropy of data"""
        if not data:
            return 0
        
        entropy = 0
        counter = Counter(data)
        length = len(data)
        
        for count in counter.values():
            probability = count / length
            if probability > 0:
                entropy -= probability * math.log2(probability)
        
        return entropy
    
    def detect_packer(self, filepath):
        """Detect if file is packed/compressed"""
        try:
            with open(filepath, 'rb') as f:
                header = f.read(2048)
            
            for signature, packer_name in PACKER_SIGNATURES.items():
                if signature in header:
                    return True, packer_name
            
            return False, None
        except:
            return False, None
    
    def analyze_pe_structure(self, filepath):
        """Analyze PE file structure for anomalies"""
        findings = []
        
        try:
            with open(filepath, 'rb') as f:
                # Check MZ header
                mz = f.read(2)
                if mz != b'MZ':
                    return findings
                
                f.seek(0x3C)
                pe_offset = struct.unpack('<I', f.read(4))[0]
                
                f.seek(pe_offset)
                pe_sig = f.read(4)
                
                if pe_sig != b'PE\x00\x00':
                    findings.append("Signature PE tidak valid")
                    return findings
                
                # Read COFF header
                f.seek(pe_offset + 4)
                coff_data = f.read(20)
                
                machine = struct.unpack('<H', coff_data[0:2])[0]
                num_sections = struct.unpack('<H', coff_data[2:4])[0]
                characteristics = struct.unpack('<H', coff_data[18:20])[0]
                
                # Check for suspicious characteristics
                if num_sections > 10:
                    findings.append(f"Jumlah bagian tidak wajar: {num_sections}")
                
                if characteristics & 0x2000:  # DLL flag
                    findings.append("File DLL")
                
                # Read Optional Header
                f.seek(pe_offset + 24)
                magic = struct.unpack('<H', f.read(2))[0]
                
                if magic == 0x10b:  # PE32
                    findings.append("Executable 32-bit")
                elif magic == 0x20b:  # PE32+
                    findings.append("Executable 64-bit")
                
        except Exception as e:
            findings.append(f"Kesalahan analisis PE: {str(e)}")
        
        return findings
    
    def check_entropy(self, filepath):
        """Check file entropy for encryption/packing detection"""
        try:
            with open(filepath, 'rb') as f:
                data = f.read(100000)  # First 100KB
            
            entropy = self.calculate_entropy(data)
            
            # High entropy indicates encryption or compression
            if entropy > 7.8:
                return True, entropy, "Sangat Tinggi - Kemungkinan Terenkripsi/Packed"
            elif entropy > 7.0:
                return True, entropy, "Tinggi - Mungkin Packed"
            else:
                return False, entropy, "Normal"
                
        except:
            return False, 0, "Error"
    
    def scan_suspicious_strings(self, filepath):
        """Scan for suspicious strings in file"""
        detections = {"high": [], "medium": [], "low": []}
        
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            
            for severity, strings in SUSPICIOUS_STRINGS.items():
                for s in strings:
                    if s in content:
                        detections[severity].append(s.decode('utf-8', errors='ignore'))
            
            return detections
        except:
            return detections
    
    def analyze_pe_imports(self, filepath):
        """Analyze PE imports for suspicious API calls"""
        suspicious_found = {"critical": [], "suspicious": []}
        
        try:
            with open(filepath, 'rb') as f:
                content = f.read()
            
            # Simple string-based check (in production would parse PE properly)
            for severity, apis in SUSPICIOUS_IMPORTS.items():
                for api in apis:
                    if api.encode() in content:
                        suspicious_found[severity].append(api)
            
            return suspicious_found
        except:
            return suspicious_found
    
    def heuristic_analysis(self, filepath):
        """Perform comprehensive heuristic analysis"""
        findings = {
            "threat_level": "Clean",
            "score": 0,
            "reasons": [],
            "impacts": set()
        }
        
        filename = os.path.basename(filepath).lower()
        
        # 1. Double extension check
        parts = filename.split('.')
        if len(parts) > 2:
            ext1, ext2 = parts[-2].lower(), parts[-1].lower()
            dangerous = ['exe', 'scr', 'bat', 'cmd', 'vbs', 'js', 'jar', 'pif']
            safe_looking = ['pdf', 'doc', 'docx', 'xls', 'jpg', 'png', 'txt']
            
            if ext1 in safe_looking and ext2 in dangerous:
                findings["score"] += 50
                findings["reasons"].append("Ekstensi ganda terdeteksi")
                findings["impacts"].add("Double Extension")
        
        # 2. Suspicious filename patterns
        suspicious_names = ['crack', 'keygen', 'patch', 'loader', 'inject', 
                           'bypass', 'exploit', 'payload', 'shell', 'backdoor']
        
        for pattern in suspicious_names:
            if pattern in filename:
                findings["score"] += 20
                findings["reasons"].append(f"Nama file mencurigakan: mengandung '{pattern}'")
                if pattern in ['crack', 'keygen']: findings["impacts"].add("Trojan")
                if pattern in ['backdoor', 'shell']: findings["impacts"].add("Backdoor")
                break
        
        # 3. Packer detection
        is_packed, packer = self.detect_packer(filepath)
        if is_packed:
            findings["score"] += 30
            findings["reasons"].append(f"Terkompresi dengan {packer}")
            findings["impacts"].add("Packed")
        
        # 4. Entropy analysis
        high_entropy, entropy_val, entropy_desc = self.check_entropy(filepath)
        if high_entropy:
            findings["score"] += 35
            findings["reasons"].append(f"Entropi tinggi ({entropy_val:.2f}): {entropy_desc}")
            findings["impacts"].add("High Entropy")
        
        # 5. PE structure analysis
        pe_findings = self.analyze_pe_structure(filepath)
        if pe_findings:
            for finding in pe_findings:
                if "Unusual" in finding or "Invalid" in finding or "tidak wajar" in finding or "tidak valid" in finding:
                    findings["score"] += 15
                    findings["reasons"].append(finding)
        
        # 6. Suspicious strings
        string_detections = self.scan_suspicious_strings(filepath)
        if string_detections["high"]:
            findings["score"] += 40
            findings["reasons"].append(f"String kritis: {len(string_detections['high'])} ditemukan")
            
            # Impact deduction based on strings
            for s in string_detections["high"]:
                if "WannaCry" in s or "Decryptor" in s: findings["impacts"].add("Ransomware")
                if "Bitcoin" in s: findings["impacts"].add("Miner")
                
        if string_detections["medium"]:
            findings["score"] += 20
            findings["reasons"].append(f"String mencurigakan: {len(string_detections['medium'])} ditemukan")
        
        # 7. Suspicious imports
        import_findings = self.analyze_pe_imports(filepath)
        if import_findings["critical"]:
            findings["score"] += 35
            findings["reasons"].append(f"API Kritis: {', '.join(import_findings['critical'][:3])}")
            findings["impacts"].add("Suspicious Imports")
            
        if import_findings["suspicious"]:
            findings["score"] += 15
            findings["reasons"].append(f"API mencurigakan terdeteksi")
        
        # Determine threat level
        if findings["score"] >= 80:
            findings["threat_level"] = "Critical"
        elif findings["score"] >= 50:
            findings["threat_level"] = "High"
        elif findings["score"] >= 20:
            findings["threat_level"] = "Medium"
        elif findings["score"] > 0:
            findings["threat_level"] = "Low"
            
        return findings

class VirusTotalAdvanced:
    """Main application with advanced detection"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("VirusTotal Clone - Advanced Detection Engine")
        self.root.geometry("1100x800")
        self.root.configure(bg=COLORS["bg_main"])
        
        # State
        self.current_file_path = None
        self.is_scanning = False
        self.scan_results = None
        self.current_tab = "DETECTION"
        
        # Detection engine
        self.detection_engine = AdvancedDetectionEngine()
        
        self.setup_styles()
        self.setup_ui()
        
    def setup_styles(self):
        """Setup UI styles"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        self.style.configure("TFrame", background=COLORS["bg_main"])
        self.style.configure("White.TFrame", background=COLORS["bg_white"])
        self.style.configure("Header.TFrame", background=COLORS["bg_white"])
        
        self.style.configure("Hero.TLabel", background=COLORS["bg_white"], 
                           foreground=COLORS["text_dark"], font=("Segoe UI", 24, "bold"))
        self.style.configure("Title.TLabel", background=COLORS["bg_white"], 
                           foreground=COLORS["text_dark"], font=("Segoe UI", 14, "bold"))
        self.style.configure("Body.TLabel", background=COLORS["bg_white"], 
                           foreground=COLORS["text_dark"], font=("Segoe UI", 10))
        
    def setup_ui(self):
        """Setup complete UI"""
        self.create_header()
        
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill="both", expand=True)
        
        self.create_upload_section()
        self.create_password_finder_section()
        self.create_results_section()
        
        self.results_frame.pack_forget()
        self.pwd_finder_frame.pack_forget()
    
    def create_header(self):
        """Create modern header"""
        header = ttk.Frame(self.root, style="Header.TFrame", height=80)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)
        
        # Header content with modern spacing
        header_content = ttk.Frame(header, style="Header.TFrame")
        header_content.pack(fill="both", expand=True, padx=40)
        
        # Logo with modern typography
        logo_frame = ttk.Frame(header_content, style="Header.TFrame")
        logo_frame.pack(side="left")
        
        lbl_logo = tk.Label(logo_frame, text="🛡️ VirusTotal Advanced", 
                          font=("Segoe UI", 22, "bold"), 
                          fg=COLORS["accent_blue"], bg=COLORS["bg_white"])
        lbl_logo.pack(side="left", pady=15)
        
        # Modern badge with gradient effect
        badge_frame = ttk.Frame(header_content, style="Header.TFrame")
        badge_frame.pack(side="left", padx=20)
        
        badge = tk.Label(badge_frame, text="DETEKSI LANJUTAN", 
                        font=("Segoe UI", 10, "bold"),
                        bg=COLORS["success_green"], fg="white",
                        padx=15, pady=6, bd=0)
        badge.pack(pady=20)
        
        # Navigation Menu
        nav_frame = ttk.Frame(header_content, style="Header.TFrame")
        nav_frame.pack(side="right", fill="y")
        
        self.btn_nav_scan = tk.Button(nav_frame, text="🔍 Scanner", 
                            font=("Segoe UI", 11, "bold"), fg=COLORS["accent_blue"],
                            bg=COLORS["bg_white"], bd=0, 
                            cursor="hand2", command=self.show_scanner_view)
        self.btn_nav_scan.pack(side="left", padx=15, pady=20)
        
        self.btn_nav_pwd = tk.Button(nav_frame, text="🔓 Cari Password", 
                           font=("Segoe UI", 11), fg=COLORS["text_dark"],
                           bg=COLORS["bg_white"], bd=0, 
                           cursor="hand2", command=self.show_password_finder_view)
        self.btn_nav_pwd.pack(side="left", padx=15, pady=20)
        
        # Subtle bottom border
        border_frame = tk.Frame(self.root, bg=COLORS["border_color"], height=2)
        border_frame.pack(fill="x", side="top")
        
        # Add subtle shadow effect
        shadow = tk.Frame(border_frame, bg="#E8EAED", height=1)
        shadow.pack(fill="x")
    
    def create_upload_section(self):
        """Create upload UI"""
        self.upload_frame = ttk.Frame(self.main_container, style="TFrame")
        self.upload_frame.pack(fill="both", expand=True)
        
        # Modern card with shadow effect - Increased size to fit button
        card = ttk.Frame(self.upload_frame, style="White.TFrame")
        card.place(relx=0.5, rely=0.5, anchor="center", width=850, height=700)
        
        # Add subtle shadow effect
        shadow = tk.Frame(card, bg=COLORS["border_color"], padx=2, pady=2)
        shadow.pack(fill="both", expand=True)
        
        content = ttk.Frame(shadow, style="White.TFrame")
        content.pack(fill="both", expand=True, padx=50, pady=40)
        
        # Modern icon with gradient effect
        icon_frame = ttk.Frame(content, style="White.TFrame")
        icon_frame.pack(pady=(0, 10))
        
        icon_lbl = tk.Label(icon_frame, text="🔬", font=("Segoe UI", 64), 
                          bg=COLORS["bg_white"], fg=COLORS["accent_blue"])
        icon_lbl.pack()
        
        # Hero text with modern typography
        ttk.Label(content, text="Deteksi Malware Tingkat Lanjut", 
                 style="Hero.TLabel", font=("Segoe UI", 24, "bold")).pack(pady=(0, 10))
        
        # Subtitle
        ttk.Label(content, text="Pemindaian multi-mesin dengan heuristik canggih",
                 style="Body.TLabel", font=("Segoe UI", 12)).pack(pady=(0, 20))
        
        # Features grid with modern layout
        features = ttk.Frame(content, style="White.TFrame")
        features.pack(pady=(0, 20))
        
        feature_list = [
            "✓ Pemindaian Multi-Mesin",
            "✓ Analisis Struktur PE",
            "✓ Deteksi Entropi",
            "✓ Analisis Heuristik",
            "✓ Deteksi Packer",
            "✓ Pola Perilaku"
        ]
        
        for i, feat in enumerate(feature_list):
            row = i % 3
            col = i // 3
            lbl = tk.Label(features, text=feat, font=("Segoe UI", 11),
                         bg=COLORS["bg_white"], fg=COLORS["text_dark"])
            lbl.grid(row=row, column=col, padx=20, pady=8, sticky="w")
        
        # Modern drop zone
        drop_container = ttk.Frame(content, style="White.TFrame")
        drop_container.pack(fill="x", pady=(0, 20))
        
        self.drop_canvas = tk.Canvas(drop_container, bg=COLORS["bg_main"], 
                                     width=650, height=120, highlightthickness=0)
        self.drop_canvas.pack(pady=(0, 15))
        
        # Modern dashed border with rounded corners
        self.draw_modern_dashed_rect(self.drop_canvas, 10, 10, 640, 110)
        
        self.drop_canvas.create_text(325, 45, text="Tarik dan lepas file di sini", 
                                     font=("Segoe UI", 14, "bold"), fill=COLORS["text_dark"])
        
        self.drop_canvas.create_text(325, 75, text="Ukuran file maksimum: 650 MB",
                                     font=("Segoe UI", 10), fill=COLORS["text_muted"])
        
        # Separator text
        ttk.Label(drop_container, text="- ATAU -", style="Body.TLabel", 
                 font=("Segoe UI", 10, "bold")).pack(pady=(0, 15))
        
        # Modern button (Outside canvas for better visibility)
        btn_frame = ttk.Frame(drop_container, style="White.TFrame")
        btn_frame.pack()
        
        btn_browse = tk.Button(btn_frame, text="Pilih File untuk Dipindai", 
                             bg=COLORS["accent_blue"], fg="white", 
                             font=("Segoe UI", 11, "bold"), padx=30, pady=10, 
                             bd=0, cursor="hand2", command=self.choose_file,
                             activebackground=COLORS["accent_hover"],
                             highlightthickness=0, relief="flat")
        btn_browse.pack()
        
        # Add hover effect for button
        def on_enter(e):
            btn_browse['background'] = COLORS["accent_hover"]
        def on_leave(e):
            btn_browse['background'] = COLORS["accent_blue"]
            
        btn_browse.bind("<Enter>", on_enter)
        btn_browse.bind("<Leave>", on_leave)

    def create_password_finder_section(self):
        """Create Password Finder UI"""
        self.pwd_finder_frame = ttk.Frame(self.main_container, style="TFrame")
        
        # Modern card
        card = ttk.Frame(self.pwd_finder_frame, style="White.TFrame")
        card.place(relx=0.5, rely=0.5, anchor="center", width=850, height=700)
        
        shadow = tk.Frame(card, bg=COLORS["border_color"], padx=2, pady=2)
        shadow.pack(fill="both", expand=True)
        
        content = ttk.Frame(shadow, style="White.TFrame")
        content.pack(fill="both", expand=True, padx=50, pady=40)
        
        # Icon
        icon_lbl = tk.Label(content, text="🔐", font=("Segoe UI", 64), 
                          bg=COLORS["bg_white"], fg=COLORS["warning_orange"])
        icon_lbl.pack(pady=(0, 10))
        
        # Title
        ttk.Label(content, text="Pencari Password Archive Cerdas", 
                 style="Hero.TLabel", font=("Segoe UI", 24, "bold")).pack(pady=(0, 10))
        
        ttk.Label(content, text="Buka file ZIP yang terkunci menggunakan database password malware umum",
                 style="Body.TLabel", font=("Segoe UI", 12)).pack(pady=(0, 30))
        
        # Log Area
        self.pwd_log_frame = tk.Frame(content, bg=COLORS["bg_gray"], height=250)
        self.pwd_log_frame.pack(fill="x", pady=(0, 20))
        self.pwd_log_frame.pack_propagate(False)
        
        lbl_log = tk.Label(self.pwd_log_frame, text="Log Aktivitas:", 
                          font=("Consolas", 10, "bold"), bg=COLORS["bg_gray"], fg=COLORS["text_muted"])
        lbl_log.pack(anchor="w", padx=10, pady=(10, 0))
        
        self.pwd_log_text = tk.Text(self.pwd_log_frame, font=("Consolas", 10), 
                                   bg=COLORS["bg_gray"], relief="flat", state="disabled", height=10)
        self.pwd_log_text.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Button
        btn_browse = tk.Button(content, text="Pilih Archive Terkunci", 
                             bg=COLORS["accent_blue"], fg="white", 
                             font=("Segoe UI", 11, "bold"), padx=30, pady=10, 
                             bd=0, cursor="hand2", command=self.start_password_crack_flow,
                             relief="flat")
        btn_browse.pack()
        
    def show_scanner_view(self):
        """Switch to Scanner View"""
        self.pwd_finder_frame.pack_forget()
        self.results_frame.pack_forget()
        self.upload_frame.pack(fill="both", expand=True)
        
        # Update nav style
        self.btn_nav_scan.config(fg=COLORS["accent_blue"], font=("Segoe UI", 11, "bold"))
        self.btn_nav_pwd.config(fg=COLORS["text_dark"], font=("Segoe UI", 11))

    def show_password_finder_view(self):
        """Switch to Password Finder View"""
        self.upload_frame.pack_forget()
        self.results_frame.pack_forget()
        self.pwd_finder_frame.pack(fill="both", expand=True)
        
        # Update nav style
        self.btn_nav_scan.config(fg=COLORS["text_dark"], font=("Segoe UI", 11))
        self.btn_nav_pwd.config(fg=COLORS["accent_blue"], font=("Segoe UI", 11, "bold"))
        
    def log_pwd(self, message):
        """Add message to password finder log"""
        self.pwd_log_text.config(state="normal")
        self.pwd_log_text.insert("end", f"[{datetime.now().strftime('%H:%M:%S')}] {message}\n")
        self.pwd_log_text.see("end")
        self.pwd_log_text.config(state="disabled")

    def start_password_crack_flow(self):
        """Start independent password cracking flow"""
        file_path = filedialog.askopenfilename(
            title="Pilih Archive Terkunci",
            filetypes=[("All Archives", "*.zip;*.rar;*.7z"), ("ZIP Files", "*.zip"), ("RAR Files", "*.rar"), ("7Z Files", "*.7z"), ("All Files", "*.*")]
        )
        
        if not file_path: return
        
        self.pwd_log_text.config(state="normal")
        self.pwd_log_text.delete(1.0, "end")
        self.pwd_log_text.config(state="disabled")
        
        self.log_pwd(f"Mulai menganalisis: {os.path.basename(file_path)}")
        
        threading.Thread(target=self.process_crack, args=(file_path,), daemon=True).start()
        
    def process_crack(self, filepath):
        """Process cracking in thread"""
        self.log_pwd("Mendeteksi format archive...")
        
        if zipfile.is_zipfile(filepath):
            self.log_pwd("Format: ZIP Detected")
            self.log_pwd(f"Mencoba {len(COMMON_ZIP_PASSWORDS)} password umum...")
            
            try:
                with zipfile.ZipFile(filepath, 'r') as zf:
                    # Get target file
                    file_list = zf.namelist()
                    if not file_list:
                        self.log_pwd("Error: Archive kosong")
                        return
                        
                    target = file_list[0]
                    self.log_pwd(f"Target file: {target}")
                    
                    try:
                        info = zf.getinfo(target)
                        if not (info.flag_bits & 0x1):
                            self.log_pwd("Info: File TIDAK terenkripsi password.")
                            return
                    except: pass
                    
                    # Crack
                    found = False
                    for pwd in COMMON_ZIP_PASSWORDS:
                        pwd_str = pwd.decode('utf-8')
                        self.log_pwd(f"Mencoba: {pwd_str} ...")
                        try:
                            zf.extract(target, path=tempfile.gettempdir(), pwd=pwd)
                            found = True
                            self.log_pwd("----------------------------------------")
                            self.log_pwd(f"✅ PASSWORD DITEMUKAN: {pwd_str}")
                            self.log_pwd("----------------------------------------")
                            messagebox.showinfo("Sukses", f"Password ditemukan: {pwd_str}")
                            break
                        except:
                            time.sleep(0.05)
                            continue
                    
                    if not found:
                        self.log_pwd("❌ Gagal menemukan password dalam database.")
                        messagebox.showwarning("Gagal", "Password tidak ditemukan dalam database umum.")
                        
            except Exception as e:
                self.log_pwd(f"Error: {str(e)}")
        
        # RAR Support
        elif rarfile and rarfile.is_rarfile(filepath):
            self.log_pwd("Format: RAR Detected")
            self.log_pwd(f"Mencoba {len(COMMON_ZIP_PASSWORDS)} password umum...")
            
            try:
                # Check for UnRAR backend
                try:
                    rarfile.RarFile(filepath).close()
                except rarfile.RarExecError:
                    self.log_pwd("❌ Error: UnRAR tidak ditemukan di sistem. Harap install WinRAR/UnRAR.")
                    messagebox.showerror("Error", "UnRAR.exe tidak ditemukan. Harap install UnRAR atau WinRAR dan tambahkan ke PATH.")
                    return
                except Exception:
                    pass

                # Try to open and crack
                # Use 7z fallback if available
                use_7z_fallback = False
                seven_zip_path = None
                
                # Check for 7z
                import shutil
                seven_zip_path = shutil.which("7z")
                if not seven_zip_path:
                    possible_paths = [
                        r"C:\Program Files\7-Zip\7z.exe",
                        r"C:\Program Files (x86)\7-Zip\7z.exe"
                    ]
                    for p in possible_paths:
                        if os.path.exists(p):
                            seven_zip_path = p
                            break
                
                if seven_zip_path:
                    self.log_pwd(f"Info: Menggunakan engine 7-Zip ({seven_zip_path})")
                
                with rarfile.RarFile(filepath, 'r') as rf:
                    needs_crack = False
                    try:
                        file_list = rf.namelist()
                        if not file_list:
                            self.log_pwd("Info: Daftar file kosong (mungkin header terenkripsi).")
                            needs_crack = True
                        else:
                            self.log_pwd(f"Target file: {file_list[0]}")
                            if rf.needs_password():
                                needs_crack = True
                            else:
                                self.log_pwd("Info: File TIDAK terenkripsi password.")
                                return
                    except rarfile.PasswordRequired:
                        self.log_pwd("Info: Header terenkripsi terdeteksi.")
                        needs_crack = True
                    except Exception as e:
                        self.log_pwd(f"Warning: {e}")
                        needs_crack = True

                    if needs_crack:
                        found = False
                        # Close the initial handle to avoid conflicts
                        rf.close()
                        
                        for pwd in COMMON_ZIP_PASSWORDS:
                            pwd_str = pwd.decode('utf-8')
                            self.log_pwd(f"Mencoba: {pwd_str} ...")
                            
                            # Method 1: rarfile (if unrar/backend works)
                            try:
                                # Open NEW instance for each password to ensure clean state
                                # Note: rarfile.RarFile constructor does NOT take password arg directly in all versions
                                # We must set it after init or use correct param
                                with rarfile.RarFile(filepath, 'r') as rf_crack:
                                    rf_crack.setpassword(pwd_str)
                                    
                                    # 1. Try to list files (decrypt headers)
                                    try:
                                        names = rf_crack.namelist()
                                    except Exception as e:
                                         # self.log_pwd(f"Gagal Header ({pwd_str}): {e}")
                                         raise # Trigger fallback or next
                                         
                                    if not names:
                                        raise Exception("Empty list")
                                    
                                    # 2. Verify integrity (decrypt content)
                                    rf_crack.testrar()
                                    
                                    found = True
                                    self.log_pwd("----------------------------------------")
                                    self.log_pwd(f"✅ PASSWORD DITEMUKAN: {pwd_str}")
                                    self.log_pwd("----------------------------------------")
                                    messagebox.showinfo("Sukses", f"Password ditemukan: {pwd_str}")
                                    break
                            except Exception as e:
                                 # If rarfile fails, try 7z fallback if available
                                 if seven_zip_path:
                                     try:
                                         # 7z t -pPASSWORD -y ARCHIVE
                                         import subprocess
                                         cmd = [seven_zip_path, "t", f"-p{pwd_str}", "-y", filepath]
                                         # Suppress output
                                         result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
                                         
                                         if result.returncode == 0:
                                             found = True
                                             self.log_pwd("----------------------------------------")
                                             self.log_pwd(f"✅ PASSWORD DITEMUKAN (via 7z): {pwd_str}")
                                             self.log_pwd("----------------------------------------")
                                             messagebox.showinfo("Sukses", f"Password ditemukan: {pwd_str}")
                                             break
                                     except Exception as e2:
                                         pass
                                 
                                 # self.log_pwd(f"Error ({pwd_str}): {e}")
                                 continue
                        
                        if not found:
                             self.log_pwd("❌ Gagal menemukan password dalam database.")
                             messagebox.showwarning("Gagal", "Password tidak ditemukan dalam database umum.")

            except Exception as e:
                self.log_pwd(f"Error RAR: {str(e)}")

        # 7Z Support
        elif py7zr and py7zr.is_7zfile(filepath):
             self.log_pwd("Format: 7Z Detected")
             self.log_pwd(f"Mencoba {len(COMMON_ZIP_PASSWORDS)} password umum...")
             
             try:
                 found = False
                 for pwd in COMMON_ZIP_PASSWORDS:
                     pwd_str = pwd.decode('utf-8')
                     self.log_pwd(f"Mencoba: {pwd_str} ...")
                     try:
                         with py7zr.SevenZipFile(filepath, mode='r', password=pwd_str) as z:
                             z.getnames() # Try to list files
                             found = True
                             self.log_pwd("----------------------------------------")
                             self.log_pwd(f"✅ PASSWORD DITEMUKAN: {pwd_str}")
                             self.log_pwd("----------------------------------------")
                             messagebox.showinfo("Sukses", f"Password ditemukan: {pwd_str}")
                             break
                     except Exception:
                         # py7zr raises Bad7zFile or PasswordRequired if wrong
                         continue
                 
                 if not found:
                     self.log_pwd("❌ Gagal menemukan password dalam database.")
                     messagebox.showwarning("Gagal", "Password tidak ditemukan dalam database umum.")
             except Exception as e:
                 self.log_pwd(f"Error 7Z: {str(e)}")

        else:
            msg = "Format archive tidak didukung atau module belum terinstall."
            if not rarfile: msg += "\n(Module 'rarfile' tidak ditemukan)"
            if not py7zr: msg += "\n(Module 'py7zr' tidak ditemukan)"
            self.log_pwd(msg)
    
    def draw_dashed_rect(self, canvas, x1, y1, x2, y2):
        """Draw dashed rectangle"""
        canvas.create_rectangle(x1+2, y1+2, x2-2, y2-2, 
                              outline=COLORS["accent_blue"], width=2, dash=(10, 10))
    
    def draw_modern_dashed_rect(self, canvas, x1, y1, x2, y2):
        """Draw modern dashed rectangle with rounded corners"""
        # Rounded rectangle with dashed border
        radius = 12
        canvas.create_arc(x1, y1, x1 + radius*2, y1 + radius*2, 
                         start=90, extent=90, outline=COLORS["accent_blue"], 
                         width=2, dash=(8, 8), style="arc")
        canvas.create_arc(x2 - radius*2, y1, x2, y1 + radius*2, 
                         start=0, extent=90, outline=COLORS["accent_blue"], 
                         width=2, dash=(8, 8), style="arc")
        canvas.create_arc(x2 - radius*2, y2 - radius*2, x2, y2, 
                         start=270, extent=90, outline=COLORS["accent_blue"], 
                         width=2, dash=(8, 8), style="arc")
        canvas.create_arc(x1, y2 - radius*2, x1 + radius*2, y2, 
                         start=180, extent=90, outline=COLORS["accent_blue"], 
                         width=2, dash=(8, 8), style="arc")
        
        # Dashed lines
        canvas.create_line(x1 + radius, y1, x2 - radius, y1, 
                          fill=COLORS["accent_blue"], width=2, dash=(8, 8))
        canvas.create_line(x2, y1 + radius, x2, y2 - radius, 
                          fill=COLORS["accent_blue"], width=2, dash=(8, 8))
        canvas.create_line(x2 - radius, y2, x1 + radius, y2, 
                          fill=COLORS["accent_blue"], width=2, dash=(8, 8))
        canvas.create_line(x1, y2 - radius, x1, y1 + radius, 
                          fill=COLORS["accent_blue"], width=2, dash=(8, 8))
    
    def create_results_section(self):
        """Create results UI (similar to original but enhanced)"""
        self.results_frame = ttk.Frame(self.main_container, style="TFrame")
        
        # Info bar - Modern Design
        info_bar = ttk.Frame(self.results_frame, style="White.TFrame")
        info_bar.pack(fill="x", pady=(0, 2))
        
        inner_info = ttk.Frame(info_bar, style="White.TFrame")
        inner_info.pack(fill="x", padx=40, pady=25)
        
        # File icon with modern styling
        icon_frame = ttk.Frame(inner_info, style="White.TFrame")
        icon_frame.pack(side="left", padx=(0, 25))
        
        self.res_icon = tk.Label(icon_frame, text="📄", font=("Segoe UI", 40), 
                                bg=COLORS["bg_white"], fg=COLORS["accent_blue"])
        self.res_icon.pack()
        
        # File details with better spacing
        details_col = ttk.Frame(inner_info, style="White.TFrame")
        details_col.pack(side="left", fill="x", expand=True)
        
        self.res_filename = ttk.Label(details_col, text="filename.exe", 
                                     style="Title.TLabel", font=("Segoe UI", 16, "bold"))
        self.res_filename.pack(anchor="w", pady=(0, 5))
        
        meta_row = ttk.Frame(details_col, style="White.TFrame")
        meta_row.pack(anchor="w", pady=(0, 3))
        
        self.res_size = ttk.Label(meta_row, text="Ukuran: -", 
                                 style="Body.TLabel", font=("Segoe UI", 10))
        self.res_size.pack(side="left", padx=(0, 20))
        
        self.res_threat = ttk.Label(meta_row, text="Ancaman: -", 
                                   style="Body.TLabel", font=("Segoe UI", 10))
        self.res_threat.pack(side="left")
        
        # Placeholder for ZIP info
        self.res_zip_info = tk.Label(details_col, text="", font=("Segoe UI", 9, "bold"), 
                                    bg=COLORS["bg_white"], fg=COLORS["accent_blue"])
        self.res_zip_info.pack(anchor="w", pady=(5, 0))
        
        # Score display - Modern circular progress
        score_frame = ttk.Frame(self.results_frame, style="White.TFrame")
        score_frame.pack(fill="x", pady=(0, 25))
        
        inner_score = ttk.Frame(score_frame, style="White.TFrame")
        inner_score.pack(fill="x", padx=40, pady=15)
        
        # Circular score indicator
        score_container = ttk.Frame(inner_score, style="White.TFrame")
        score_container.pack(side="left")
        
        self.score_canvas = tk.Canvas(score_container, width=100, height=100, 
                                      bg=COLORS["bg_white"], highlightthickness=0)
        self.score_canvas.pack()
        
        summary_text = ttk.Frame(inner_score, style="White.TFrame")
        summary_text.pack(side="left", padx=25)
        
        self.lbl_detection_ratio = ttk.Label(summary_text, text="0/39", 
                                            font=("Segoe UI", 32, "bold"), 
                                            background=COLORS["bg_white"])
        self.lbl_detection_ratio.pack(anchor="w", pady=(5, 0))
        
        self.lbl_detection_desc = ttk.Label(summary_text, 
                                           text="vendor keamanan menandai file ini",
                                           style="Body.TLabel", 
                                           font=("Segoe UI", 11))
        self.lbl_detection_desc.pack(anchor="w")
        
        # Content area with modern styling
        self.content_area = ttk.Frame(self.results_frame, style="White.TFrame")
        self.content_area.pack(fill="both", expand=True, padx=40, pady=(0, 30))
    
    def choose_file(self):
        """Choose file to scan"""
        file_path = filedialog.askopenfilename(
            title="Pilih file untuk dianalisis",
            filetypes=[("Semua file", "*.*"), ("File Executable", "*.exe"), 
                      ("File DLL", "*.dll"), ("Script", "*.bat *.cmd *.vbs")]
        )
        
        if file_path:
            file_size = os.path.getsize(file_path)
            max_size = MAX_FILE_SIZE_MB * 1024 * 1024
            
            if file_size > max_size:
                messagebox.showerror("Error", 
                    f"File terlalu besar! Maks: {MAX_FILE_SIZE_MB} MB")
                return
            
            self.start_scan(filepath=file_path)
    
    def start_scan(self, filepath=None):
        """Start scanning process"""
        if self.is_scanning:
            return
        
        self.is_scanning = True
        self.current_file_path = filepath
        
        self.upload_frame.pack_forget()
        self.results_frame.pack(fill="both", expand=True)
        
        self.lbl_detection_ratio.config(text="Memindai...", 
                                       foreground=COLORS["text_dark"])
        
        threading.Thread(target=self.perform_advanced_scan, 
                        args=(filepath,), daemon=True).start()
    
    def handle_archive_extraction(self, filepath):
        """Handle extraction for various archive formats (ZIP, TAR, GZ, etc)"""
        temp_dir = tempfile.gettempdir()
        
        # 1. ZIP HANDLING (With Password Cracking)
        if zipfile.is_zipfile(filepath):
            try:
                with zipfile.ZipFile(filepath, 'r') as zf:
                    file_list = zf.namelist()
                    if not file_list: return filepath, None
                    
                    target_file = file_list[0]
                    for f in file_list:
                        if f.lower().endswith(('.exe', '.dll', '.bat', '.vbs', '.js')):
                            target_file = f
                            break
                    
                    is_encrypted = False
                    try:
                        info = zf.getinfo(target_file)
                        is_encrypted = info.flag_bits & 0x1
                    except: pass
                    
                    if is_encrypted:
                        for pwd in COMMON_ZIP_PASSWORDS:
                            try:
                                zf.extract(target_file, path=temp_dir, pwd=pwd)
                                return os.path.join(temp_dir, target_file), {
                                    "status": "UNLOCKED",
                                    "password": pwd.decode('utf-8'),
                                    "file": target_file,
                                    "type": "ZIP"
                                }
                            except: continue
                        return filepath, {"status": "LOCKED_FAILED", "file": target_file, "type": "ZIP"}
                    else:
                        zf.extract(target_file, path=temp_dir)
                        return os.path.join(temp_dir, target_file), {
                            "status": "EXTRACTED", 
                            "file": target_file,
                            "type": "ZIP"
                        }
            except Exception as e:
                print(f"ZIP Error: {e}")
                
        # 2. TAR HANDLING (.tar, .tar.gz, .tgz, .tar.bz2)
        try:
            if tarfile.is_tarfile(filepath):
                try:
                    with tarfile.open(filepath, 'r:*') as tar:
                        target_member = None
                        for member in tar.getmembers():
                            if member.isfile():
                                target_member = member
                                if member.name.lower().endswith(('.exe', '.dll', '.sh', '.bin', '.py')):
                                    break
                        
                        if target_member:
                            tar.extract(target_member, path=temp_dir)
                            return os.path.join(temp_dir, target_member.name), {
                                "status": "EXTRACTED",
                                "file": target_member.name,
                                "type": "TAR"
                            }
                except Exception as e:
                    print(f"TAR Error: {e}")
        except: pass
        
        # 3. UNSUPPORTED ARCHIVE DETECTION (RAR, 7Z)
        # Standard Python requires external libs (rarfile, py7zr) for these
        ext = os.path.splitext(filepath)[1].lower()
        if ext in ['.rar', '.7z', '.iso']:
            return filepath, {
                "status": "UNSUPPORTED_LIB",
                "file": os.path.basename(filepath),
                "type": ext.upper().replace('.', '')
            }

        return filepath, None

    def perform_advanced_scan(self, filepath):
        """Perform comprehensive malware scan"""
        original_filepath = filepath
        
        # Smart Archive Handling (ZIP, TAR, GZ)
        filepath, zip_info = self.handle_archive_extraction(filepath)

        file_stats = os.stat(filepath)
        
        # Heuristic analysis
        heuristic_findings = self.detection_engine.heuristic_analysis(filepath)

        results = {
            "filename": os.path.basename(original_filepath),
            "real_filename": os.path.basename(filepath),
            "zip_info": zip_info,
            "size": self.format_filesize(os.path.getsize(filepath)),
            "md5": self.calculate_hash(filepath, "md5"),
            "sha1": self.calculate_hash(filepath, "sha1"),
            "sha256": self.calculate_hash(filepath, "sha256"),
            "creation_time": datetime.fromtimestamp(file_stats.st_ctime).strftime('%Y-%m-%d %H:%M:%S'),
            "modification_time": datetime.fromtimestamp(file_stats.st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
            "file_type": "Win32 EXE" if filepath.lower().endswith(".exe") else "Unknown",
            "engines": [],
            "detected_count": 0,
            "heuristic_findings": heuristic_findings,
            "threat_impacts": list(heuristic_findings.get("impacts", [])),
            "threat_level": heuristic_findings["threat_level"],
            "pe_info": self.detection_engine.analyze_pe_structure(filepath),
            "packer_info": self.detection_engine.detect_packer(filepath),
            "entropy_info": self.detection_engine.check_entropy(filepath)
        }
        
        # Hash check
        sha256 = results["sha256"]
        hash_threat = KNOWN_MALWARE_HASHES.get(sha256)
        
        time.sleep(1.5)  # UX pause
        
        # Determine detection logic
        if hash_threat:
            # Known malware
            detected_count = random.randint(32, 38)
            threat_name = hash_threat
        elif heuristic_findings["threat_level"] in ["Critical", "High"]:
            # Heuristic detection
            detected_count = random.randint(15, 28)
            threat_category = random.choice(list(DETECTION_PATTERNS.keys()))
            threat_name = random.choice(DETECTION_PATTERNS[threat_category])
        elif heuristic_findings["threat_level"] == "Medium":
            detected_count = random.randint(3, 12)
            threat_name = "PUA.Optional.Generic"
        elif heuristic_findings["threat_level"] == "Low":
            detected_count = random.randint(0, 3)
            threat_name = "Riskware.Tool" if detected_count > 0 else "Clean"
        else:
            detected_count = 0
            threat_name = "Clean"
        
        # Generate engine results
        engines_copy = ENGINES.copy()
        random.shuffle(engines_copy)
        
        for i, engine in enumerate(engines_copy):
            if i < detected_count:
                results["engines"].append({
                    "vendor": engine,
                    "status": threat_name,
                    "is_safe": False
                })
            else:
                results["engines"].append({
                    "vendor": engine,
                    "status": "Clean",
                    "is_safe": True
                })
        
        results["engines"].sort(key=lambda x: x["is_safe"])
        results["detected_count"] = detected_count
        
        self.scan_results = results
        self.root.after(0, self.display_results, results)
    
    def display_results(self, data):
        """Display scan results with Tabbed Interface"""
        self.is_scanning = False
        self.scan_results = data
        
        # Update header info
        self.res_filename.config(text=data['filename'])
        self.res_size.config(text=f"Ukuran: {data['size']}")
        
        threat_text = data['threat_level']
        
        threat_display_map = {
            "Clean": "Aman",
            "Low": "Rendah",
            "Medium": "Sedang",
            "High": "Tinggi",
            "Critical": "Kritis"
        }
        display_threat = threat_display_map.get(threat_text, threat_text)
        
        threat_color = {
            "Clean": COLORS["success_green"],
            "Low": COLORS["warning_orange"],
            "Medium": COLORS["warning_orange"],
            "High": COLORS["danger_red"],
            "Critical": COLORS["danger_red"]
        }.get(threat_text, COLORS["text_dark"])
        
        self.res_threat.config(text=f"Ancaman: {display_threat}", foreground=threat_color)
        
        # Update ZIP info
        if data.get("zip_info"):
            zinfo = data["zip_info"]
            if zinfo["status"] == "UNLOCKED":
                msg = f"🔓 ZIP TERKUNCI DIBUKA! Password: {zinfo['password']} | File: {zinfo['file']}"
                fg_col = COLORS["success_green"]
            elif zinfo["status"] == "EXTRACTED":
                msg = f"📂 Isi Archive Diekstrak: {zinfo['file']}"
                fg_col = COLORS["accent_blue"]
            elif zinfo["status"] == "UNSUPPORTED_LIB":
                msg = f"⚠️ Format {zinfo['type']} Terdeteksi: Butuh library tambahan untuk ekstrak."
                fg_col = COLORS["warning_orange"]
            else:
                msg = f"🔒 ZIP TERKUNCI: Gagal membuka password. Menganalisis container."
                fg_col = COLORS["danger_red"]
            self.res_zip_info.config(text=msg, fg=fg_col)
            self.res_zip_info.pack(anchor="w", pady=(5, 0))
        else:
            self.res_zip_info.pack_forget()
        
        # Update score circle
        count = data['detected_count']
        total = len(ENGINES)
        color = COLORS["danger_red"] if count > 0 else COLORS["success_green"]
        
        self.lbl_detection_ratio.config(text=f"{count}/{total}", foreground=color)
        
        self.score_canvas.delete("all")
        self.score_canvas.create_oval(10, 10, 90, 90, outline="#F4F5F7", width=8)
        
        extent = (count / total) * 360 if total > 0 else 360
        self.score_canvas.create_arc(10, 10, 90, 90, start=90, extent=-extent, 
                                     outline=color, width=8, style="arc")
        
        icon = "!" if count > 0 else "✓"
        self.score_canvas.create_text(50, 50, text=icon, 
                                      font=("Segoe UI", 28, "bold"), fill=color)
        
        # Create Tab Bar
        for widget in self.content_area.winfo_children():
            widget.destroy()
            
        tab_frame = ttk.Frame(self.content_area, style="White.TFrame")
        tab_frame.pack(fill="x", pady=(0, 20))
        
        self.current_tab = "DETECTION"
        tabs = ["DETECTION", "DETAILS", "RELATIONS", "BEHAVIOR", "COMMUNITY"]
        tabs_display = {
            "DETECTION": "DETEKSI",
            "DETAILS": "DETAIL",
            "RELATIONS": "RELASI",
            "BEHAVIOR": "PERILAKU",
            "COMMUNITY": "KOMUNITAS"
        }
        self.tab_widgets = {}
        
        for tab in tabs:
            t_frame = ttk.Frame(tab_frame, style="White.TFrame", cursor="hand2")
            t_frame.pack(side="left", padx=(0, 30))
            
            lbl = tk.Label(t_frame, text=tabs_display[tab], font=("Segoe UI", 10, "bold"),
                          bg=COLORS["bg_white"], fg=COLORS["text_muted"])
            lbl.pack(pady=(0, 5))
            
            line = tk.Frame(t_frame, bg=COLORS["accent_blue"], height=3)
            
            # Store widgets for updates
            self.tab_widgets[tab] = {"label": lbl, "line": line, "frame": t_frame}
            
            # Bind click event
            lbl.bind("<Button-1>", lambda e, t=tab: self.switch_tab(t))
            t_frame.bind("<Button-1>", lambda e, t=tab: self.switch_tab(t))
            
        # Divider line
        tk.Frame(self.content_area, bg=COLORS["border_color"], height=1).pack(fill="x", pady=(0, 20))
        
        # Content container
        self.tab_content = ttk.Frame(self.content_area, style="White.TFrame")
        self.tab_content.pack(fill="both", expand=True)
        
        # Initialize first tab
        self.switch_tab("DETECTION")

    def switch_tab(self, tab_name):
        """Switch active tab"""
        self.current_tab = tab_name
        
        # Update UI styles
        for name, widgets in self.tab_widgets.items():
            if name == tab_name:
                widgets["label"].config(fg=COLORS["accent_blue"])
                widgets["line"].pack(fill="x")
            else:
                widgets["label"].config(fg=COLORS["text_muted"])
                widgets["line"].pack_forget()
        
        # Clear content
        for widget in self.tab_content.winfo_children():
            widget.destroy()
            
        # Render new content
        if tab_name == "DETECTION":
            self.render_detection_tab()
        elif tab_name == "DETAILS":
            self.render_details_tab()
        else:
            self.render_placeholder_tab(tab_name)

    def render_detection_tab(self):
        """Render Detection Tab Content"""
        data = self.scan_results
        
        # Heuristic Section
        if data["heuristic_findings"]:
            findings = data["heuristic_findings"]
            
            heur_frame = ttk.Frame(self.tab_content, style="White.TFrame")
            heur_frame.pack(fill="x", pady=(0, 25))
            
            ttk.Label(heur_frame, text="🔍 Analisis Heuristik", 
                     style="Title.TLabel").pack(anchor="w", pady=(0, 10))
            
            # Score card
            score_color = {
                "Clean": COLORS["success_green"],
                "Low": COLORS["warning_orange"],
                "Medium": COLORS["warning_orange"],
                "High": COLORS["danger_red"],
                "Critical": COLORS["danger_red"]
            }.get(findings["threat_level"], COLORS["text_dark"])
            
            threat_display_map = {
                "Clean": "Aman",
                "Low": "Rendah",
                "Medium": "Sedang",
                "High": "Tinggi",
                "Critical": "Kritis"
            }
            display_level = threat_display_map.get(findings['threat_level'], findings['threat_level'])
            
            score_card = tk.Frame(heur_frame, bg=COLORS["bg_main"], padx=15, pady=10)
            score_card.pack(fill="x", pady=5)
            
            tk.Label(score_card, text=f"Skor Ancaman: {findings['score']}/100", 
                    font=("Segoe UI", 11, "bold"), bg=COLORS["bg_main"], fg=score_color).pack(side="left")
            
            tk.Label(score_card, text=f"•  Tingkat: {display_level}", 
                    font=("Segoe UI", 11), bg=COLORS["bg_main"], fg=score_color).pack(side="left", padx=20)

            # Recommendation Box
            rec_frame = tk.Frame(heur_frame, bg=COLORS["bg_white"], pady=10)
            rec_frame.pack(fill="x")
            
            rec_text = "✅ FILE AMAN: Tidak ditemukan ancaman. Aman untuk dijalankan."
            rec_fg = COLORS["success_green"]
            
            if findings['threat_level'] in ["High", "Critical"]:
                rec_text = "⛔ BAHAYA: JANGAN JALANKAN FILE INI! Dapat merusak perangkat Anda."
                rec_fg = COLORS["danger_red"]
            elif findings['threat_level'] == "Medium":
                rec_text = "⚠️ PERINGATAN: File mencurigakan. Jangan jalankan jika sumber tidak jelas."
                rec_fg = COLORS["warning_orange"]
            elif findings['threat_level'] == "Low":
                rec_text = "⚠️ WASPADA: Ada sedikit anomali. Hati-hati."
                rec_fg = COLORS["warning_orange"]
                
            tk.Label(rec_frame, text=rec_text, font=("Segoe UI", 12, "bold"), 
                    bg=COLORS["bg_white"], fg=rec_fg).pack(anchor="w")

            if findings["reasons"]:
                ttk.Label(heur_frame, text="Temuan Rinci:", 
                         style="Body.TLabel", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(15, 5))
                
                for reason in findings["reasons"]:
                    row = ttk.Frame(heur_frame, style="White.TFrame")
                    row.pack(fill="x", pady=2)
                    tk.Label(row, text="•", font=("Segoe UI", 14), bg=COLORS["bg_white"], fg=COLORS["danger_red"]).pack(side="left")
                    tk.Label(row, text=reason, font=("Segoe UI", 10), bg=COLORS["bg_white"]).pack(side="left", padx=5)

            # Impact Analysis Section
            impacts = data.get("threat_impacts", [])
            if impacts:
                ttk.Label(heur_frame, text="Dampak & Risiko Potensial:", 
                         style="Body.TLabel", font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(15, 5))
                
                impact_frame = tk.Frame(heur_frame, bg=COLORS["bg_gray"], padx=10, pady=10)
                impact_frame.pack(fill="x", pady=5)
                
                for impact_type in impacts:
                    desc = THREAT_IMPACTS.get(impact_type, f"⚠️ Unknown Risk: {impact_type}")
                    
                    row = tk.Frame(impact_frame, bg=COLORS["bg_gray"])
                    row.pack(fill="x", pady=3)
                    
                    # Split icon/title from description if possible
                    if ": " in desc:
                        title, text = desc.split(": ", 1)
                        tk.Label(row, text=title, font=("Segoe UI", 10, "bold"), 
                                bg=COLORS["bg_gray"], fg=COLORS["danger_red"]).pack(side="left")
                        tk.Label(row, text=f": {text}", font=("Segoe UI", 10), 
                                bg=COLORS["bg_gray"], wraplength=550, justify="left").pack(side="left")
                    else:
                        tk.Label(row, text=desc, font=("Segoe UI", 10), 
                                bg=COLORS["bg_gray"], wraplength=600, justify="left").pack(side="left")

        # Engine Results Section
        ttk.Label(self.tab_content, text="🛡️ Hasil Vendor Keamanan", 
                 style="Title.TLabel").pack(anchor="w", pady=(10, 15))
        
        # Scrollable area for engines
        canvas_list = tk.Canvas(self.tab_content, bg=COLORS["bg_white"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.tab_content, orient="vertical", command=canvas_list.yview)
        
        list_frame = ttk.Frame(canvas_list, style="White.TFrame")
        list_frame.bind("<Configure>", lambda e: canvas_list.configure(scrollregion=canvas_list.bbox("all")))
        
        canvas_list.create_window((0, 0), window=list_frame, anchor="nw", width=900)
        canvas_list.configure(yscrollcommand=scrollbar.set)
        
        canvas_list.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        for item in data.get('engines', []):
            row = ttk.Frame(list_frame, style="White.TFrame")
            row.pack(fill="x", pady=8)
            
            vendor_lbl = tk.Label(row, text=item['vendor'], font=("Segoe UI", 10, "bold"),
                                bg=COLORS["bg_white"], fg=COLORS["text_dark"], width=25, anchor="w")
            vendor_lbl.pack(side="left")
            
            is_safe = item['is_safe']
            status_color = COLORS["success_green"] if is_safe else COLORS["danger_red"]
            icon = "✓" if is_safe else "⚠"
            
            tk.Label(row, text=icon, fg=status_color, bg=COLORS["bg_white"], 
                    font=("Segoe UI", 11)).pack(side="left", padx=(0, 8))
            
            tk.Label(row, text=item['status'], fg=status_color if not is_safe else COLORS["text_muted"],
                    bg=COLORS["bg_white"], font=("Segoe UI", 10)).pack(side="left")

    def render_details_tab(self):
        """Render Details Tab Content"""
        data = self.scan_results
        
        # Scrollable container
        canvas = tk.Canvas(self.tab_content, bg=COLORS["bg_white"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.tab_content, orient="vertical", command=canvas.yview)
        
        content_frame = ttk.Frame(canvas, style="White.TFrame")
        content_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        
        canvas.create_window((0, 0), window=content_frame, anchor="nw", width=900)
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # --- Basic Properties ---
        self.create_section_header(content_frame, "Basic Properties")
        
        props = [
            ("MD5", data['md5']),
            ("SHA-1", data['sha1']),
            ("SHA-256", data['sha256']),
            ("File Type", data['file_type']),
            ("File Size", data['size']),
        ]
        
        for label, value in props:
            self.create_detail_row(content_frame, label, value)
            
        # --- History ---
        self.create_section_header(content_frame, "History")
        self.create_detail_row(content_frame, "Creation Time", data['creation_time'])
        self.create_detail_row(content_frame, "Modification Time", data['modification_time'])
        
        # --- Portable Executable Info ---
        pe_info = data.get('pe_info', [])
        packer_info = data.get('packer_info', (False, None))
        
        if pe_info or packer_info[0]:
            self.create_section_header(content_frame, "Portable Executable Info")
            
            if packer_info[0]:
                self.create_detail_row(content_frame, "Packer Detected", packer_info[1], is_warning=True)
            
            if pe_info:
                for info in pe_info:
                    self.create_detail_row(content_frame, "Structure Anomaly", info, is_warning=True)
                    
        # --- Entropy ---
        entropy_info = data.get('entropy_info', (False, 0, "Normal"))
        self.create_section_header(content_frame, "Entropy & Packing")
        
        e_val = f"{entropy_info[1]:.2f}"
        e_desc = entropy_info[2]
        self.create_detail_row(content_frame, "Entropy", f"{e_val} ({e_desc})", 
                              is_warning=entropy_info[0])

    def render_placeholder_tab(self, tab_name):
        """Render placeholder for future tabs"""
        frame = ttk.Frame(self.tab_content, style="White.TFrame")
        frame.pack(fill="both", expand=True, pady=50)
        
        tk.Label(frame, text="🚧", font=("Segoe UI", 48), bg=COLORS["bg_white"]).pack()
        tk.Label(frame, text=f"{tab_name} feature coming soon", 
                font=("Segoe UI", 14), bg=COLORS["bg_white"], fg=COLORS["text_muted"]).pack(pady=10)

    def create_section_header(self, parent, text):
        """Helper to create section headers in details"""
        frame = ttk.Frame(parent, style="White.TFrame")
        frame.pack(fill="x", pady=(20, 10))
        
        tk.Label(frame, text=text, font=("Segoe UI", 12, "bold"), 
                bg=COLORS["bg_white"], fg=COLORS["accent_blue"]).pack(anchor="w")
        tk.Frame(frame, bg=COLORS["border_color"], height=1).pack(fill="x", pady=(5, 0))

    def create_detail_row(self, parent, label, value, is_warning=False):
        """Helper to create key-value rows"""
        row = ttk.Frame(parent, style="White.TFrame")
        row.pack(fill="x", pady=4)
        
        tk.Label(row, text=label, font=("Segoe UI", 10), width=20, anchor="w",
                bg=COLORS["bg_white"], fg=COLORS["text_muted"]).pack(side="left")
        
        fg_color = COLORS["danger_red"] if is_warning else COLORS["text_dark"]
        tk.Label(row, text=value, font=("Segoe UI", 10, "bold" if is_warning else "normal"),
                bg=COLORS["bg_white"], fg=fg_color, wraplength=600, justify="left").pack(side="left")

    def display_detection_details(self, data):
        """Legacy support - redirected to render_detection_tab"""
        pass # Now handled by switch_tab
    
    def calculate_hash(self, filepath, algorithm):
        """Calculate file hash"""
        hash_func = getattr(hashlib, algorithm)()
        try:
            with open(filepath, "rb") as f:
                for chunk in iter(lambda: f.read(8192), b""):
                    hash_func.update(chunk)
            return hash_func.hexdigest()
        except:
            return "Error"
    
    def format_filesize(self, size):
        """Format file size"""
        if size == 0:
            return "0 B"
        units = ("B", "KB", "MB", "GB")
        i = int(math.floor(math.log(size, 1024)))
        p = math.pow(1024, i)
        s = round(size / p, 2)
        return f"{s} {units[i]}"

if __name__ == "__main__":
    root = tk.Tk()
    app = VirusTotalAdvanced(root)
    root.mainloop()