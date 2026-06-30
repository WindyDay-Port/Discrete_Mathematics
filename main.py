import sys
import os
import pickle
import networkx as nx
import matplotlib.pyplot as plt
from graph_core import Graph
from algorithms import bfs, dfs, shortest_path, is_bipartite
from converters import adj_list_to_matrix, matrix_to_adj_list, adj_list_to_edge_list, edge_list_to_adj_list
from algorithms import prim, prim_steps, kruskal, kruskal_steps, ford_fulkerson, ford_fulkerson_steps, fleury_steps
from algorithms import hierholzer, hierholzer_steps

def draw_graph(graph, title="Graph", highlight_edges=None, visited=None, current=None, start_node=None):
    G = nx.DiGraph() if graph.directed else nx.Graph()
    G.add_nodes_from(graph.vertices)
    for u in graph.adj_list:
        for v, w in graph.adj_list[u]:
            G.add_edge(u, v, weight=w)

    pos = nx.spring_layout(G, seed=42) 

    plt.clf()

    node_colors = []
    for n in G.nodes():
        if start_node and n == start_node:
            node_colors.append("orange")
        elif current and n == current:
            node_colors.append("red")
        elif visited and n in visited:
            node_colors.append("lightgreen")
        else:
            node_colors.append("lightblue")

    edge_colors = []
    for u, v in G.edges():
        if highlight_edges and ((u, v) in highlight_edges or (v, u) in highlight_edges):
            edge_colors.append("red")
        else:
            edge_colors.append("gray")

    nx.draw(
        G,
        pos,
        with_labels=True,
        node_color=node_colors,
        edge_color=edge_colors,
        node_size=900,
        width=2,
        arrows=graph.directed
    )

    edge_labels = {(u, v): d['weight'] for u, v, d in G.edges(data=True)}
    nx.draw_networkx_edge_labels(G, pos, edge_labels=edge_labels)

    plt.title(title)
    plt.pause(2)


def save_graph(graph, filename):
    with open(filename, 'wb') as f:
        pickle.dump((graph.adj_list, graph.directed), f)

def load_graph(filename):
    with open(filename, 'rb') as f:
        adj_list, directed = pickle.load(f)
    g = Graph(directed)
    g.adj_list = adj_list
    g.vertices = set(adj_list.keys())
    for u in adj_list:
        for v, w in adj_list[u]:
            g.vertices.add(v)
    return g

def print_help():
    print("Commands:")
    print("  add <u> <v> [weight]         - add an edge (weight default 1)")
    print("  directed <true/false>        - set directed mode")
    print("  show                         - show current graph (print)")
    print("  draw                         - draw graph using matplotlib")
    print("  bfs <start>                  - BFS traversal")
    print("  dfs <start>                  - DFS traversal")
    print("  dijkstra <start> <target>    - shortest path")
    print("  prim <start>                 - find the minimum spanning tree")
    print("  kruskal <start>              - find the minimum spanning tree using Kruskal")
    print("  maxflow <source> <sink>      - find Maximum Flow using Ford-Fulkerson")
    print("  fleury <start>               - find an Euler path/circuit using Fleury")
    print("  hierholzer <start>           - find an Euler path/circuit using Hierholzer")
    print("  bipartite                    - check if graph is bipartite")
    print("  convert matrix               - show adjacency matrix")
    print("  convert edgelist             - show edge list")
    print("  save <filename>              - save graph to file")
    print("  load <filename>              - load graph from file")
    print("  help                         - show this help")
    print("  quit                         - exit")

