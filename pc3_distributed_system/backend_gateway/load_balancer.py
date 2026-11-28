"""
AI Cubes Load Balancer & Dynamic Consensus Module
Manages dynamic distribution, routing policies, node health checks, administrative toggles,
and quorum failover consensus across 20 heterogeneous Open AI Cube instances (Python, C++, Go, Rust, Java).
Taxonomy:
  - 10 General Cubes: Universal evaluation across all 10 clinical pathology models.
  - 10 Dedicated Cubes: Specialized native processing for dedicated pathology domains.
"""

import time
import socket
import threading
from typing import Dict, List, Optional, Any, Tuple

ALL_10_MODELS = [
    "MODEL_01_PNEUMONIA",
    "MODEL_02_MELANOMA",
    "MODEL_03_GLIOMA",
    "MODEL_04_RETINOPATHY",
    "MODEL_05_CARCINOMA",
    "MODEL_06_FRACTURE",
    "MODEL_07_COVID19",
    "MODEL_08_TUBERCULOSIS",
    "MODEL_09_CATARACT",
    "MODEL_10_GLAUCOMA"
]

class CubeNode:
    def __init__(self, node_id: str, language: str, language_short: str, cube_type: str,
                 host: str, port: Optional[int], specialized_models: List[str], 
                 transport: str = "TCP_SOCKET", queue_name: Optional[str] = None, weight: int = 1):
        self.node_id = node_id
        self.language = language
        self.language_short = language_short  # "Python", "C++", "Go", "Rust", "Java"
        self.cube_type = cube_type            # "GENERAL" or "DEDICATED"
        self.host = host
        self.port = port
        self.specialized_models = specialized_models
        self.transport = transport            # "TCP_SOCKET" or "AMQP_RABBITMQ"
        self.queue_name = queue_name
        self.weight = weight
        self.is_healthy = True
        self.is_enabled = True                # Administrative toggle state
        self.active_connections = 0
        self.total_requests = 0
        self.last_latency_ms = 0.0
        self.last_heartbeat = time.time()

    @property
    def is_available(self) -> bool:
        return self.is_healthy and self.is_enabled

    def to_dict(self) -> Dict[str, Any]:
        return {
            "node_id": self.node_id,
            "language": self.language,
            "language_short": self.language_short,
            "cube_type": self.cube_type,
            "transport": self.transport,
            "endpoint": f"{self.host}:{self.port}" if self.port else f"amqp://{self.queue_name or 'rabbitmq'}",
            "is_healthy": self.is_healthy,
            "is_enabled": self.is_enabled,
            "is_available": self.is_available,
            "active_connections": self.active_connections,
            "total_requests": self.total_requests,
            "last_latency_ms": round(self.last_latency_ms, 2),
            "specialized_models": self.specialized_models
        }

