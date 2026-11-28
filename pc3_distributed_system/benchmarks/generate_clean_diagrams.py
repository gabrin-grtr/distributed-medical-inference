"""
Clean, Publication-Grade Architecture and Protocol Sequence Diagram Generator.
Decouples layers semantically:
  1. Presentation Layer (Clients)
  2. Gateway & Load Balancing Layer
  3. Middleware & Security Layer
  4. Heterogeneous AI Compute Layer
  5. Multi-Database Persistence Layer
Eliminates text clutter, overlapping lines, and verbose labels.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUTPUT_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "docs", "figures"))
os.makedirs(OUTPUT_DIR, exist_ok=True)

plt.rcParams['font.family'] = 'DejaVu Sans'

def generate_clean_architecture():
    fig, ax = plt.subplots(figsize=(15, 9.5), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    fig.patch.set_facecolor('#ffffff')

    # Main Header
    ax.text(50, 97, "AI CUBES: HETEROGENEOUS DISTRIBUTED SYSTEM ARCHITECTURE", 
            ha='center', va='center', fontsize=15, fontweight='bold', color='#0f172a')
    ax.text(50, 93.8, "Decoupled Layered Architecture Across Sockets, RabbitMQ AMQP, Multi-Language Cubes, and Distributed Databases", 
            ha='center', va='center', fontsize=9.5, color='#475569')

    # 5 Semantic Tier Background Containers
    tiers = [
        ("TIER 1: CLIENT PRESENTATION", 2, 78, 96, 12, '#f8fafc', '#cbd5e1', '#334155'),
        ("TIER 2: GATEWAY & LOAD BALANCING", 2, 59, 96, 15, '#f0fdf4', '#86efac', '#166534'),
        ("TIER 3: MESSAGING MIDDLEWARE & SECURITY", 2, 40, 96, 15, '#fff7ed', '#fdba74', '#9a3412'),
        ("TIER 4: HETEROGENEOUS AI COMPUTE CUBES", 2, 20, 96, 16, '#eff6ff', '#93c5fd', '#1e40af'),
        ("TIER 5: MULTI-ENGINE PERSISTENCE", 2, 2, 96, 14, '#faf5ff', '#d8b4fe', '#6b21a8')
    ]

    for title, x, y, w, h, bg, border, title_col in tiers:
        bg_box = patches.FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.5,rounding_size=1.2",
                                        facecolor=bg, edgecolor=border, linewidth=1.2)
        ax.add_patch(bg_box)
        ax.text(x + 2, y + h - 2.2, title, ha='left', va='center', fontsize=8, fontweight='bold', color=title_col)

    # -------------------------------------------------------------------------
    # TIER 1: Clients (3 Boxes)
    # -------------------------------------------------------------------------
    clients = [
        ("Web Workstation", "HTTP/1.1 · Port 8080", 18),
        ("Desktop Clinical App", "Raw TCP · Port 9000", 50),
        ("Android Mobile App", "Raw TCP · Port 9000", 82)
    ]
    for name, sub, cx in clients:
        box = patches.FancyBboxPatch((cx - 12, 80), 24, 7, boxstyle="round,pad=0.4,rounding_size=0.8",
                                    facecolor='#ffffff', edgecolor='#94a3b8', linewidth=1.2)
        ax.add_patch(box)
        ax.text(cx, 84.3, name, ha='center', va='center', fontsize=8.5, fontweight='bold', color='#0f172a')
        ax.text(cx, 81.8, sub, ha='center', va='center', fontsize=7.2, color='#64748b')

    # -------------------------------------------------------------------------
    # TIER 2: Gateway & Balancer (3 Boxes)
    # -------------------------------------------------------------------------
    gateways = [
        ("Native HTTP Socket Server", "Port 8080 · Streaming", 18),
        ("Intelligent Load Balancer", "Specialized · Round-Robin · Least-Load", 50),
        ("Raw TCP Sockets Server", "Port 9000 · Framing", 82)
    ]
    for name, sub, gx in gateways:
        box = patches.FancyBboxPatch((gx - 13, 61), 26, 9.5, boxstyle="round,pad=0.4,rounding_size=0.8",
                                    facecolor='#ffffff', edgecolor='#22c55e', linewidth=1.2)
        ax.add_patch(box)
        ax.text(gx, 67, name, ha='center', va='center', fontsize=8.5, fontweight='bold', color='#14532d')
        ax.text(gx, 63.5, sub, ha='center', va='center', fontsize=7.2, color='#15803d')

    # Vertical Connectors Tier 1 -> Tier 2
    ax.annotate("", xy=(18, 70.5), xytext=(18, 80), arrowprops=dict(arrowstyle="->", color='#3b82f6', lw=1.5))
    ax.annotate("", xy=(50, 70.5), xytext=(50, 80), arrowprops=dict(arrowstyle="->", color='#6366f1', lw=1.5))
    ax.annotate("", xy=(82, 70.5), xytext=(82, 80), arrowprops=dict(arrowstyle="->", color='#8b5cf6', lw=1.5))

    # Horizontal connection inside Gateway
    ax.annotate("", xy=(37, 65.5), xytext=(31, 65.5), arrowprops=dict(arrowstyle="<->", color='#16a34a', lw=1.2))
    ax.annotate("", xy=(63, 65.5), xytext=(69, 65.5), arrowprops=dict(arrowstyle="<->", color='#16a34a', lw=1.2))

    # -------------------------------------------------------------------------
    # TIER 3: Middleware & Security (2 Boxes)
    # -------------------------------------------------------------------------
    mid_boxes = [
        ("RabbitMQ Message Broker", "AMQP 0-9-1 · Port 5672 · 4 Dedicated Queues", 33),
        ("Client Security Validator", "Token Auth · C# Worker Process", 67)
    ]
    for name, sub, mx in mid_boxes:
        box = patches.FancyBboxPatch((mx - 15, 42), 30, 9.5, boxstyle="round,pad=0.4,rounding_size=0.8",
                                    facecolor='#ffffff', edgecolor='#ea580c', linewidth=1.2)
        ax.add_patch(box)
        ax.text(mx, 48, name, ha='center', va='center', fontsize=8.5, fontweight='bold', color='#9a3412')
        ax.text(mx, 44.5, sub, ha='center', va='center', fontsize=7.2, color='#c2410c')

    # Gateway -> Middleware Connectors
    ax.annotate("", xy=(33, 51.5), xytext=(45, 61), arrowprops=dict(arrowstyle="<->", color='#ea580c', lw=1.4))
    ax.annotate("", xy=(67, 51.5), xytext=(55, 61), arrowprops=dict(arrowstyle="<->", color='#d97706', lw=1.4))

    # -------------------------------------------------------------------------
    # TIER 4: Heterogeneous AI Compute Cubes (5 Boxes)
    # -------------------------------------------------------------------------
    cubes = [
        ("Python AI Cubes", "Node 01 & 02 · AMQP", 11),
        ("C++ OpenMP Cube", "TCP Port 9020 · SIMD", 30.5),
        ("Go Goroutines Cube", "TCP Port 9030 · Concurrency", 50),
        ("Rust Threaded Cube", "TCP Port 9040 · Safe Threads", 69.5),
        ("Java Virtual Cube", "TCP Port 9050 · ThreadPool", 89)
    ]
    for name, sub, cx in cubes:
        box = patches.FancyBboxPatch((cx - 8.5, 22), 17, 10.5, boxstyle="round,pad=0.4,rounding_size=0.8",
                                    facecolor='#ffffff', edgecolor='#2563eb', linewidth=1.2)
        ax.add_patch(box)
        ax.text(cx, 28.5, name, ha='center', va='center', fontsize=7.8, fontweight='bold', color='#1e3a8a')
        ax.text(cx, 25, sub, ha='center', va='center', fontsize=6.8, color='#3b82f6')

    # Middleware -> Cubes Connectors
    ax.annotate("", xy=(11, 32.5), xytext=(25, 42), arrowprops=dict(arrowstyle="<->", color='#2563eb', lw=1.3))
    ax.annotate("", xy=(30.5, 32.5), xytext=(31, 42), arrowprops=dict(arrowstyle="<->", color='#0284c7', lw=1.3))
    ax.annotate("", xy=(50, 32.5), xytext=(38, 42), arrowprops=dict(arrowstyle="<->", color='#16a34a', lw=1.3))
    ax.annotate("", xy=(69.5, 32.5), xytext=(42, 42), arrowprops=dict(arrowstyle="<->", color='#d97706', lw=1.3))
    ax.annotate("", xy=(89, 32.5), xytext=(45, 42), arrowprops=dict(arrowstyle="<->", color='#9333ea', lw=1.3))

    # -------------------------------------------------------------------------
    # TIER 5: Multi-Engine Persistence (3 Databases)
    # -------------------------------------------------------------------------
    dbs = [
        ("PostgreSQL (BD1)", "Port 5432 · Diagnostic History", 20),
        ("MariaDB (BD2)", "Port 3306 · Security Tokens", 50),
        ("SQLite (BD3)", "Local POSIX · Node Telemetry", 80)
    ]
    for name, sub, dx in dbs:
        box = patches.FancyBboxPatch((dx - 13, 3.5), 26, 9, boxstyle="round,pad=0.4,rounding_size=0.8",
                                    facecolor='#ffffff', edgecolor='#7e22ce', linewidth=1.2)
        ax.add_patch(box)
        ax.text(dx, 9, name, ha='center', va='center', fontsize=8.5, fontweight='bold', color='#581c87')
        ax.text(dx, 5.8, sub, ha='center', va='center', fontsize=7.2, color='#7e22ce')

    # Persistence connections
    ax.annotate("", xy=(20, 12.5), xytext=(20, 22), arrowprops=dict(arrowstyle="<-", color='#7e22ce', lw=1.3, ls='--'))
    ax.annotate("", xy=(50, 12.5), xytext=(67, 42), arrowprops=dict(arrowstyle="<->", color='#d97706', lw=1.3, ls='--'))
    ax.annotate("", xy=(80, 12.5), xytext=(80, 22), arrowprops=dict(arrowstyle="<-", color='#7e22ce', lw=1.3, ls='--'))

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig4_system_architecture.png")
    plt.savefig(path, dpi=300)
    plt.close()
    print(f"[✓] Generated clean architecture diagram: {path}")

def generate_clean_sequence():
    fig, ax = plt.subplots(figsize=(13, 8), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis('off')
    fig.patch.set_facecolor('#ffffff')

    ax.text(50, 96.5, "DISTRIBUTED COMMUNICATION PROTOCOL SEQUENCE", 
            ha='center', va='center', fontsize=14, fontweight='bold', color='#0f172a')
    ax.text(50, 93.2, "Clean Protocol Tokens Across Sockets, Authentication, RabbitMQ Queuing, and Persistence", 
            ha='center', va='center', fontsize=9.5, color='#475569')

    # Lifeline actors
    actors = [
        ("Client Terminal", 12),
        ("Gateway Broker", 32),
        ("Security Worker", 51),
        ("RabbitMQ Middleware", 70),
        ("AI Compute Cube", 88)
    ]

    for label, x in actors:
        box = patches.FancyBboxPatch((x - 8, 83), 16, 6, boxstyle="round,pad=0.4,rounding_size=0.8",
                                    facecolor='#f8fafc', edgecolor='#94a3b8', linewidth=1.2)
        ax.add_patch(box)
        ax.text(x, 86, label, ha='center', va='center', fontsize=8, fontweight='bold', color='#1e293b')
        ax.plot([x, x], [8, 83], color='#cbd5e1', linestyle='--', linewidth=1.2)

    # Clean, concise protocol steps
    steps = [
        (12, 32, 76, "CONNECT (Token, Session ID)", '#2563eb', True),
        (32, 51, 69, "AUTH_CHECK (Client ID, Token)", '#d97706', True),
        (51, 32, 62, "AUTH_STATUS: VALIDATED", '#d97706', False),
        (32, 70, 55, "TASK_PUBLISH (Queue: top10)", '#ea580c', True),
        (70, 88, 48, "TASK_INGEST (Consumer Prefetch)", '#16a34a', True),
        (88, 88, 42, "[Analytical Forward Pass: Conv2D -> Dense]", '#0f172a', None),
        (88, 70, 36, "RESULT_POST (Queue: replies)", '#16a34a', False),
        (70, 32, 29, "RPC_RESOLVE (Correlation Token)", '#ea580c', False),
        (32, 32, 23, "[Async Commit: PostgreSQL History]", '#7e22ce', None),
        (32, 12, 16, "VERDICT_FRAME (JSON Result)", '#2563eb', False)
    ]

    for x1, x2, y, text, color, is_forward in steps:
        if is_forward is None:
            box = patches.FancyBboxPatch((x1 - 13, y - 2), 26, 4, boxstyle="round,pad=0.3,rounding_size=0.6",
                                        facecolor='#f8fafc', edgecolor=color, linewidth=1, linestyle=':')
            ax.add_patch(box)
            ax.text(x1, y, text, ha='center', va='center', fontsize=7.5, color=color, fontweight='bold')
        else:
            ls = '-' if is_forward else '--'
            ax.annotate("", xy=(x2, y), xytext=(x1, y),
                        arrowprops=dict(arrowstyle="->", color=color, lw=1.5, linestyle=ls))
            mid_x = (x1 + x2) / 2
            ax.text(mid_x, y + 1.6, text, ha='center', va='bottom', fontsize=7.5, fontweight='bold', color=color)

    plt.tight_layout()
    path = os.path.join(OUTPUT_DIR, "fig5_protocol_sequence.png")
    plt.savefig(path, dpi=300)
    plt.close()
    print(f"[✓] Generated clean sequence diagram: {path}")

if __name__ == "__main__":
    generate_clean_architecture()
    generate_clean_sequence()
