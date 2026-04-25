import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import html
import re
import datetime
import random

# ──────────────────────────────────────────────
#  XSS PAYLOADS  (attack library)
# ──────────────────────────────────────────────
XSS_PAYLOADS = [
    '<script>alert("XSS")</script>',
    '<img src=x onerror=alert("hacked")>',
    '<svg onload=alert(1)>',
    '"><script>document.cookie</script>',
    '<body onload=alert("XSS")>',
    '<a href="javascript:alert(1)">Click me</a>',
    '<iframe src="javascript:alert(\'XSS\')"></iframe>',
    '<input onfocus=alert(1) autofocus>',
    '<marquee onstart=alert(1)>',
    '<<SCRIPT>alert("XSS");//<</SCRIPT>',
]

ATTACK_DESCRIPTIONS = {
    '<script>alert("XSS")</script>':        "Stored/Reflected XSS – Classic script tag injection",
    '<img src=x onerror=alert("hacked")>':  "DOM-based XSS – Malicious image error handler",
    '<svg onload=alert(1)>':                "SVG XSS – Inline SVG event handler",
    '"><script>document.cookie</script>':   "Cookie Theft – Attempts to steal session cookies",
    '<body onload=alert("XSS")>':           "Event-handler XSS – Body onload injection",
    '<a href="javascript:alert(1)">Click me</a>': "JavaScript URI – Malicious href injection",
    '<iframe src="javascript:alert(\'XSS\')"></iframe>': "IFrame XSS – Sandboxed script execution",
    '<input onfocus=alert(1) autofocus>':   "Auto-focus XSS – Input event exploitation",
    '<marquee onstart=alert(1)>':           "Legacy Tag XSS – Obsolete element abuse",
    '<<SCRIPT>alert("XSS");//<</SCRIPT>':   "Obfuscated XSS – Filter bypass attempt",
}

# ──────────────────────────────────────────────
#  SANITIZER
# ──────────────────────────────────────────────
def sanitize_input(text: str) -> str:
    """Multi-layer XSS sanitization."""
    # Layer 1 – HTML entity encoding
    sanitized = html.escape(text, quote=True)
    # Layer 2 – Strip dangerous tag patterns (belt-and-suspenders)
    sanitized = re.sub(r'(?i)<script.*?>.*?</script>', '', sanitized, flags=re.DOTALL)
    sanitized = re.sub(r'(?i)on\w+\s*=', '', sanitized)
    sanitized = re.sub(r'(?i)javascript:', '', sanitized)
    sanitized = re.sub(r'(?i)<iframe.*?>', '', sanitized)
    sanitized = re.sub(r'(?i)<svg.*?>', '', sanitized)
    return sanitized

def is_xss(text: str) -> bool:
    """Detect XSS patterns in raw input."""
    patterns = [
        r'<script', r'javascript:', r'on\w+=',
        r'<iframe', r'<svg', r'<img[^>]+onerror',
        r'<body[^>]+onload', r'<marquee', r'<input[^>]+onfocus',
    ]
    for p in patterns:
        if re.search(p, text, re.IGNORECASE):
            return True
    return False

