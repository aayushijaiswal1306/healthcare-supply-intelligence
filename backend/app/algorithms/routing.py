from typing import List, Optional, Dict, Any, Set
import networkx as nx
from sqlalchemy.orm import Session
from app.models.models import TransportationRoute, Facility


def build_route_graph(db: Session, blocked_route_ids: Optional[Set[int]] = None) -> nx.Graph:
    """Build an undirected weighted graph of healthcare facilities and active routes."""
    blocked = blocked_route_ids or set()
    G = nx.Graph()
    facilities = db.query(Facility).all()
    for f in facilities:
        G.add_node(f.id, name=f.name, code=f.code)

    routes = db.query(TransportationRoute).all()
    for r in routes:
        if r.is_blocked or r.id in blocked:
            continue
        G.add_edge(
            r.source_facility_id,
            r.target_facility_id,
            route_id=r.id,
            distance_km=r.distance_km,
            travel_time_days=r.travel_time_days,
        )
    return G


def find_shortest_path(
    db: Session,
    source_id: int,
    target_id: int,
    blocked_route_ids: Optional[Set[int]] = None,
) -> Dict[str, Any]:
    """
    Find shortest path by travel_time_days using Dijkstra's algorithm.
    Explicitly reports if no route is available.
    """
    G = build_route_graph(db, blocked_route_ids)
    if source_id not in G or target_id not in G:
        return {
            "feasible": False,
            "reason": "Source or target facility not found in network.",
            "path_ids": [],
            "path_names": [],
            "total_travel_days": None,
            "total_distance_km": None,
            "is_alternative": False,
        }

    if source_id == target_id:
        return {
            "feasible": True,
            "path_ids": [source_id],
            "path_names": [G.nodes[source_id]["name"]],
            "total_travel_days": 0.0,
            "total_distance_km": 0.0,
            "is_alternative": False,
        }

    try:
        path_ids = nx.dijkstra_path(G, source_id, target_id, weight="travel_time_days")
        total_days = 0.0
        total_dist = 0.0
        for i in range(len(path_ids) - 1):
            edge = G[path_ids[i]][path_ids[i + 1]]
            total_days += edge["travel_time_days"]
            total_dist += edge["distance_km"]

        # Check if direct route existed in unblocked graph
        full_G = build_route_graph(db, set())
        is_alternative = full_G.has_edge(source_id, target_id) and not G.has_edge(source_id, target_id)

        return {
            "feasible": True,
            "path_ids": path_ids,
            "path_names": [G.nodes[nid]["name"] for nid in path_ids],
            "total_travel_days": round(total_days, 2),
            "total_distance_km": round(total_dist, 2),
            "is_alternative": is_alternative,
            "reason": "Alternative multi-hop route selected due to blocked primary connection."
            if is_alternative
            else "Optimal shortest path available.",
        }
    except nx.NetworkXNoPath:
        return {
            "feasible": False,
            "reason": "No available route: all connecting paths are blocked.",
            "path_ids": [],
            "path_names": [],
            "total_travel_days": None,
            "total_distance_km": None,
            "is_alternative": False,
        }
