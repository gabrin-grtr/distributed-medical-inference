#!/usr/bin/env python3
"""
AI Cubes — Clinical Desktop Workstation (PC Native GUI)
Built with Python standard libraries (tkinter, socket, json, uuid, urllib.request).
Features:
  - Multi-Protocol Gateway support: Raw TCP Sockets (Port 9000) & HTTP / Cloud (Port 8080 / Render HTTPS).
  - Authentic Hold-Out Test Cases Catalog (20 canonical cases across 10 clinical models).
  - Ground truth comparison: Normal Controls vs Confirmed Pathology cases.
  - Native 512×512 HD scan viewport with image rendering.
  - Multi-cube Load Balancer selection (Specialized Routing, Round Robin, Least Load).
  - Robust Indeterminate Verdict handling during cluster outage or node failure.
  - Detailed telemetry: Assigned Cube, Programming Language, Cube Type (Dedicated vs General), and Latency.
  - Process-isolated clinical session tracking with cumulative history log.
"""

import sys
import os
import io
import json
import uuid
import socket
import threading
import time
import base64
import urllib.request
import urllib.error
import tkinter as tk
from tkinter import ttk, messagebox

try:
    from PIL import Image
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

# Workspace Root Discovery
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(CURRENT_DIR, "../../.."))
CATALOG_PATH = os.path.join(PROJECT_ROOT, "pc3_distributed_system/datasets/test_samples_catalog.json")

# Styling Palette (Clinical Dark Slate Theme)
COLOR_BG_BASE = "#111215"
COLOR_BG_SURFACE = "#18191f"
COLOR_BG_ELEVATED = "#21232b"
COLOR_BG_HOVER = "#2a2d37"
COLOR_BORDER = "#2d3039"
COLOR_BORDER_FOCUS = "#4b5162"
COLOR_TEXT_PRIMARY = "#f3f4f6"
COLOR_TEXT_MUTED = "#9ca3af"
COLOR_TEXT_TERTIARY = "#6b7280"
COLOR_ACCENT_NORMAL = "#34d399"
COLOR_ACCENT_PATHOLOGY = "#f87171"
COLOR_ACCENT_INDETERMINATE = "#eab308"

PATHOLOGY_MODELS = [
    ("MODEL_01_PNEUMONIA", "Pneumonia (Pediatric Chest X-Ray)"),
    ("MODEL_02_MELANOMA", "Cutaneous Melanoma (Dermoscopy)"),
    ("MODEL_03_GLIOMA", "Brain Glioma (MRI T1/T2)"),
    ("MODEL_04_RETINOPATHY", "Diabetic Retinopathy (Digital Fundus)"),
    ("MODEL_05_CARCINOMA", "Breast Carcinoma (B-Mode Ultrasound)"),
    ("MODEL_06_FRACTURE", "Bone Fracture (Extremity X-Ray)"),
    ("MODEL_07_COVID19", "COVID-19 Viral Pneumonitis (Chest CT / X-Ray)"),
    ("MODEL_08_TUBERCULOSIS", "Pulmonary Tuberculosis (Chest X-Ray)"),
    ("MODEL_09_CATARACT", "Ocular Cataract (Slit-Lamp)"),
    ("MODEL_10_GLAUCOMA", "Glaucoma (Optic Disc Photography)")
]

LB_POLICIES = [
    ("SPECIALIZED_ROUTING", "Specialized Routing (Dedicated Language Cubes)"),
    ("ROUND_ROBIN", "Round Robin (Cyclic Fair Distribution)"),
    ("LEAST_LOAD", "Least Load (Lowest Active Concurrency)")
]


class ClinicalDesktopApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Cubes — Clinical Desktop Workstation")
        self.root.geometry("1120x760")
        self.root.minsize(1020, 700)
        self.root.configure(bg=COLOR_BG_BASE)

        # Unique independent session identifier per process instance
        self.session_id = f"sess_pc_{uuid.uuid4().hex[:8]}"
        self.analysis_count = 0
        self.catalog = []
        self.current_filtered_cases = []
        self.active_case = None
        self.current_photo = None

        self._setup_styles()
        self._load_catalog()
        self._build_layout()
        self._on_model_changed()

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(".", background=COLOR_BG_SURFACE, foreground=COLOR_TEXT_PRIMARY)
        style.configure("TLabel", background=COLOR_BG_SURFACE, foreground=COLOR_TEXT_PRIMARY, font=("Segoe UI", 9))
        style.configure(
            "TCombobox",
            fieldbackground=COLOR_BG_BASE,
            background=COLOR_BG_ELEVATED,
            foreground=COLOR_TEXT_PRIMARY,
            arrowcolor=COLOR_TEXT_MUTED,
            borderwidth=1
        )
        style.map("TCombobox", fieldbackground=[("readonly", COLOR_BG_BASE)])

        # Treeview styling for clinical history
        style.configure(
            "Treeview",
            background=COLOR_BG_BASE,
            foreground=COLOR_TEXT_PRIMARY,
            fieldbackground=COLOR_BG_BASE,
            borderwidth=0,
            font=("Segoe UI", 8),
            rowheight=22
        )
        style.configure(
            "Treeview.Heading",
            background=COLOR_BG_ELEVATED,
            foreground=COLOR_TEXT_MUTED,
            font=("Segoe UI", 8, "bold"),
            borderwidth=1,
            relief="flat"
        )
        style.map("Treeview", background=[("selected", "#373b47")], foreground=[("selected", "#ffffff")])

    def _load_catalog(self):
        """Loads canonical hold-out verification catalog from disk or fallback."""
        candidate_paths = [
            CATALOG_PATH,
            os.path.join(CURRENT_DIR, "../../datasets/test_samples_catalog.json"),
            os.path.join(PROJECT_ROOT, "datasets/test_samples_catalog.json"),
            os.path.join(os.getcwd(), "pc3_distributed_system/datasets/test_samples_catalog.json"),
            os.path.join(os.getcwd(), "datasets/test_samples_catalog.json")
        ]
        for p in candidate_paths:
            if os.path.exists(p) and os.path.isfile(p):
                try:
                    with open(p, "r", encoding="utf-8") as f:
                        self.catalog = json.load(f)
                    if self.catalog:
                        break
                except Exception as e:
                    print(f"[!] Warning reading test catalog at {p}: {e}")

        if not self.catalog:
            # Fallback synthetic entries if catalog file is unavailable
            for model_id, model_name in PATHOLOGY_MODELS:
                self.catalog.append({
                    "case_id": f"{model_id}_CASE_01_PATH",
                    "model_id": model_id,
                    "case_title": f"Canonical Clinical Case: {model_name} (Positive)",
                    "sample_type": "PATHOLOGY_CONFIRMED",
                    "ground_truth": "PATHOLOGY DETECTED (POSITIVE)",
                    "modality": "Standard Medical Radiography (512×512 HD)",
                    "citation": "AI Cubes Multi-Centric Cohort (2026)",
                    "anatomical_region": "Clinical Diagnostic Area",
                    "target_cube": "Dedicated Compute Cube"
                })
                self.catalog.append({
                    "case_id": f"{model_id}_CASE_02_CTRL",
                    "model_id": model_id,
                    "case_title": f"Healthy Control Study: {model_name} (Negative)",
                    "sample_type": "NORMAL_CONTROL",
                    "ground_truth": "NORMAL ANATOMICAL BASELINE",
                    "modality": "Standard Medical Radiography (512×512 HD)",
                    "citation": "AI Cubes Multi-Centric Cohort (2026)",
                    "anatomical_region": "Clinical Diagnostic Area",
                    "target_cube": "Dedicated Compute Cube"
                })

    def _fetch_remote_catalog_async(self):
        """Attempts to fetch full 76-case catalog from gateway /api/test-catalog."""
        def worker():
            host = self.entry_host.get().strip()
            port = self.entry_port.get().strip()
            is_http = host.startswith("http://") or host.startswith("https://") or port in ("443", "80", "8080")
            if not is_http:
                return
            try:
                url = host
                if not url.startswith("http://") and not url.startswith("https://"):
                    url = f"https://{host}" if port == "443" else f"http://{host}:{port}"
                url = url.rstrip("/") + "/api/test-catalog"
                req = urllib.request.Request(url, headers={"User-Agent": "AICubes-DesktopPython/2.0"})
                with urllib.request.urlopen(req, timeout=6) as resp:
                    if resp.status == 200:
                        data = json.loads(resp.read().decode("utf-8"))
                        if isinstance(data, list) and len(data) > 0:
                            self.catalog = data
                            self.root.after(0, self._on_remote_catalog_loaded)
            except Exception as e:
                pass
        threading.Thread(target=worker, daemon=True).start()

    def _on_remote_catalog_loaded(self):
        self._log(f"Synchronized {len(self.catalog)} hold-out test cases from remote gateway.")
        self._on_model_changed()

    def _build_layout(self):
        # 1. Header Navigation Bar
        header = tk.Frame(self.root, bg=COLOR_BG_SURFACE, height=54, highlightbackground=COLOR_BORDER, highlightthickness=1)
        header.pack(fill="x", side="top")

        lbl_brand = tk.Label(header, text="AI CUBES", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_PRIMARY, font=("Segoe UI", 11, "bold"))
        lbl_brand.pack(side="left", padx=(20, 8), pady=14)

        lbl_sub = tk.Label(header, text="—  Clinical Desktop Workstation", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 9))
        lbl_sub.pack(side="left", pady=14)

        self.lbl_session = tk.Label(
            header, text=f"SESSION: {self.session_id.upper()} | 0 tests",
            bg=COLOR_BG_ELEVATED, fg=COLOR_ACCENT_NORMAL, font=("Consolas", 9, "bold"),
            padx=12, pady=4, highlightbackground=COLOR_BORDER, highlightthickness=1
        )
        self.lbl_session.pack(side="right", padx=20, pady=12)

        # 2. Main Content Split View (Left: Parameters & Scan, Right: Verdict & Telemetry)
        main_frame = tk.Frame(self.root, bg=COLOR_BG_BASE)
        main_frame.pack(fill="both", expand=True, padx=20, pady=14)

        # Left Column
        left_col = tk.Frame(main_frame, bg=COLOR_BG_SURFACE, width=470, highlightbackground=COLOR_BORDER, highlightthickness=1)
        left_col.pack(side="left", fill="both", padx=(0, 14))
        left_col.pack_propagate(False)

        # Right Column
        right_col = tk.Frame(main_frame, bg=COLOR_BG_SURFACE, highlightbackground=COLOR_BORDER, highlightthickness=1)
        right_col.pack(side="right", fill="both", expand=True)

        self._build_left_panel(left_col)
        self._build_right_panel(right_col)

    def _build_left_panel(self, parent):
        pad_opts = {"padx": 18, "anchor": "w"}

        # Title
        tk.Label(parent, text="1. CLINICAL STUDY & SCAN SELECTION", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_MUTED, font=("Segoe UI", 9, "bold")).pack(pady=(14, 8), **pad_opts)

        # Pathology Model Selector
        tk.Label(parent, text="Target Pathology Model", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 8)).pack(pady=(4, 2), **pad_opts)
        self.combo_pathology = ttk.Combobox(parent, values=[p[1] for p in PATHOLOGY_MODELS], state="readonly", font=("Segoe UI", 9))
        self.combo_pathology.current(0)
        self.combo_pathology.pack(fill="x", padx=18)
        self.combo_pathology.bind("<<ComboboxSelected>>", lambda e: self._on_model_changed())

        # Test Case / Sample Selector
        tk.Label(parent, text="Canonical Verification Case", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 8)).pack(pady=(10, 2), **pad_opts)
        self.combo_case = ttk.Combobox(parent, state="readonly", font=("Segoe UI", 9))
        self.combo_case.pack(fill="x", padx=18)
        self.combo_case.bind("<<ComboboxSelected>>", lambda e: self._on_case_changed())

        # Case Metadata Summary Box
        self.meta_frame = tk.Frame(parent, bg=COLOR_BG_BASE, highlightbackground=COLOR_BORDER, highlightthickness=1, padx=12, pady=8)
        self.meta_frame.pack(fill="x", padx=18, pady=(8, 10))

        self.lbl_meta_type = tk.Label(self.meta_frame, text="[PATHOLOGY DETECTED (POSITIVE)]", bg=COLOR_BG_BASE, fg=COLOR_ACCENT_PATHOLOGY, font=("Segoe UI", 8, "bold"))
        self.lbl_meta_type.pack(anchor="w")

        self.lbl_meta_modality = tk.Label(self.meta_frame, text="Modality: Radiography", bg=COLOR_BG_BASE, fg=COLOR_TEXT_MUTED, font=("Segoe UI", 8))
        self.lbl_meta_modality.pack(anchor="w", pady=(2, 0))

        self.lbl_meta_citation = tk.Label(self.meta_frame, text="Citation: Clinical Benchmark Dataset", bg=COLOR_BG_BASE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 7, "italic"))
        self.lbl_meta_citation.pack(anchor="w", pady=(2, 0))

        # Scan Viewport Canvas
        tk.Label(parent, text="Medical Scan (512×512 HD Canonical)", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 8)).pack(pady=(4, 2), **pad_opts)
        self.canvas_scan = tk.Canvas(parent, width=430, height=200, bg="#090a0c", highlightbackground=COLOR_BORDER, highlightthickness=1)
        self.canvas_scan.pack(padx=18, pady=(0, 10))

        # Load Balancer Policy Selector
        tk.Label(parent, text="Load Balancer Routing Policy", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 8)).pack(pady=(4, 2), **pad_opts)
        self.combo_lb = ttk.Combobox(parent, values=[lb[1] for lb in LB_POLICIES], state="readonly", font=("Segoe UI", 9))
        self.combo_lb.current(0)
        self.combo_lb.pack(fill="x", padx=18)

        # Preset Connection Buttons
        preset_frame = tk.Frame(parent, bg=COLOR_BG_SURFACE)
        preset_frame.pack(fill="x", padx=18, pady=(10, 4))

        btn_preset_http = tk.Button(
            preset_frame, text="Local (HTTP 8080)", bg="#2563eb", fg="#ffffff",
            font=("Segoe UI", 7, "bold"), relief="flat", cursor="hand2", padx=6, pady=2,
            command=self._apply_preset_local_http
        )
        btn_preset_http.pack(side="left", fill="x", expand=True, padx=(0, 2))

        btn_preset_tcp = tk.Button(
            preset_frame, text="Local (TCP 9000)", bg=COLOR_BG_ELEVATED, fg=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 7), relief="flat", cursor="hand2", padx=6, pady=2,
            command=self._apply_preset_local_tcp
        )
        btn_preset_tcp.pack(side="left", fill="x", expand=True, padx=(2, 0))

        # Gateway Host and Port Entry
        tk.Label(parent, text="Backend Gateway Host and Port", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 8)).pack(pady=(4, 2), **pad_opts)
        host_port_frame = tk.Frame(parent, bg=COLOR_BG_SURFACE)
        host_port_frame.pack(fill="x", padx=18)

        self.entry_host = tk.Entry(
            host_port_frame, bg=COLOR_BG_BASE, fg=COLOR_TEXT_PRIMARY,
            insertbackground=COLOR_TEXT_PRIMARY, font=("Consolas", 9),
            relief="flat", highlightbackground=COLOR_BORDER, highlightthickness=1
        )
        self.entry_host.insert(0, os.environ.get("GATEWAY_HOST", "http://127.0.0.1"))
        self.entry_host.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.entry_port = tk.Entry(
            host_port_frame, width=6, bg=COLOR_BG_BASE, fg=COLOR_TEXT_PRIMARY,
            insertbackground=COLOR_TEXT_PRIMARY, font=("Consolas", 9),
            relief="flat", highlightbackground=COLOR_BORDER, highlightthickness=1
        )
        self.entry_port.insert(0, os.environ.get("GATEWAY_PORT", "8080"))
        self.entry_port.pack(side="right")

        # RabbitMQ Queue / Routing Topic Entry
        tk.Label(parent, text="RabbitMQ Routing Queue / Topic", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 8)).pack(pady=(4, 2), **pad_opts)
        self.entry_topic = tk.Entry(
            parent, bg=COLOR_BG_BASE, fg=COLOR_TEXT_PRIMARY,
            insertbackground=COLOR_TEXT_PRIMARY, font=("Consolas", 9),
            relief="flat", highlightbackground=COLOR_BORDER, highlightthickness=1
        )
        self.entry_topic.insert(0, "cola_modelo_top10")
        self.entry_topic.pack(fill="x", padx=18)

        # Action Button
        self.btn_execute = tk.Button(
            parent, text="Run Distributed Diagnosis",
            bg="#252830", fg=COLOR_TEXT_PRIMARY, activebackground="#373b47", activeforeground=COLOR_TEXT_PRIMARY,
            font=("Segoe UI", 10, "bold"), relief="flat", highlightbackground=COLOR_BORDER_FOCUS, highlightthickness=1,
            cursor="hand2", pady=9, command=self._dispatch_request_async
        )
        self.btn_execute.pack(fill="x", padx=18, pady=(12, 16), side="bottom")

    def _build_right_panel(self, parent):
        pad_opts = {"padx": 18, "anchor": "w"}

        # Title
        tk.Label(parent, text="2. DIAGNOSTIC VERDICT & TELEMETRY", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_MUTED, font=("Segoe UI", 9, "bold")).pack(pady=(14, 8), **pad_opts)

        # Verdict Card Banner
        self.verdict_card = tk.Frame(parent, bg=COLOR_BG_ELEVATED, highlightbackground=COLOR_BORDER, highlightthickness=1, padx=18, pady=12)
        self.verdict_card.pack(fill="x", padx=18, pady=(0, 10))

        tk.Label(self.verdict_card, text="CLINICAL ANALYSIS RESULT", bg=COLOR_BG_ELEVATED, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 7, "bold")).pack(anchor="w")
        self.lbl_verdict_title = tk.Label(self.verdict_card, text="System Ready", bg=COLOR_BG_ELEVATED, fg=COLOR_TEXT_PRIMARY, font=("Segoe UI", 14, "bold"))
        self.lbl_verdict_title.pack(anchor="w", pady=(2, 1))
        self.lbl_verdict_desc = tk.Label(self.verdict_card, text="Select case and dispatch request to distributed cluster.", bg=COLOR_BG_ELEVATED, fg=COLOR_TEXT_MUTED, font=("Segoe UI", 9))
        self.lbl_verdict_desc.pack(anchor="w")

        # Telemetry Metrics Grid (4 Cells)
        metrics_frame = tk.Frame(parent, bg=COLOR_BG_SURFACE)
        metrics_frame.pack(fill="x", padx=18, pady=(0, 8))

        self.cell_conf = self._create_metric_cell(metrics_frame, "Confidence", "—")
        self.cell_cube = self._create_metric_cell(metrics_frame, "Assigned Cube", "—")
        self.cell_type = self._create_metric_cell(metrics_frame, "Cube Type", "—")
        self.cell_lat = self._create_metric_cell(metrics_frame, "Latency", "—")

        # Clinical Findings Card
        findings_card = tk.Frame(parent, bg=COLOR_BG_ELEVATED, highlightbackground=COLOR_BORDER, highlightthickness=1, padx=14, pady=8)
        findings_card.pack(fill="x", padx=18, pady=(0, 8))

        tk.Label(findings_card, text="CLINICAL FINDINGS & ATTRIBUTES", bg=COLOR_BG_ELEVATED, fg=COLOR_TEXT_MUTED, font=("Segoe UI", 7, "bold")).pack(anchor="w")
        self.lbl_findings = tk.Label(findings_card, text="Awaiting inference from cluster nodes...", bg=COLOR_BG_ELEVATED, fg=COLOR_TEXT_PRIMARY, font=("Segoe UI", 8), wraplength=550, justify="left")
        self.lbl_findings.pack(anchor="w", pady=(2, 0))

        # Session History Table
        tk.Label(parent, text="Session Diagnostic History", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 8)).pack(padx=18, pady=(2, 2), anchor="w")
        
        hist_frame = tk.Frame(parent, bg=COLOR_BG_BASE, highlightbackground=COLOR_BORDER, highlightthickness=1)
        hist_frame.pack(fill="both", expand=True, padx=18, pady=(0, 8))

        self.tree_history = ttk.Treeview(
            hist_frame,
            columns=("time", "model", "verdict", "confidence", "assigned_node"),
            show="headings",
            selectmode="browse"
        )
        self.tree_history.heading("time", text="TIME")
        self.tree_history.heading("model", text="PATHOLOGY")
        self.tree_history.heading("verdict", text="VERDICT")
        self.tree_history.heading("confidence", text="CONFIDENCE")
        self.tree_history.heading("assigned_node", text="ASSIGNED NODE (LANG • TYPE)")

        self.tree_history.column("time", width=65, anchor="center")
        self.tree_history.column("model", width=140, anchor="w")
        self.tree_history.column("verdict", width=110, anchor="center")
        self.tree_history.column("confidence", width=85, anchor="center")
        self.tree_history.column("assigned_node", width=170, anchor="w")
        self.tree_history.pack(fill="both", expand=True)

        # Socket & Protocol Console Log
        tk.Label(parent, text="Socket & Protocol Telemetry Log", bg=COLOR_BG_SURFACE, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 8)).pack(padx=18, pady=(2, 2), anchor="w")
        self.txt_console = tk.Text(
            parent, height=4, bg="#090a0c", fg="#34d399",
            font=("Consolas", 8), relief="flat", highlightbackground=COLOR_BORDER, highlightthickness=1
        )
        self.txt_console.pack(fill="x", padx=18, pady=(0, 14))
        self._log("Desktop workstation initialized. Ready for raw TCP or HTTP cluster streams.")

    def _create_metric_cell(self, parent, title, init_val):
        cell = tk.Frame(parent, bg=COLOR_BG_ELEVATED, highlightbackground=COLOR_BORDER, highlightthickness=1, padx=10, pady=8)
        cell.pack(side="left", fill="x", expand=True, padx=2)
        tk.Label(cell, text=title.upper(), bg=COLOR_BG_ELEVATED, fg=COLOR_TEXT_TERTIARY, font=("Segoe UI", 7, "bold")).pack(anchor="w")
        lbl_val = tk.Label(cell, text=init_val, bg=COLOR_BG_ELEVATED, fg=COLOR_TEXT_PRIMARY, font=("Segoe UI", 10, "bold"))
        lbl_val.pack(anchor="w", pady=(2, 0))
        return lbl_val

    def _log(self, text):
        t_str = time.strftime("%H:%M:%S")
        self.txt_console.insert("end", f"[{t_str}] {text}\n")
        self.txt_console.see("end")

    def _on_model_changed(self):
        sel_idx = self.combo_pathology.current()
        if sel_idx < 0: sel_idx = 0
        model_id = PATHOLOGY_MODELS[sel_idx][0]

        # Filter catalog for cases corresponding to this model
        self.current_filtered_cases = [c for c in self.catalog if c.get("model_id") == model_id]
        if not self.current_filtered_cases:
            self.current_filtered_cases = [c for c in self.catalog if model_id in c.get("case_id", "")]

        case_names = []
        for idx, c in enumerate(self.current_filtered_cases):
            is_pos = "PATHOLOGY" in c.get("sample_type", "") or "POSITIVE" in c.get("ground_truth", "")
            tag = "[Pathology]" if is_pos else "[Normal Control]"
            title = c.get("case_title", c.get("case_id", f"Case #{idx+1}"))
            case_names.append(f"{tag} {title}")

        self.combo_case["values"] = case_names
        if case_names:
            self.combo_case.current(0)
            self._on_case_changed()

    def _on_case_changed(self):
        sel_idx = self.combo_case.current()
        if sel_idx < 0 or sel_idx >= len(self.current_filtered_cases):
            return

        self.active_case = self.current_filtered_cases[sel_idx]
        is_pos = "PATHOLOGY" in self.active_case.get("sample_type", "") or "POSITIVE" in self.active_case.get("ground_truth", "")

        # Update metadata card
        if is_pos:
            self.lbl_meta_type.config(text="[PATHOLOGY DETECTED (POSITIVE)]", fg=COLOR_ACCENT_PATHOLOGY)
        else:
            self.lbl_meta_type.config(text="[NORMAL ANATOMICAL BASELINE]", fg=COLOR_ACCENT_NORMAL)

        modality = self.active_case.get("modality", "Standard Radiography (512×512)")
        region = self.active_case.get("anatomical_region", "Diagnostic Region")
        self.lbl_meta_modality.config(text=f"Modality: {modality} • {region}")

        cit = self.active_case.get("citation", "Clinical Benchmark Cohort")
        self.lbl_meta_citation.config(text=f"Source: {cit}")

        # Render preview image
        self._render_case_image(self.active_case)

    def _render_case_image(self, case_obj):
        self.canvas_scan.delete("all")
        w, h = 430, 200

        b64_str = case_obj.get("image_b64", "")
        if b64_str and HAS_PIL:
            try:
                if "," in b64_str:
                    b64_str = b64_str.split(",", 1)[1]
                raw_bytes = base64.b64decode(b64_str)
                pil_img = Image.open(io.BytesIO(raw_bytes)).convert("RGB")
                pil_img = pil_img.resize((w, h), Image.Resampling.LANCZOS)
                
                ppm_buf = io.BytesIO()
                pil_img.save(ppm_buf, format="PPM")
                self.current_photo = tk.PhotoImage(data=ppm_buf.getvalue())
                self.canvas_scan.create_image(w // 2, h // 2, image=self.current_photo)
                
                # Canvas Tag Badge
                self.canvas_scan.create_rectangle(w - 110, h - 22, w - 8, h - 6, fill="#111215", outline=COLOR_BORDER)
                self.canvas_scan.create_text(w - 59, h - 14, text="512×512 CANONICAL", fill=COLOR_TEXT_MUTED, font=("Consolas", 7))
                return
            except Exception as e:
                print(f"[!] Error decoding base64 scan: {e}")

        # Fallback procedural rendering on Canvas
        import math
        is_pos = "PATHOLOGY" in case_obj.get("sample_type", "") or "POSITIVE" in case_obj.get("ground_truth", "")
        step = 14
        for x in range(0, w, step):
            for y in range(0, h, step):
                dist = math.hypot(x - w // 2, y - h // 2)
                brightness = int(max(15, min(230, 30 + 170 * math.exp(-(dist**2) / (2 * 68**2)) + 12 * math.sin(x / 12.0))))
                if is_pos and math.hypot(x - (w // 2 + 35), y - (h // 2 - 20)) < 45:
                    brightness = min(255, brightness + 45)
                hex_c = f"#{brightness:02x}{brightness:02x}{brightness:02x}"
                self.canvas_scan.create_rectangle(x, y, x + step, y + step, fill=hex_c, outline="")

        self.canvas_scan.create_rectangle(w - 110, h - 22, w - 8, h - 6, fill="#111215", outline=COLOR_BORDER)
        self.canvas_scan.create_text(w - 59, h - 14, text="512×512 SYNTHESIS", fill=COLOR_TEXT_MUTED, font=("Consolas", 7))

    def _apply_preset_local_tcp(self):
        self.entry_host.delete(0, "end")
        self.entry_host.insert(0, "127.0.0.1")
        self.entry_port.delete(0, "end")
        self.entry_port.insert(0, "9000")
        self.entry_topic.delete(0, "end")
        self.entry_topic.insert(0, "cola_modelo_top10")
        self._log("Active Target preset changed: Localhost Gateway (TCP 9000).")

    def _apply_preset_local_http(self):
        self.entry_host.delete(0, "end")
        self.entry_host.insert(0, "http://127.0.0.1")
        self.entry_port.delete(0, "end")
        self.entry_port.insert(0, "8080")
        self.entry_topic.delete(0, "end")
        self.entry_topic.insert(0, "cola_modelo_top10")
        self._log("Active Target preset changed: Localhost HTTP Gateway (Port 8080).")
        self._fetch_remote_catalog_async()

    def _dispatch_request_async(self):
        self.btn_execute.config(state="disabled", text="Processing in Cluster...")
        threading.Thread(target=self._dispatch_request_thread, daemon=True).start()

    def _dispatch_request_thread(self):
        sel_idx = self.combo_pathology.current()
        model_id = PATHOLOGY_MODELS[sel_idx][0]
        lb_idx = self.combo_lb.current()
        lb_policy = LB_POLICIES[lb_idx][0]
        case_id = self.active_case.get("case_id", f"{model_id}_CASE_01_PATH") if self.active_case else f"{model_id}_CASE_01_PATH"

        raw_host = self.entry_host.get().strip()
        raw_port = self.entry_port.get().strip()
        topic = self.entry_topic.get().strip() or "cola_modelo_top10"
        t_start = time.time()

        payload = {
            "client_id": "CLI_DESKTOP_WORKSTATION",
            "session_id": self.session_id,
            "token_auth": os.environ.get("CLIENT_AUTH_TOKEN_DESKTOP", "TOKEN_DESKTOP_DEV"),
            "model_id": model_id,
            "case_id": case_id,
            "target_queue": topic,
            "rabbit_topic": topic,
            "load_balancer_policy": lb_policy,
            "execution_mode": "PARALLEL_DISTRIBUTED"
        }

        # Protocol Detection: HTTP/HTTPS vs TCP Sockets
        is_http = raw_host.startswith("http://") or raw_host.startswith("https://") or raw_port in ("443", "80", "8080")

        if is_http:
            # HTTP / REST Dispatch
            url = raw_host
            if not url.startswith("http://") and not url.startswith("https://"):
                url = f"https://{raw_host}" if raw_port == "443" else f"http://{raw_host}:{raw_port}"
            if not url.endswith("/api/diagnose"):
                url = url.rstrip("/") + "/api/diagnose"

            self._log(f"HTTP POST request to {url} for {model_id} [{case_id}] (Topic: {topic})...")
            try:
                req_data = json.dumps(payload).encode("utf-8")
                req = urllib.request.Request(
                    url,
                    data=req_data,
                    headers={"Content-Type": "application/json", "User-Agent": "AICubes-Desktop/2.0"}
                )
                with urllib.request.urlopen(req, timeout=14.0) as resp:
                    resp_bytes = resp.read()
                    elapsed_ms = round((time.time() - t_start) * 1000.0, 2)
                    resp_json = json.loads(resp_bytes.decode("utf-8"))
                    self.root.after(0, self._handle_response_success, resp_json, elapsed_ms)
            except Exception as e:
                self.root.after(0, self._handle_response_error, f"HTTP Error: {str(e)}")

        else:
            # Raw TCP Socket Dispatch
            host = raw_host.split(":")[0] if ":" in raw_host else raw_host
            try:
                port = int(raw_port) if raw_port else 9000
            except ValueError:
                port = 9000

            self._log(f"TCP Socket request to {host}:{port} for {model_id} [{case_id}] (Topic: {topic})...")
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(12.0)
                s.connect((host, port))
                frame = json.dumps(payload) + "\n"
                s.sendall(frame.encode("utf-8"))

                buf = ""
                while "\n" not in buf:
                    chunk = s.recv(65536)
                    if not chunk: break
                    buf += chunk.decode("utf-8")
                s.close()

                elapsed_ms = round((time.time() - t_start) * 1000.0, 2)
                if buf.strip():
                    resp_json = json.loads(buf.strip())
                    self.root.after(0, self._handle_response_success, resp_json, elapsed_ms)
                else:
                    self.root.after(0, self._handle_response_error, "Empty response from Gateway socket.")
            except Exception as e:
                self.root.after(0, self._handle_response_error, f"Socket error: {str(e)}")

    def _handle_response_success(self, resp, elapsed_ms):
        self.btn_execute.config(state="normal", text="Run Distributed Diagnosis")
        self.analysis_count += 1
        self.lbl_session.config(text=f"SESSION: {self.session_id.upper()} | {self.analysis_count} tests")

        status = resp.get("status", "UNKNOWN")
        is_indeterminate = status in ("OUTAGE", "MODEL_UNAVAILABLE") or resp.get("diagnosis") == "INDETERMINATE"

        sel_idx = self.combo_pathology.current()
        pathology_name = PATHOLOGY_MODELS[sel_idx][1]

        if is_indeterminate:
            # Neutral Indeterminate State during node or cluster outages
            err_msg = resp.get("error", "All AI compute nodes for this pathology are offline or disabled. Calculation cannot be performed.")
            self.lbl_verdict_title.config(text="SERVICE UNAVAILABLE / INDETERMINATE", fg=COLOR_ACCENT_INDETERMINATE)
            self.lbl_verdict_desc.config(text=err_msg)

            self.cell_conf.config(text="—")
            self.cell_cube.config(text="—")
            self.cell_type.config(text="—")
            self.cell_lat.config(text=f"{elapsed_ms} ms")
            self.lbl_findings.config(text="Inference indeterminate: cluster unable to elect a verified compute node.")

            self._log(f"Cluster Outage: {err_msg}")

            # Append to history tree
            self.tree_history.insert("", 0, values=(
                time.strftime("%H:%M:%S"),
                pathology_name.split(" ")[0],
                "INDETERMINATE",
                "—",
                "—"
            ))

        elif status == "SUCCESS":
            diag = resp.get("diagnosis", "NORMAL")
            conf = resp.get("confidence", 0.0)
            cube = resp.get("assigned_cube", resp.get("worker_node_id", "CUBE_AUTO"))
            lang = resp.get("cube_language_short", resp.get("programming_language", "Native"))
            cube_type = resp.get("cube_type", "General").capitalize()
            is_pos = "PATOLOGIA" in diag or "PATHOLOGY" in diag

            if is_pos:
                self.lbl_verdict_title.config(text="PATHOLOGY DETECTED", fg=COLOR_ACCENT_PATHOLOGY)
                self.lbl_verdict_desc.config(text=f"Classified positive by high-definition inference engine for {resp.get('pathology_name', pathology_name)}.")
            else:
                self.lbl_verdict_title.config(text="NORMAL STUDY", fg=COLOR_ACCENT_NORMAL)
                self.lbl_verdict_desc.config(text=f"Classified as normal anatomical baseline for {resp.get('pathology_name', pathology_name)}.")

            self.cell_conf.config(text=f"{conf * 100.0:.1f}%")
            self.cell_cube.config(text=cube)
            self.cell_type.config(text=f"{lang} • {cube_type}")
            self.cell_lat.config(text=f"{elapsed_ms} ms")

            analysis = resp.get("clinical_analysis", {})
            if analysis:
                parts = [f"{k.replace('_', ' ').capitalize()}: {v}" for k, v in analysis.items()]
                self.lbl_findings.config(text=". ".join(parts[:4]) + ".")
            else:
                self.lbl_findings.config(text=f"512×512 inference computed by {cube} [{lang} • {cube_type}]. Roundtrip: {elapsed_ms} ms.")

            self._log(f"Diagnosis completed by {cube} [{lang} • {cube_type}] in {elapsed_ms} ms. Verdict: {'PATHOLOGY' if is_pos else 'NORMAL'}.")

            # Append to history tree
            verdict_str = "PATHOLOGY" if is_pos else "NORMAL"
            self.tree_history.insert("", 0, values=(
                time.strftime("%H:%M:%S"),
                pathology_name.split(" ")[0],
                verdict_str,
                f"{conf * 100.0:.1f}%",
                f"{cube} ({lang} • {cube_type})"
            ))

        else:
            err = resp.get("error", "Unspecified rejection")
            self.lbl_verdict_title.config(text="REQUEST REJECTED / ERROR", fg=COLOR_ACCENT_PATHOLOGY)
            self.lbl_verdict_desc.config(text=err)
            self.cell_conf.config(text="—")
            self.cell_cube.config(text="—")
            self.cell_type.config(text="—")
            self.cell_lat.config(text=f"{elapsed_ms} ms")
            self._log(f"Rejection: {err}")

    def _handle_response_error(self, err_msg):
        self.btn_execute.config(state="normal", text="Run Distributed Diagnosis")
        self.lbl_verdict_title.config(text="CONNECTION FAILURE / INDETERMINATE", fg=COLOR_ACCENT_INDETERMINATE)
        self.lbl_verdict_desc.config(text=f"Could not reach cluster: {err_msg}")
        self.cell_conf.config(text="—")
        self.cell_cube.config(text="—")
        self.cell_type.config(text="—")
        self.cell_lat.config(text="—")
        self._log(f"Connection error: {err_msg}")


def main():
    root = tk.Tk()
    app = ClinicalDesktopApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