# ──────────────────────────────────────────────
#  MAIN APPLICATION
# ──────────────────────────────────────────────
class XSSSimulator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("XSS Attack vs Input Sanitization Defense Simulator")
        self.geometry("1050x750")
        self.resizable(True, True)
        self.configure(bg="#0d1117")

        self.defense_enabled = tk.BooleanVar(value=False)
        self.attack_count   = 0
        self.blocked_count  = 0
        self.success_count  = 0

        self._build_ui()

    # ── UI CONSTRUCTION ──────────────────────
    def _build_ui(self):
        # ── Title bar ──
        title_frame = tk.Frame(self, bg="#161b22", pady=10)
        title_frame.pack(fill="x")

        tk.Label(title_frame, text="⚔  XSS Cyber Range Simulator",
                 font=("Courier New", 18, "bold"), fg="#58a6ff", bg="#161b22").pack(side="left", padx=20)

        tk.Label(title_frame, text="Cross-Site Scripting Attack & Defense",
                 font=("Courier New", 10), fg="#8b949e", bg="#161b22").pack(side="left")

        # ── Stats bar ──
        self.stats_frame = tk.Frame(self, bg="#0d1117", pady=5)
        self.stats_frame.pack(fill="x", padx=10)

        self.lbl_total   = self._stat_label("Total Attacks: 0",   "#58a6ff")
        self.lbl_blocked = self._stat_label("Blocked: 0",         "#3fb950")
        self.lbl_success = self._stat_label("Bypassed: 0",        "#f85149")

        # ── Main panes ──
        main = tk.Frame(self, bg="#0d1117")
        main.pack(fill="both", expand=True, padx=10, pady=5)

        left  = tk.Frame(main, bg="#0d1117")
        right = tk.Frame(main, bg="#0d1117")
        left.pack(side="left", fill="both", expand=True, padx=(0,5))
        right.pack(side="right", fill="both", expand=True, padx=(5,0))

        self._build_left(left)
        self._build_right(right)

        # ── Status bar ──
        self.status_var = tk.StringVar(value="Ready. Toggle defense and launch an attack.")
        tk.Label(self, textvariable=self.status_var,
                 font=("Courier New", 9), fg="#8b949e", bg="#0d1117",
                 anchor="w").pack(fill="x", padx=12, pady=(0,4))

    def _stat_label(self, text, color):
        lbl = tk.Label(self.stats_frame, text=text,
                       font=("Courier New", 10, "bold"), fg=color, bg="#0d1117",
                       padx=14)
        lbl.pack(side="left")
        return lbl

    def _build_left(self, parent):
        # ── Defense toggle ──
        toggle_frame = tk.LabelFrame(parent, text=" 🛡  Defense Control ",
                                     font=("Courier New", 10, "bold"),
                                     fg="#58a6ff", bg="#161b22", bd=2, relief="groove")
        toggle_frame.pack(fill="x", pady=(0,6))

        inner = tk.Frame(toggle_frame, bg="#161b22", pady=8)
        inner.pack(fill="x", padx=10)

        self.toggle_btn = tk.Button(inner, text="🔴  DEFENSE OFF – Click to Enable",
                                    font=("Courier New", 11, "bold"),
                                    bg="#21262d", fg="#f85149",
                                    activebackground="#30363d", activeforeground="#f85149",
                                    bd=0, pady=8, cursor="hand2",
                                    command=self._toggle_defense)
        self.toggle_btn.pack(fill="x")

        self.defense_info = tk.Label(inner,
            text="Defense OFF: All inputs pass through unfiltered.",
            font=("Courier New", 9), fg="#8b949e", bg="#161b22")
        self.defense_info.pack(pady=(4,0))

        # ── Attack input ──
        input_frame = tk.LabelFrame(parent, text=" ⚡  Attack Input ",
                                    font=("Courier New", 10, "bold"),
                                    fg="#f0883e", bg="#161b22", bd=2, relief="groove")
        input_frame.pack(fill="x", pady=(0,6))

        tk.Label(input_frame, text="Enter payload manually or load a preset:",
                 font=("Courier New", 9), fg="#8b949e", bg="#161b22").pack(anchor="w", padx=10, pady=(6,2))

        self.input_box = tk.Text(input_frame, height=4,
                                  font=("Courier New", 10),
                                  bg="#0d1117", fg="#e6edf3",
                                  insertbackground="#58a6ff",
                                  bd=1, relief="solid",
                                  wrap="word")
        self.input_box.pack(fill="x", padx=10, pady=(0,6))

        # Payload picker
        pick_frame = tk.Frame(input_frame, bg="#161b22")
        pick_frame.pack(fill="x", padx=10, pady=(0,8))

        tk.Label(pick_frame, text="Preset payload:",
                 font=("Courier New", 9), fg="#8b949e", bg="#161b22").pack(side="left")

        self.payload_var = tk.StringVar()
        combo = ttk.Combobox(pick_frame, textvariable=self.payload_var,
                             values=XSS_PAYLOADS, width=40,
                             font=("Courier New", 9), state="readonly")
        combo.pack(side="left", padx=6)
        combo.bind("<<ComboboxSelected>>", self._load_payload)

        tk.Button(pick_frame, text="🎲 Random",
                  font=("Courier New", 9), bg="#21262d", fg="#58a6ff",
                  bd=0, padx=8, cursor="hand2",
                  command=self._random_payload).pack(side="left", padx=4)

        # Action buttons
        btn_frame = tk.Frame(input_frame, bg="#161b22")
        btn_frame.pack(fill="x", padx=10, pady=(0,10))

        tk.Button(btn_frame, text="🚀  Launch Attack",
                  font=("Courier New", 11, "bold"),
                  bg="#da3633", fg="white",
                  activebackground="#b91c1c", activeforeground="white",
                  bd=0, pady=6, cursor="hand2",
                  command=self._launch_attack).pack(side="left", fill="x", expand=True, padx=(0,4))

        tk.Button(btn_frame, text="🧹 Clear",
                  font=("Courier New", 10),
                  bg="#21262d", fg="#8b949e",
                  bd=0, pady=6, cursor="hand2",
                  command=self._clear_all).pack(side="left", padx=(4,0))

        # ── Simulated browser ──
        browser_frame = tk.LabelFrame(parent, text=" 🌐  Simulated Browser Output ",
                                       font=("Courier New", 10, "bold"),
                                       fg="#3fb950", bg="#161b22", bd=2, relief="groove")
        browser_frame.pack(fill="both", expand=True, pady=(0,6))

        self.browser_output = scrolledtext.ScrolledText(
            browser_frame, height=8,
            font=("Courier New", 10),
            bg="#010409", fg="#3fb950",
            insertbackground="#3fb950",
            bd=0, wrap="word", state="disabled")
        self.browser_output.pack(fill="both", expand=True, padx=10, pady=8)

    def _build_right(self, parent):
        # ── Activity log ──
        log_frame = tk.LabelFrame(parent, text=" 📋  Activity Log ",
                                   font=("Courier New", 10, "bold"),
                                   fg="#58a6ff", bg="#161b22", bd=2, relief="groove")
        log_frame.pack(fill="both", expand=True, pady=(0,6))

        self.log_box = scrolledtext.ScrolledText(
            log_frame, height=20,
            font=("Courier New", 9),
            bg="#0d1117", fg="#e6edf3",
            insertbackground="white",
            bd=0, wrap="word", state="disabled")
        self.log_box.pack(fill="both", expand=True, padx=10, pady=8)

        # Tag colors
        self.log_box.tag_config("attack",  foreground="#f85149")
        self.log_box.tag_config("blocked", foreground="#3fb950")
        self.log_box.tag_config("bypass",  foreground="#f0883e")
        self.log_box.tag_config("info",    foreground="#8b949e")
        self.log_box.tag_config("ts",      foreground="#484f58")

        # ── Sanitized output ──
        san_frame = tk.LabelFrame(parent, text=" 🔒  Sanitized Output (Defense Active) ",
                                   font=("Courier New", 10, "bold"),
                                   fg="#d2a8ff", bg="#161b22", bd=2, relief="groove")
        san_frame.pack(fill="x", pady=(0,6))

        self.san_box = scrolledtext.ScrolledText(
            san_frame, height=5,
            font=("Courier New", 10),
            bg="#0d1117", fg="#d2a8ff",
            bd=0, wrap="word", state="disabled")
        self.san_box.pack(fill="both", expand=True, padx=10, pady=8)

        # ── Legend ──
        legend = tk.LabelFrame(parent, text=" 📖  Legend ",
                                font=("Courier New", 9, "bold"),
                                fg="#8b949e", bg="#161b22", bd=1, relief="groove")
        legend.pack(fill="x")

        items = [
            ("🔴 ATTACK DETECTED",  "#f85149"),
            ("🟢 ATTACK BLOCKED",   "#3fb950"),
            ("🟠 BYPASS SUCCEEDED", "#f0883e"),
            ("⚪ INFO / SAFE INPUT","#8b949e"),
        ]
        row = tk.Frame(legend, bg="#161b22")
        row.pack(fill="x", padx=8, pady=4)
        for txt, col in items:
            tk.Label(row, text=txt, font=("Courier New", 8),
                     fg=col, bg="#161b22", padx=8).pack(side="left")

    # ── LOGIC ──────────────────────────────────
    def _toggle_defense(self):
        self.defense_enabled.set(not self.defense_enabled.get())
        if self.defense_enabled.get():
            self.toggle_btn.config(text="🟢  DEFENSE ON  – Click to Disable",
                                   fg="#3fb950")
            self.defense_info.config(
                text="Defense ON: Input sanitization & XSS filtering active.",
                fg="#3fb950")
            self._log("Defense layer ENABLED – Input sanitization active.", "blocked")
        else:
            self.toggle_btn.config(text="🔴  DEFENSE OFF – Click to Enable",
                                   fg="#f85149")
            self.defense_info.config(
                text="Defense OFF: All inputs pass through unfiltered.",
                fg="#f85149")
            self._log("Defense layer DISABLED – Inputs pass unfiltered.", "attack")

    def _load_payload(self, _=None):
        self.input_box.delete("1.0", "end")
        self.input_box.insert("1.0", self.payload_var.get())

    def _random_payload(self):
        p = random.choice(XSS_PAYLOADS)
        self.payload_var.set(p)
        self.input_box.delete("1.0", "end")
        self.input_box.insert("1.0", p)

    def _launch_attack(self):
        raw = self.input_box.get("1.0", "end").strip()
        if not raw:
            messagebox.showwarning("Empty Input", "Please enter or select a payload first.")
            return

        self.attack_count += 1
        ts = datetime.datetime.now().strftime("%H:%M:%S")
        detected = is_xss(raw)
        desc = ATTACK_DESCRIPTIONS.get(raw, "Custom / unknown payload")

        self._log(f"[{ts}] ATTACK #{self.attack_count} RECEIVED", "attack")
        self._log(f"         Payload : {raw[:70]}{'…' if len(raw)>70 else ''}", "attack")
        if detected:
            self._log(f"         Type    : {desc}", "attack")

        if self.defense_enabled.get():
            sanitized = sanitize_input(raw)
            self._update_san_box(sanitized)

            if detected:
                self.blocked_count += 1
                self._log(f"[{ts}] 🛡  BLOCKED – XSS pattern neutralized.", "blocked")
                self._log(f"         Safe output: {sanitized[:70]}{'…' if len(sanitized)>70 else ''}", "blocked")
                self._render_browser(sanitized, blocked=True)
                self.status_var.set(f"✅ Attack #{self.attack_count} BLOCKED by sanitizer.")
            else:
                self._log(f"[{ts}] ✅ Input appears safe – rendered normally.", "info")
                self._render_browser(sanitized, blocked=False)
                self.status_var.set(f"✅ Safe input rendered (attack #{self.attack_count}).")
        else:
            # No defense
            self._update_san_box("(Defense is OFF – no sanitization applied)")
            if detected:
                self.success_count += 1
                self._log(f"[{ts}] ⚠  BYPASS SUCCESS – Malicious payload executed!", "bypass")
                self._render_browser(raw, blocked=False, dangerous=True)
                self.status_var.set(f"⚠ Attack #{self.attack_count} BYPASSED – defense is off!")
            else:
                self._log(f"[{ts}] ℹ  Input rendered (no XSS detected).", "info")
                self._render_browser(raw, blocked=False)
                self.status_var.set(f"ℹ Input rendered normally.")

        self._update_stats()

    def _render_browser(self, content, blocked=False, dangerous=False):
        self.browser_output.config(state="normal")
        self.browser_output.delete("1.0", "end")
        ts = datetime.datetime.now().strftime("%H:%M:%S")

        if dangerous:
            self.browser_output.insert("end",
                f"⚠  [SIMULATED BROWSER – {ts}]\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"🔥 XSS PAYLOAD EXECUTED (simulated):\n\n"
                f"{content}\n\n"
                f"[In a real browser, this would run malicious JS!]")
        elif blocked:
            self.browser_output.insert("end",
                f"🛡  [SANITIZED BROWSER OUTPUT – {ts}]\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"Safe rendering of escaped input:\n\n"
                f"{content}")
        else:
            self.browser_output.insert("end",
                f"🌐  [BROWSER OUTPUT – {ts}]\n"
                f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
                f"{content}")
        self.browser_output.config(state="disabled")

    def _update_san_box(self, text):
        self.san_box.config(state="normal")
        self.san_box.delete("1.0", "end")
        self.san_box.insert("end", text)
        self.san_box.config(state="disabled")

    def _log(self, message, tag="info"):
        self.log_box.config(state="normal")
        self.log_box.insert("end", message + "\n", tag)
        self.log_box.see("end")
        self.log_box.config(state="disabled")

    def _update_stats(self):
        self.lbl_total.config(  text=f"Total Attacks: {self.attack_count}")
        self.lbl_blocked.config(text=f"Blocked: {self.blocked_count}")
        self.lbl_success.config(text=f"Bypassed: {self.success_count}")

    def _clear_all(self):
        self.input_box.delete("1.0", "end")
        self.browser_output.config(state="normal")
        self.browser_output.delete("1.0", "end")
        self.browser_output.config(state="disabled")
        self.san_box.config(state="normal")
        self.san_box.delete("1.0", "end")
        self.san_box.config(state="disabled")
        self.log_box.config(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.config(state="disabled")
        self.attack_count = self.blocked_count = self.success_count = 0
        self._update_stats()
        self.status_var.set("Cleared. Ready for a new simulation.")


# ──────────────────────────────────────────────
if __name__ == "__main__":
    app = XSSSimulator()
    app.mainloop()
