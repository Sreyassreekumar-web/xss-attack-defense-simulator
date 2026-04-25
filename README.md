# XSS Attack vs Input Sanitization Defense Simulator
### Cyber Range as a Service – Activity 2

A GUI-based Python simulation demonstrating **Cross-Site Scripting (XSS)** attacks and how **input sanitization** defends against them. Built with `tkinter` — no external dependencies required.

---

## 🖥️ Features

| Feature | Description |
|---|---|
| **10 preset XSS payloads** | Script injection, DOM-based, cookie theft, obfuscated attacks |
| **Manual payload input** | Type any custom payload to test |
| **Random payload picker** | Randomly selects a preset attack vector |
| **Defense toggle** | Enable/disable the sanitization layer in real time |
| **Live browser simulation** | Shows what the browser would render (safe or dangerous) |
| **Sanitized output panel** | Displays the cleaned input after defense is applied |
| **Activity log** | Color-coded log of every attack, block, and bypass event |
| **Stats dashboard** | Live counters for Total / Blocked / Bypassed attacks |

---

## 🚀 How to Run

```bash
# No installation needed — tkinter is bundled with Python
python xss_simulator.py
```

**Requirements:** Python 3.7+

---

## 🧪 How It Works

### Attack Side
The simulator provides 10 real-world XSS payload types:
- Classic `<script>` injection
- Event-handler injection (`onerror`, `onload`, `onfocus`)
- JavaScript URI abuse
- IFrame and SVG injection
- Obfuscated/filter-bypass payloads

### Defense Side (Input Sanitization)
When defense is **enabled**, every input goes through a two-layer sanitizer:

**Layer 1 – HTML Entity Encoding**
```python
html.escape(text, quote=True)
# Converts < > " ' & → &lt; &gt; &quot; &#x27; &amp;
```

**Layer 2 – Regex Pattern Stripping**
```python
re.sub(r'(?i)<script.*?>.*?</script>', '', text)
re.sub(r'(?i)on\w+\s*=', '', text)      # removes onload=, onerror= etc.
re.sub(r'(?i)javascript:', '', text)
re.sub(r'(?i)<iframe.*?>', '', text)
re.sub(r'(?i)<svg.*?>', '', text)
```

### Simulation Flow
```
User Input
    │
    ▼
XSS Detection (regex scan)
    │
    ├──[Defense OFF]──► Raw input rendered → BYPASS logged
    │
    └──[Defense ON]───► Sanitizer applied → Safe output rendered → BLOCKED logged
```

---

## 📂 Project Structure

```
xss_simulator/
├── xss_simulator.py    # Main application (single file)
└── README.md           # This file
```

---

## 📸 UI Overview

- **Left panel** – Defense toggle, payload input, browser simulation
- **Right panel** – Activity log (color-coded), sanitized output, legend
- **Top bar** – Live stats: Total / Blocked / Bypassed

---

## 🎯 Learning Objectives

1. Understand how XSS attacks work and why they are dangerous
2. See the difference between undefended and defended input handling
3. Observe how HTML entity encoding neutralizes injection attempts
4. Compare various XSS payload types and their mechanisms

---

## ⚠️ Disclaimer

This tool is for **educational purposes only** as part of a Cyber Range simulation. All attack execution is **simulated** — no actual JavaScript is run in a browser context.