def main():
    graph = Graph(directed=False)
    plt.ion()
    print("Graph CLI started. Type 'help' for commands.")
    while True:
        try:
            line = input("> ").strip()
            if not line:
                continue
            parts = line.split()
            cmd = parts[0].lower()

            if cmd == "quit" or cmd == "exit":
                break

            elif cmd == "help":
                print_help()

            elif cmd == "add":
                if len(parts) < 3:
                    print("Usage: add <u> <v> [weight]")
                    continue
                u = parts[1]
                v = parts[2]
                w = float(parts[3]) if len(parts) > 3 else 1
                graph.add_edge(u, v, w)
                print(f"Added edge {u} - {v} (weight {w})")

            elif cmd == "directed":
                if len(parts) < 2:
                    print("Usage: directed <true/false>")
                    continue
                val = parts[1].lower()
                if val in ('true', '1', 'yes'):
                    graph.directed = True
                else:
                    graph.directed = False
                print(f"Directed mode set to {graph.directed}")

            elif cmd == "show":
                print("Vertices:", sorted(graph.vertices))
                print("Adjacency list:")
                for u in sorted(graph.adj_list.keys()):
                    print(f"  {u}: {graph.adj_list[u]}")

            elif cmd == "draw":
                if not graph.vertices:
                    print("Graph is empty.")
                else:
                    draw_graph(graph)

            elif cmd == "bfs":
                if len(parts) < 2:
                    print("Usage: bfs <start>")
                    continue
                start = parts[1]
                if start not in graph.vertices:
                    print(f"Vertex {start} not found.")
                    continue
                order = bfs(graph, start)
                print("BFS order:", order)

            elif cmd == "dfs":
                if len(parts) < 2:
                    print("Usage: dfs <start>")
                    continue
                start = parts[1]
                if start not in graph.vertices:
                    print(f"Vertex {start} not found.")
                    continue
                order = dfs(graph, start)
                print("DFS order:", order)

            elif cmd == "dijkstra":
                if len(parts) < 3:
                    print("Usage: dijkstra <start> <target>")
                    continue
                start, target = parts[1], parts[2]
                if start not in graph.vertices or target not in graph.vertices:
                    print("Start or target not found.")
                    continue
                path, dist = shortest_path(graph, start, target)
                if path is None:
                    print("No path found.")
                else:
                    print(f"Shortest path: {' -> '.join(path)} (distance {dist})")

            elif cmd == "bipartite":
                result = is_bipartite(graph)
                print("Is bipartite:", result)

            elif cmd == "convert":
                if len(parts) < 2:
                    print("Usage: convert <matrix|edgelist>")
                    continue
                target = parts[1].lower()
                if target == "matrix":
                    matrix, vertices = adj_list_to_matrix(graph.adj_list)
                    print("Adjacency matrix (vertices:", vertices, ")")
                    for row in matrix:
                        print(row)
                elif target == "edgelist":
                    edges = adj_list_to_edge_list(graph.adj_list)
                    print("Edge list:")
                    for e in edges:
                        print(e)
                else:
                    print("Unknown convert target. Use 'matrix' or 'edgelist'.")

            elif cmd == "save":
                if len(parts) < 2:
                    print("Usage: save <filename>")
                    continue
                filename = parts[1]
                save_graph(graph, filename)
                print(f"Graph saved to {filename}")

            elif cmd == "load":
                if len(parts) < 2:
                    print("Usage: load <filename>")
                    continue
                filename = parts[1]
                if not os.path.exists(filename):
                    print("File not found.")
                    continue
                try:
                    graph = load_graph(filename)
                    print(f"Graph loaded from {filename}")
                except Exception as e:
                    print("Error loading file:", e)

            elif cmd == "prim":
                if len(parts) < 2:
                    print("Usage: prim <start>")
                    continue

                start = parts[1]

                steps = prim_steps(graph, start)

                print("Prim steps:")

                visited = set()

                if not steps:
                    print("Prim failed: no steps (check graph / start node)")
                    continue

                for i, step in enumerate(steps):

                    print(f"Step {i+1}: {step}")

                    highlight = [(u, v) for u, v, w in step]

                    new_nodes = set()
                    for u, v, w in step:
                        new_nodes.add(u)
                        new_nodes.add(v)

                    u, v, w = step[-1]
                    current = v

                    visited.update(new_nodes)

                    draw_graph(
                        graph,
                        title=f"Step {i+1}",
                        highlight_edges=highlight,
                        visited=visited,
                        current=current,
                        start_node=start
                    )
            elif cmd == "kruskal":
                steps = kruskal_steps(graph)
                print("Kruskal steps:")
                visited = set()

                if not steps:
                    print("Kruskal failed: no steps (check graph)")
                    continue

                for i, step in enumerate(steps):
                    print(f"Step {i+1}: {step}")
                    highlight = [(u, v) for u, v, w in step]

                    new_nodes = set()
                    for u, v, w in step:
                        new_nodes.add(u)
                        new_nodes.add(v)

                    u, v, w = step[-1]
                    current = v
                    visited.update(new_nodes)

                    draw_graph(
                        graph,
                        title=f"Kruskal - Step {i+1}",
                        highlight_edges=highlight,
                        visited=visited,
                        current=current
                    )
            elif cmd == "maxflow":
                if len(parts) < 3:
                    print("Usage: maxflow <source> <sink>")
                    continue
                source, sink = parts[1], parts[2]
                if source not in graph.vertices or sink not in graph.vertices:
                    print("Source or sink vertex not found.")
                    continue

                steps = ford_flow_steps = ford_fulkerson_steps(graph, source, sink)
                print(f"Ford-Fulkerson steps from {source} to {sink}:")
                
                if not steps:
                    print("No path found or Max Flow is 0.")
                    continue

                for i, (path, path_flow, current_max) in enumerate(steps):
                    print(f"Step {i+1}: Path = {' -> '.join(path)} | Flow added = {path_flow} | Total Flow = {current_max}")
                    
                    # Chuyển đổi đường đi thành danh sách các cặp cạnh để highlight màu đỏ trên hình
                    highlight = [(path[j], path[j+1]) for j in range(len(path)-1)]
                    
                    draw_graph(
                        graph, 
                        title=f"Ford-Fulkerson - Step {i+1} (+{path_flow})", 
                        highlight_edges=highlight, 
                        visited=set(path), 
                        start_node=source,
                        current=sink
                    )
                
                print(f"\n[SUCCESS] Maximum Flow from {source} to {sink} is: {ford_fulkerson(graph, source, sink)}")

            elif cmd == "fleury":
                start = parts[1] if len(parts) >= 2 else None

                try:
                    steps = fleury_steps(graph, start)
                except ValueError as e:
                    print("Fleury failed:", e)
                    continue

                print("Fleury steps:")
                if not steps:
                    print("No Euler path found.")
                    continue

                for step in steps:
                    u, v, w = step["edge"]
                    bridge_text = "bridge" if step["is_bridge"] else "not bridge"
                    print(
                        f"Step {step['step']}: choose edge {u} - {v} "
                        f"(weight {w}, {bridge_text}) | "
                        f"Path: {' -> '.join(step['path'])} | "
                        f"Remaining edges: {step['remaining_edges']}"
                    )

                    highlight = [(a, b) for a, b, _ in step["used_edges"]]
                    draw_graph(
                        graph,
                        title=f"Fleury - Step {step['step']}",
                        highlight_edges=highlight,
                        visited=set(step["path"]),
                        current=v,
                        start_node=step["path"][0]
                    )

                final_path = steps[-1]["path"]
                print(f"\n[SUCCESS] Euler path/circuit: {' -> '.join(final_path)}")

            elif cmd == "hierholzer":
                start = parts[1] if len(parts) >= 2 else None

                try:
                    steps = hierholzer_steps(graph, start)
                except ValueError as e:
                    print("Hierholzer failed:", e)
                    continue

                print("Hierholzer steps:")
                if not steps:
                    print("No Euler path found.")
                    continue

                for step in steps:
                    u, v, w = step["edge"]
                    print(
                        f"Step {step['step']}: traverse edge {u} - {v} "
                        f"(weight {w}) | "
                        f"Stack: {' -> '.join(step['stack'])} | "
                        f"Remaining edges: {step['remaining_edges']}"
                    )

                    highlight = [(a, b) for a, b, _ in step["used_edges"]]
                    draw_graph(
                        graph,
                        title=f"Hierholzer - Step {step['step']}",
                        highlight_edges=highlight,
                        visited=set(step["path"]),
                        current=step["current_vertex"],
                        start_node=step["path"][0]
                    )

                final_path = step.get("final_path") or hierholzer(graph, start)[0]
                print(f"\n[SUCCESS] Euler path/circuit: {' -> '.join(final_path)}")

            else:
                print("Unknown command. Type 'help'.")

        except KeyboardInterrupt:
            print("\nExiting.")
            break
        except Exception as e:
            print("Error:", e)

if __name__ == "__main__":
    main()