class AICubesLoadBalancer:
    """
    Intelligent Load Balancer with Model Affinity, Quorum Consensus, and Dynamic Failover.
    Coordinates 20 heterogeneous computing cubes across 5 programming languages.
    """
    def __init__(self):
        self._nodes: Dict[str, CubeNode] = {}
        self._lock = threading.Lock()
        self._round_robin_index = 0
        self._init_default_cluster_nodes()

    def _init_default_cluster_nodes(self):
        # ======================================================================
        # 1. GENERAL PURPOSE CUBES (10 NODES: Universal support for all 10 models)
        # ======================================================================
        # Python General Cubes (AMQP)
        self.register_node(CubeNode(
            node_id="CUBE_GEN_PYTHON_01", language="Python 3.14 (Analytical CNN)",
            language_short="Python", cube_type="GENERAL", host="127.0.0.1", port=None,
            specialized_models=ALL_10_MODELS, transport="AMQP_RABBITMQ", queue_name="cola_modelo_top10"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_GEN_PYTHON_02", language="Python 3.14 (Replica Worker)",
            language_short="Python", cube_type="GENERAL", host="127.0.0.1", port=None,
            specialized_models=ALL_10_MODELS, transport="AMQP_RABBITMQ", queue_name="cola_modelo_top10"
        ))
        # C++ General Cubes (TCP)
        self.register_node(CubeNode(
            node_id="CUBE_GEN_CPP_01", language="C++17 OpenMP SIMD",
            language_short="C++", cube_type="GENERAL", host="127.0.0.1", port=9021,
            specialized_models=ALL_10_MODELS, transport="TCP_SOCKET"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_GEN_CPP_02", language="C++17 OpenMP SIMD",
            language_short="C++", cube_type="GENERAL", host="127.0.0.1", port=9022,
            specialized_models=ALL_10_MODELS, transport="TCP_SOCKET"
        ))
        # Go General Cubes (TCP)
        self.register_node(CubeNode(
            node_id="CUBE_GEN_GO_01", language="Go 1.22 Goroutines",
            language_short="Go", cube_type="GENERAL", host="127.0.0.1", port=9031,
            specialized_models=ALL_10_MODELS, transport="TCP_SOCKET"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_GEN_GO_02", language="Go 1.22 Goroutines",
            language_short="Go", cube_type="GENERAL", host="127.0.0.1", port=9032,
            specialized_models=ALL_10_MODELS, transport="TCP_SOCKET"
        ))
        # Rust General Cubes (TCP)
        self.register_node(CubeNode(
            node_id="CUBE_GEN_RUST_01", language="Rust 2021 Safe Threads",
            language_short="Rust", cube_type="GENERAL", host="127.0.0.1", port=9041,
            specialized_models=ALL_10_MODELS, transport="TCP_SOCKET"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_GEN_RUST_02", language="Rust 2021 Safe Threads",
            language_short="Rust", cube_type="GENERAL", host="127.0.0.1", port=9042,
            specialized_models=ALL_10_MODELS, transport="TCP_SOCKET"
        ))
        # Java General Cubes (TCP)
        self.register_node(CubeNode(
            node_id="CUBE_GEN_JAVA_01", language="Java 25 Virtual Threads",
            language_short="Java", cube_type="GENERAL", host="127.0.0.1", port=9051,
            specialized_models=ALL_10_MODELS, transport="TCP_SOCKET"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_GEN_JAVA_02", language="Java 25 Virtual Threads",
            language_short="Java", cube_type="GENERAL", host="127.0.0.1", port=9052,
            specialized_models=ALL_10_MODELS, transport="TCP_SOCKET"
        ))

        # ======================================================================
        # 2. DEDICATED SPECIALIZED CUBES (10 NODES: Native specialized domains)
        # ======================================================================
        # Python Dedicated Cubes (AMQP)
        self.register_node(CubeNode(
            node_id="CUBE_DED_PYTHON_01", language="Python 3.14 (Pulmonary Spec)",
            language_short="Python", cube_type="DEDICATED", host="127.0.0.1", port=None,
            specialized_models=["MODEL_01_PNEUMONIA", "MODEL_07_COVID19"],
            transport="AMQP_RABBITMQ", queue_name="cola_modeloA"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_DED_PYTHON_02", language="Python 3.14 (Derm/Infectious Spec)",
            language_short="Python", cube_type="DEDICATED", host="127.0.0.1", port=None,
            specialized_models=["MODEL_02_MELANOMA", "MODEL_08_TUBERCULOSIS"],
            transport="AMQP_RABBITMQ", queue_name="cola_modeloB"
        ))
        # C++ Dedicated Cubes (TCP)
        self.register_node(CubeNode(
            node_id="CUBE_DED_CPP_01", language="C++17 OpenMP (Neuro Spec)",
            language_short="C++", cube_type="DEDICATED", host="127.0.0.1", port=9020,
            specialized_models=["MODEL_03_GLIOMA"], transport="TCP_SOCKET"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_DED_CPP_02", language="C++17 OpenMP (Ortho Spec)",
            language_short="C++", cube_type="DEDICATED", host="127.0.0.1", port=9023,
            specialized_models=["MODEL_06_FRACTURE"], transport="TCP_SOCKET"
        ))
        # Go Dedicated Cubes (TCP)
        self.register_node(CubeNode(
            node_id="CUBE_DED_GO_01", language="Go 1.22 (Lens Spec)",
            language_short="Go", cube_type="DEDICATED", host="127.0.0.1", port=9030,
            specialized_models=["MODEL_09_CATARACT"], transport="TCP_SOCKET"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_DED_GO_02", language="Go 1.22 (Optic Nerve Spec)",
            language_short="Go", cube_type="DEDICATED", host="127.0.0.1", port=9033,
            specialized_models=["MODEL_10_GLAUCOMA"], transport="TCP_SOCKET"
        ))
        # Rust Dedicated Cubes (TCP)
        self.register_node(CubeNode(
            node_id="CUBE_DED_RUST_01", language="Rust 2021 (Retina Spec)",
            language_short="Rust", cube_type="DEDICATED", host="127.0.0.1", port=9040,
            specialized_models=["MODEL_04_RETINOPATHY"], transport="TCP_SOCKET"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_DED_RUST_02", language="Rust 2021 (Microvascular Spec)",
            language_short="Rust", cube_type="DEDICATED", host="127.0.0.1", port=9043,
            specialized_models=["MODEL_04_RETINOPATHY"], transport="TCP_SOCKET"
        ))
        # Java Dedicated Cubes (TCP)
        self.register_node(CubeNode(
            node_id="CUBE_DED_JAVA_01", language="Java 25 (Oncology Spec)",
            language_short="Java", cube_type="DEDICATED", host="127.0.0.1", port=9050,
            specialized_models=["MODEL_05_CARCINOMA"], transport="TCP_SOCKET"
        ))
        self.register_node(CubeNode(
            node_id="CUBE_DED_JAVA_02", language="Java 25 (Tissue Spec)",
            language_short="Java", cube_type="DEDICATED", host="127.0.0.1", port=9053,
            specialized_models=["MODEL_05_CARCINOMA"], transport="TCP_SOCKET"
        ))

    def register_node(self, node: CubeNode):
        with self._lock:
            self._nodes[node.node_id] = node

    def toggle_node(self, node_id: str, enabled: Optional[bool] = None) -> bool:
        """Toggles a node ON or OFF administratively."""
        with self._lock:
            if node_id in self._nodes:
                node = self._nodes[node_id]
                if enabled is None:
                    node.is_enabled = not node.is_enabled
                else:
                    node.is_enabled = bool(enabled)
                if not node.is_enabled:
                    node.is_healthy = False
                else:
                    self._check_node_health_unlocked(node)
                return node.is_enabled
            return False

    def toggle_all(self, enabled: bool) -> int:
        """Toggles all nodes ON or OFF simultaneously."""
        with self._lock:
            for node in self._nodes.values():
                node.is_enabled = bool(enabled)
                if not node.is_enabled:
                    node.is_healthy = False
                else:
                    self._check_node_health_unlocked(node)
            return len(self._nodes)

    def _check_node_health_unlocked(self, node: CubeNode) -> bool:
        if not node.is_enabled:
            node.is_healthy = False
            return False
        if node.transport == "AMQP_RABBITMQ":
            node.is_healthy = True
            return True
        if node.transport == "TCP_SOCKET" and node.port:
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.settimeout(0.2)
                s.connect((node.host, node.port))
                s.close()
                node.is_healthy = True
                return True
            except Exception:
                node.is_healthy = False
                return False
        return False

    def check_node_health(self, node_id: str) -> bool:
        node = self._nodes.get(node_id)
        if not node:
            return False
        return self._check_node_health_unlocked(node)

    def select_cube(self, model_id: str, policy: str = "SPECIALIZED_ROUTING") -> Tuple[Optional[CubeNode], bool, str]:
        """
        Selects an available healthy Open AI Cube node with quorum failover consensus.
        Returns: (selected_node, is_failover, routing_note)
        If no compatible nodes are available, returns (None, False, error_reason).
        """
        with self._lock:
            available_nodes = [n for n in self._nodes.values() if self.check_node_health(n.node_id) and n.is_enabled]

            if not available_nodes:
                return None, False, "CLUSTER_OUTAGE: All computing nodes are offline or administratively disabled."

            # Dedicated candidates supporting model_id
            avail_dedicated = [n for n in available_nodes if n.cube_type == "DEDICATED" and model_id in n.specialized_models]
            # General candidates supporting model_id
            avail_general = [n for n in available_nodes if n.cube_type == "GENERAL" and model_id in n.specialized_models]

            if not avail_dedicated and not avail_general:
                return None, False, f"MODEL_UNAVAILABLE: No active dedicated or general cubes support model {model_id}."

            # 1. SPECIALIZED_ROUTING: Dedicated Primary with Quorum General Failover
            if policy == "SPECIALIZED_ROUTING":
                if avail_dedicated:
                    avail_dedicated.sort(key=lambda n: n.active_connections)
                    chosen = avail_dedicated[0]
                    return chosen, False, f"PRIMARY_DEDICATED: Assigned specialized cube {chosen.node_id} ({chosen.language_short})."
                else:
                    # Failover to General Universal Cubes
                    avail_general.sort(key=lambda n: n.active_connections)
                    chosen = avail_general[0]
                    return chosen, True, f"QUORUM_FAILOVER_GENERAL: Dedicated cube unavailable. Rerouted to general universal cube {chosen.node_id} ({chosen.language_short})."

            # 2. LEAST_LOAD: Pick lowest concurrency among all compatible
            if policy == "LEAST_LOAD":
                candidates = avail_dedicated + avail_general
                candidates.sort(key=lambda n: n.active_connections)
                chosen = candidates[0]
                is_fail = (chosen.cube_type == "GENERAL" and not avail_dedicated)
                return chosen, is_fail, f"LEAST_LOAD: Dispatched to {chosen.node_id} ({chosen.language_short} • {chosen.cube_type})."

            # 3. ROUND_ROBIN: Cyclic dispatch among all compatible
            candidates = avail_dedicated + avail_general
            self._round_robin_index = (self._round_robin_index + 1) % len(candidates)
            chosen = candidates[self._round_robin_index]
            is_fail = (chosen.cube_type == "GENERAL" and not avail_dedicated)
            return chosen, is_fail, f"ROUND_ROBIN: Cyclic dispatch to {chosen.node_id} ({chosen.language_short} • {chosen.cube_type})."

    def record_request_start(self, node_id: str):
        with self._lock:
            if node_id in self._nodes:
                self._nodes[node_id].active_connections += 1
                self._nodes[node_id].total_requests += 1

    def record_request_end(self, node_id: str, latency_ms: float):
        with self._lock:
            if node_id in self._nodes:
                node = self._nodes[node_id]
                node.active_connections = max(0, node.active_connections - 1)
                node.last_latency_ms = latency_ms

    def get_cluster_status(self) -> Dict[str, Any]:
        with self._lock:
            nodes_list = []
            available_count = 0
            for nid, node in self._nodes.items():
                if node.is_enabled and node.transport == "TCP_SOCKET":
                    self.check_node_health(nid)
                elif not node.is_enabled:
                    node.is_healthy = False
                
                if node.is_available:
                    available_count += 1
                nodes_list.append(node.to_dict())

            return {
                "total_nodes": len(self._nodes),
                "available_nodes": available_count,
                "quorum_alive": (available_count > 0),
                "nodes": nodes_list
            }

GLOBAL_LOAD_BALANCER = AICubesLoadBalancer()
