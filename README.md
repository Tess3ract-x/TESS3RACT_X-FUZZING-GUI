# TESS3RACT_X FUZZING GUI

Inspired by @GODFATHERORWA.

A desktop interface for exploring web paths and virtual hosts during authorized security testing. It brings wordlists, scanning controls, and results into one window, with a built-in engine and optional ffuf support.

## Requirements

- Python 3 with Tkinter. On Kali Linux, install the `python3-tk` package if Tkinter is missing.
- A graphical desktop session.
- Your own wordlists for path and virtual-host fuzzing.
- [ffuf](https://github.com/ffuf/ffuf) on your PATH if you want to use it instead of the built-in engine.

## Getting started

Clone the repository and run:

```bash
git clone https://github.com/Tess3ract-x/TESS3RACT_X-FUZZING-GUI.git
cd TESS3RACT_X-FUZZING-GUI
python3 tess3ract_x_fuzzing_gui.py
```

Enter an IP address, hostname, or URL in the Target field. Add one or more wordlists, adjust the options, and choose **Path Fuzz** or **Vhost Fuzz**. The built-in engine is selected by default; clear its checkbox to use ffuf. A URL's base path is retained when fuzzing paths.

## What it does

- Runs path and virtual-host fuzzing with configurable threads, timeouts, extensions, headers, and response filters.
- Manages multiple wordlists, with an option to run them sequentially.
- Performs a deep scan using a built-in path list and compares responses with missing-page baselines.
- Checks selected paths with 403 bypass variations.
- Scans TCP ports, inspects TLS certificates, probes hostnames, and resolves DNS. Full Map combines port scanning, certificate name collection, and hostname probing.
- Shows results as they arrive, with search, verdict filters, detail views, and CSV or JSON export.
- Saves settings and recent targets locally for later sessions.

Auto-Filter samples missing paths to suggest a response-size filter. Check the results and filters against the target: matching responses and verdicts are leads for manual review, not proof of a vulnerability.

## Shortcuts

| Key | Action |
| --- | --- |
| F5 | Deep Scan |
| F6 | Path Fuzz |
| F7 | Vhost Fuzz |
| Esc | Stop |
| Space | Pause or resume |
| Ctrl+L | Clear console |
| Ctrl+F | Focus result search |

Use this tool only on systems you are authorized to test. Scans send requests to the target; choose the scope and request rate accordingly. Settings and recent targets are stored locally in `~/.tesss3ract/config.json`.

