"""
Generates publication-quality architecture and sequence diagrams for the PC3 Technical Report.
Outputs:
  - fig4_system_architecture.png: Complete multi-language distributed architecture.
  - fig5_protocol_sequence.png: End-to-end communication sequence across sockets, RabbitMQ, and databases.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "figures"))
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams['font.family'] = 'DejaVu Sans'

def generate_system_architecture():
    fig, ax = plt.subplots(figsize=(18, 9.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')

    # Background
    fig.patch.set_facecolor('#ffffff')

    # Title
    ax.text(50, 96.5, "DISTRIBUTED SYSTEM ARCHITECTURE: MIDDLEWARE & MULTI-LANGUAGE CLUSTERING", 
            ha='center', va='center', fontsize=16, fontweight='bold', color='#0f172a')
    ax.text(50, 93.2, "Decoupled Central Gateway, RabbitMQ Middleware, Multi-Language Cubes, and Multi-Database Persistence", 
            ha='center', va='center', fontsize=10.5, color='#475569')

    # -------------------------------------------------------------------------
    # Tier 1: Client Terminals (x: 2 to 18)
    # -------------------------------------------------------------------------
    rect_t1 = patches.FancyBboxPatch((2, 8), 16, 80, boxstyle="round,pad=0.8,rounding_size=1.5",
                                     facecolor='#f8fafc', edgecolor='#cbd5e1', linewidth=1.5)
    ax.add_patch(rect_t1)
    ax.text(10, 84.5, "TIER 1: CLIENTS", ha='center', va='center', fontsize=11, fontweight='bold', color='#1e293b')
    ax.text(10, 81.8, "Presentation Layer", ha='center', va='center', fontsize=8.8, color='#64748b')

    c_boxes = [
        ("Web Workstation\n(Native HTTP 8080)", 60, '#3b82f6', '#eff6ff'),
        ("PC Desktop Client\n(Python Tkinter / Java)", 39, '#6366f1', '#eef2ff'),
        ("Android Client\n(Kotlin Coroutines)", 18, '#8b5cf6', '#f5f3ff')
    ]
    for title, y, border_col, bg_col in c_boxes:
        box = patches.FancyBboxPatch((3.5, y), 13, 14, boxstyle="round,pad=0.4,rounding_size=1.2",
                                     facecolor=bg_col, edgecolor=border_col, linewidth=1.4)
        ax.add_patch(box)
        ax.text(10, y + 7, title, ha='center', va='center', fontsize=9.2, fontweight='bold', color='#0f172a')

    # -------------------------------------------------------------------------
    # Tier 2: Central Gateway & Dynamic Load Balancer (x: 21 to 37)
    # -------------------------------------------------------------------------
    rect_t2 = patches.FancyBboxPatch((21, 8), 16, 80, boxstyle="round,pad=0.8,rounding_size=1.5",
                                     facecolor='#f0fdf4', edgecolor='#86efac', linewidth=1.5)
    ax.add_patch(rect_t2)
    ax.text(29, 84.5, "TIER 2: GATEWAY", ha='center', va='center', fontsize=11, fontweight='bold', color='#166534')
    ax.text(29, 81.8, "Ingestion & Balancing", ha='center', va='center', fontsize=8.8, color='#15803d')

    gw_boxes = [
        ("TCP Socket Server\n(Port 9000, Thread-Pool)", 60, '#22c55e', '#ffffff'),
        ("Native HTTP Server\n(Port 8080, Stream REST)", 39, '#22c55e', '#ffffff'),
        ("Intelligent Balancer\n(Affinity / RR / Least-Load)", 18, '#16a34a', '#dcfce7')
    ]
    for title, y, border_col, bg_col in gw_boxes:
        box = patches.FancyBboxPatch((22.5, y), 13, 14, boxstyle="round,pad=0.4,rounding_size=1.2",
                                     facecolor=bg_col, edgecolor=border_col, linewidth=1.4)
        ax.add_patch(box)
        ax.text(29, y + 7, title, ha='center', va='center', fontsize=9.2, fontweight='bold', color='#14532d')

    # Arrows Tier 1 -> Tier 2
    ax.annotate("", xy=(21, 67), xytext=(16.5, 67), arrowprops=dict(arrowstyle="->", color='#3b82f6', lw=1.8))
    ax.annotate("", xy=(21, 46), xytext=(16.5, 46), arrowprops=dict(arrowstyle="->", color='#6366f1', lw=1.8))
    ax.annotate("", xy=(21, 25), xytext=(16.5, 25), arrowprops=dict(arrowstyle="->", color='#8b5cf6', lw=1.8))

    # -------------------------------------------------------------------------
    # Tier 3: Messaging Middleware & Security (x: 40 to 56)
    # -------------------------------------------------------------------------
    rect_t3 = patches.FancyBboxPatch((40, 8), 16, 80, boxstyle="round,pad=0.8,rounding_size=1.5",
                                     facecolor='#fff7ed', edgecolor='#fdba74', linewidth=1.5)
    ax.add_patch(rect_t3)
    ax.text(48, 84.5, "TIER 3: MIDDLEWARE", ha='center', va='center', fontsize=11, fontweight='bold', color='#9a3412')
    ax.text(48, 81.8, "AMQP Broker & Security", ha='center', va='center', fontsize=8.8, color='#c2410c')

    mid_boxes = [
        ("Security Worker\nToken Validation (C#/Py)\nQueue: cola_validacion", 60, '#f59e0b', '#ffffff'),
        ("RabbitMQ 3.12 Broker\nAMQP 0-9-1 Transport\nTask & RPC Queues", 39, '#ea580c', '#ffffff'),
        ("Persistence Worker\nAsync Logging Dispatch\nQueue: cola_persistencia", 18, '#c2410c', '#ffedd5')
    ]
    for title, y, border_col, bg_col in mid_boxes:
        box = patches.FancyBboxPatch((41.5, y), 13, 14, boxstyle="round,pad=0.4,rounding_size=1.2",
                                     facecolor=bg_col, edgecolor=border_col, linewidth=1.4)
        ax.add_patch(box)
        ax.text(48, y + 7, title, ha='center', va='center', fontsize=8.8, fontweight='bold', color='#431407')

    # Arrows Tier 2 <-> Tier 3
    ax.annotate("", xy=(40, 67), xytext=(35.5, 67), arrowprops=dict(arrowstyle="<->", color='#f59e0b', lw=1.8))
    ax.annotate("", xy=(40, 46), xytext=(35.5, 46), arrowprops=dict(arrowstyle="<->", color='#ea580c', lw=1.8))
    ax.annotate("", xy=(40, 25), xytext=(35.5, 25), arrowprops=dict(arrowstyle="->", color='#c2410c', lw=1.8))

    # -------------------------------------------------------------------------
    # Tier 4: Distributed AI Compute Cubes (x: 59 to 78) - AT LEFT OF TIER 5
    # -------------------------------------------------------------------------
    rect_t4 = patches.FancyBboxPatch((59, 8), 19, 80, boxstyle="round,pad=0.8,rounding_size=1.5",
                                     facecolor='#f8fafc', edgecolor='#cbd5e1', linewidth=1.5)
    ax.add_patch(rect_t4)
    ax.text(68.5, 84.5, "TIER 4: AI COMPUTE CUBES", ha='center', va='center', fontsize=11, fontweight='bold', color='#1e293b')
    ax.text(68.5, 81.8, "Multi-Language Processing Engines", ha='center', va='center', fontsize=8.8, color='#64748b')

    cube_rows = [
        ("Python Cubes (2 Gen + 2 Ded)\nAMQP RPC · Pulmonary & Dermatology", 69, '#3b82f6', '#eff6ff'),
        ("C++17 OpenMP Cubes (2 Gen + 2 Ded)\nTCP Sockets · SIMD Glioma & Fracture", 54.5, '#0ea5e9', '#f0f9ff'),
        ("Go 1.22 Cubes (2 Gen + 2 Ded)\nTCP Sockets · Goroutines Lens Pathology", 40, '#10b981', '#ecfdf5'),
        ("Rust 2021 Cubes (2 Gen + 2 Ded)\nTCP Sockets · Safe Threads Retinopathy", 25.5, '#f59e0b', '#fffbeb'),
        ("Java 25 Cubes (2 Gen + 2 Ded)\nTCP Sockets · ThreadPool Breast Carcinoma", 11, '#ec4899', '#fdf2f8')
    ]
    for title, y, border_col, bg_col in cube_rows:
        box = patches.FancyBboxPatch((60.5, y), 16, 11, boxstyle="round,pad=0.4,rounding_size=1.0",
                                     facecolor=bg_col, edgecolor=border_col, linewidth=1.3)
        ax.add_patch(box)
        ax.text(68.5, y + 5.5, title, ha='center', va='center', fontsize=8.4, fontweight='bold', color='#0f172a')

    # Arrows Tier 3 / Tier 2 -> Tier 4
    # AMQP dispatch from RabbitMQ to Python Cubes
    ax.annotate("", xy=(59, 74.5), xytext=(54.5, 52), arrowprops=dict(arrowstyle="<->", color='#3b82f6', lw=1.8))
    # TCP socket dispatch from Gateway/Balancer to native sockets (C++, Go, Rust, Java)
    ax.annotate("", xy=(59, 60), xytext=(54.5, 46), arrowprops=dict(arrowstyle="->", color='#0ea5e9', lw=1.6))
    ax.annotate("", xy=(59, 45.5), xytext=(54.5, 43), arrowprops=dict(arrowstyle="->", color='#10b981', lw=1.6))
    ax.annotate("", xy=(59, 31), xytext=(54.5, 38), arrowprops=dict(arrowstyle="->", color='#f59e0b', lw=1.6))
    ax.annotate("", xy=(59, 16.5), xytext=(54.5, 33), arrowprops=dict(arrowstyle="->", color='#ec4899', lw=1.6))

    # -------------------------------------------------------------------------
    # Tier 5: Multi-Database Distributed Persistence (x: 81 to 98) - AT RIGHT OF TIER 4
    # -------------------------------------------------------------------------
    rect_t5 = patches.FancyBboxPatch((81, 8), 17, 80, boxstyle="round,pad=0.8,rounding_size=1.5",
                                     facecolor='#f0f9ff', edgecolor='#7dd3fc', linewidth=1.5)
    ax.add_patch(rect_t5)
    ax.text(89.5, 84.5, "TIER 5: PERSISTENCE", ha='center', va='center', fontsize=11, fontweight='bold', color='#0369a1')
    ax.text(89.5, 81.8, "Multi-Engine Database Storage", ha='center', va='center', fontsize=8.8, color='#0284c7')

    db_boxes = [
        ("MariaDB 10.11 (Security)\nClient Access Tokens\nPathology Model Definitions\nAuth Audit Trail", 60, '#f59e0b', '#ffffff'),
        ("PostgreSQL 15 (Diagnostics)\nClinical Inference Records\nDiagnostic History\nMulti-Tenant Session Logs", 39, '#0284c7', '#ffffff'),
        ("SQLite 3 (Telemetry)\nNode Heartbeat Logs\nCluster Concurrency Metrics\nLocal Process Cache", 18, '#64748b', '#ffffff')
    ]
    for title, y, border_col, bg_col in db_boxes:
        box = patches.FancyBboxPatch((82.5, y), 14, 15, boxstyle="round,pad=0.4,rounding_size=1.2",
                                     facecolor=bg_col, edgecolor=border_col, linewidth=1.4)
        ax.add_patch(box)
        ax.text(89.5, y + 7.5, title, ha='center', va='center', fontsize=8.6, fontweight='bold', color='#0f172a')

    # Arrows Tier 4 / Tier 3 -> Tier 5
    # From Tier 3 Security Worker to MariaDB (direct clean arrow, top)
    ax.annotate("", xy=(81, 67.5), xytext=(78, 67.5), arrowprops=dict(arrowstyle="<->", color='#f59e0b', lw=1.8, ls='--'))
    # From Tier 4 Compute Cubes to PostgreSQL (inference commit flow from Cubes to DB1)
    ax.annotate("", xy=(81, 46.5), xytext=(78, 46.5), arrowprops=dict(arrowstyle="->", color='#0284c7', lw=1.8))
    # From Tier 3 Persistence Worker to SQLite / Telemetry
    ax.annotate("", xy=(81, 25.5), xytext=(78, 25.5), arrowprops=dict(arrowstyle="->", color='#64748b', lw=1.8))

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig4_system_architecture.png")
    plt.savefig(path, dpi=300)
    plt.close()
    print(f"[✓] Generated: {path}")

def generate_sequence_diagram():
    fig, ax = plt.subplots(figsize=(14, 8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    fig.patch.set_facecolor('#ffffff')

    ax.text(50, 96, "END-TO-END COMMUNICATION PROTOCOL SEQUENCE", 
            ha='center', va='center', fontsize=15, fontweight='bold', color='#0f172a')
    ax.text(50, 92.5, "Client Sockets, Cryptographic Validation, RabbitMQ AMQP Dispatch, and Multi-Database Persistence", 
            ha='center', va='center', fontsize=10, color='#475569')

    # Lifelines
    actors = [
        ("Client Terminal\n(Web / Desktop / Mob)", 12),
        ("Central Gateway\n(Sockets Broker)", 32),
        ("MariaDB Worker\n(Security Auth)", 50),
        ("RabbitMQ\n(Middleware Bus)", 68),
        ("AI Cube Worker\n(Multi-Language)", 85)
    ]

    for label, x in actors:
        box = patches.FancyBboxPatch((x - 7.5, 82), 15, 6.5, boxstyle="round,pad=0.5,rounding_size=1",
                                     facecolor='#f1f5f9', edgecolor='#94a3b8', linewidth=1.2)
        ax.add_patch(box)
        ax.text(x, 85.25, label, ha='center', va='center', fontsize=8.5, fontweight='bold', color='#1e293b')
        ax.plot([x, x], [10, 82], color='#cbd5e1', linestyle='--', linewidth=1.2)

    # Sequence Messages
    steps = [
        (12, 32, 75, "1. Connect TCP/HTTP (payload + token + session_id)", '#2563eb', True),
        (32, 50, 68, "2. Validate client auth_token (RPC request)", '#d97706', True),
        (50, 32, 61, "3. Return VALIDATED / ACTIVE (MariaDB BD2)", '#d97706', False),
        (32, 68, 54, "4. Publish Task to Queue (cola_modelo_top10)", '#ea580c', True),
        (68, 85, 47, "5. Consume Payload (Specialized Cube Worker)", '#16a34a', True),
        (85, 85, 41, "   [Analytical CNN Inference: Conv2D -> Pool -> Dense]", '#0f172a', None),
        (85, 68, 35, "6. Publish Diagnostic Result (cola_respuestas)", '#16a34a', False),
        (68, 32, 28, "7. Reply to Gateway (correlation_id matching)", '#ea580c', False),
        (32, 32, 22, "   [Async Commit to PostgreSQL BD1 diagnostic_history]", '#0284c7', None),
        (32, 12, 15, "8. Send JSON Verdict to Client (TCP frame / HTTP 200)", '#2563eb', False)
    ]

    for x1, x2, y, text, color, is_forward in steps:
        if is_forward is None:
            box = patches.FancyBboxPatch((x1 - 12, y - 2), 24, 4.2, boxstyle="round,pad=0.3,rounding_size=0.8",
                                         facecolor='#f8fafc', edgecolor=color, linewidth=1, linestyle=':')
            ax.add_patch(box)
            ax.text(x1, y, text, ha='center', va='center', fontsize=8, color=color, fontweight='bold')
        else:
            ls = '-' if is_forward else '--'
            ax.annotate("", xy=(x2, y), xytext=(x1, y),
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.5, linestyle=ls))
            mid_x = (x1 + x2) / 2
            ax.text(mid_x, y + 1.8, text, ha='center', va='bottom', fontsize=8.2, fontweight='bold', color=color)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig5_protocol_sequence.png")
    plt.savefig(path, dpi=300)
    plt.close()
    print(f"[✓] Generated: {path}")

if __name__ == "__main__":
    generate_system_architecture()
    generate_sequence_diagram()
