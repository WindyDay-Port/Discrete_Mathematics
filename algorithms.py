from collections import deque
import heapq

def bfs(graph, start):
    visited = set()
    queue = deque([start])
    order = []
    visited.add(start)
    while queue:
        vertex = queue.popleft()
        order.append(vertex)
        for neighbor, _ in graph.adj_list.get(vertex, []):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append(neighbor)
    return order

def dfs(graph, start):
    visited = set()
    stack = [start]
    order = []
    while stack:
        vertex = stack.pop()
        if vertex not in visited:
            visited.add(vertex)
            order.append(vertex)
            
            for neighbor, _ in reversed(graph.adj_list.get(vertex, [])):
                if neighbor not in visited:
                    stack.append(neighbor)
    return order

def dijkstra(graph, start, target=None):
    # Trả về (distances, predecessors)
    distances = {v: float('inf') for v in graph.vertices}
    distances[start] = 0
    prev = {v: None for v in graph.vertices}
    pq = [(0, start)]
    visited = set()

    while pq:
        dist_u, u = heapq.heappop(pq)
        if u in visited:
            continue
        visited.add(u)
        if target is not None and u == target:
            break
        for v, w in graph.adj_list.get(u, []):
            if v not in visited:
                new_dist = dist_u + w
                if new_dist < distances[v]:
                    distances[v] = new_dist
                    prev[v] = u
                    heapq.heappush(pq, (new_dist, v))

    return distances, prev

def shortest_path(graph, start, target):
    distances, prev = dijkstra(graph, start, target)
    if distances[target] == float('inf'):
        return None, float('inf')
    path = []
    cur = target
    while cur is not None:
        path.append(cur)
        cur = prev[cur]
    path.reverse()
    return path, distances[target]

def is_bipartite(graph):
    color = {}
    vertices = graph.vertices
    for v in vertices:
        if v not in color:
            color[v] = 0
            queue = deque([v])
            while queue:
                u = queue.popleft()
                for neighbor, _ in graph.adj_list.get(u, []):
                    if neighbor not in color:
                        color[neighbor] = 1 - color[u]
                        queue.append(neighbor)
                    elif color[neighbor] == color[u]:
                        return False
    return True



# THUẬT TOÁN PRIM
def prim(graph, start):
    visited = set()
    pq = []
    mst = []

    visited.add(start)

    # đẩy cạnh từ start
    for v, w in graph.adj_list[start]:
        heapq.heappush(pq, (w, start, v))

    while pq:
        w, u, v = heapq.heappop(pq)

        if v in visited:
            continue

        visited.add(v)
        mst.append((u, v, w))

        for to, weight in graph.adj_list[v]:
            if to not in visited:
                heapq.heappush(pq, (weight, v, to))

    return mst
    

def prim_steps(graph, start):
    visited = set()
    pq = []
    mst = []
    steps = []

    visited.add(start)

    # đưa cạnh của start vào heap
    for v, w in graph.adj_list[start]:
        heapq.heappush(pq, (w, start, v))

    while pq:
        w, u, v = heapq.heappop(pq)

        if v in visited:
            continue

        visited.add(v)
        mst.append((u, v, w))

        #  lưu từng bước (QUAN TRỌNG)
        steps.append(list(mst))

        # thêm cạnh mới
        for to, weight in graph.adj_list[v]:
            if to not in visited:
                heapq.heappush(pq, (weight, v, to))

    return steps

# THUẬT TOÁN KRUSKAL
class DisjointSet:
    def __init__(self, vertices):
        self.parent = {v: v for v in vertices}
        self.rank = {v: 0 for v in vertices}

    def find(self, v):
        if self.parent[v] != v:
            self.parent[v] = self.find(self.parent[v])
        return self.parent[v]

    def union(self, u, v):
        root_u = self.find(u)
        root_v = self.find(v)

        if root_u == root_v:
            return False

        if self.rank[root_u] < self.rank[root_v]:
            self.parent[root_u] = root_v
        elif self.rank[root_u] > self.rank[root_v]:
            self.parent[root_v] = root_u
        else:
            self.parent[root_v] = root_u
            self.rank[root_u] += 1

        return True


def kruskal(graph):
    ds = DisjointSet(graph.vertices)
    mst = []

    # Kruskal sắp xếp toàn bộ cạnh theo trọng số tăng dần
    edges = sorted(graph.get_edges(), key=lambda edge: edge[2])

    for u, v, w in edges:
        # Nếu thêm cạnh không tạo chu trình thì chọn cạnh đó
        if ds.union(u, v):
            mst.append((u, v, w))

        # Cây khung nhỏ nhất của n đỉnh có tối đa n - 1 cạnh
        if len(mst) == len(graph.vertices) - 1:
            break

    return mst


def kruskal_steps(graph):
    ds = DisjointSet(graph.vertices)
    mst = []
    steps = []

    edges = sorted(graph.get_edges(), key=lambda edge: edge[2])

    for u, v, w in edges:
        if ds.union(u, v):
            mst.append((u, v, w))
            # Lưu từng bước sau khi chọn được 1 cạnh hợp lệ
            steps.append(list(mst))

        if len(mst) == len(graph.vertices) - 1:
            break

    return steps


# THUẬT TOÁN FORD-FULKERSON (EDMONDS-KARP)
def _bfs_ford_fulkerson(graph, source, sink, parent, residual_capacity):
    visited = set()
    queue = deque([source])
    visited.add(source)

    while queue:
        u = queue.popleft()

        for v, _ in graph.adj_list.get(u, []):
            # Nếu chưa thăm và năng lực thông qua còn lại (residual capacity) > 0
            if v not in visited and residual_capacity[(u, v)] > 0:
                queue.append(v)
                visited.add(v)
                parent[v] = u
                if v == sink:
                    return True
    return False


def ford_fulkerson(graph, source, sink):
        # Khởi tạo ma trận năng lực thông qua còn lại (Residual Capacity)
    residual_capacity = {}
    
    # Thiết lập năng lực ban đầu dựa trên trọng số các cạnh của đồ thị
    for u in graph.vertices:
        for v, w in graph.adj_list.get(u, []):
            residual_capacity[(u, v)] = w
            if (v, u) not in residual_capacity:
                residual_capacity[(v, u)] = 0  # Cạnh ngược ban đầu bằng 0

    parent = {}
    max_flow = 0

    # Lặp khi nào còn tìm được đường đi tăng luồng từ source đến sink
    while _bfs_ford_fulkerson(graph, source, sink, parent, residual_capacity):
        # 1. Tìm năng lực thông qua nhỏ nhất trên đường đi vừa tìm được
        path_flow = float('inf')
        s = sink
        while s != source:
            path_flow = min(path_flow, residual_capacity[(parent[s], s)])
            s = parent[s]

        # 2. Cập nhật lại năng lực thông qua còn lại của các cạnh
        v = sink
        while v != source:
            u = parent[v]
            residual_capacity[(u, v)] -= path_flow  # Trừ cạnh xuôi
            residual_capacity[(v, u)] += path_flow  # Cộng cạnh ngược
            v = parent[v]

        max_flow += path_flow

    return max_flow


def ford_fulkerson_steps(graph, source, sink):
    residual_capacity = {}
    for u in graph.vertices:
        for v, w in graph.adj_list.get(u, []):
            residual_capacity[(u, v)] = w
            if (v, u) not in residual_capacity:
                residual_capacity[(v, u)] = 0

    parent = {}
    max_flow = 0
    steps = []  # Lưu lịch sử từng bước dạng: (đường_đi, lượng_luồng_tăng, tổng_luồng_hiện_tại)

    while _bfs_ford_fulkerson(graph, source, sink, parent, residual_capacity):
        path_flow = float('inf')
        s = sink
        path = []
        
        while s != source:
            path.append(s)
            path_flow = min(path_flow, residual_capacity[(parent[s], s)])
            s = parent[s]
        path.append(source)
        path.reverse()  # Đảo ngược lại để ra thứ tự từ source -> sink

        v = sink
        while v != source:
            u = parent[v]
            residual_capacity[(u, v)] -= path_flow
            residual_capacity[(v, u)] += path_flow
            v = parent[v]

        max_flow += path_flow
        # Lưu lại thông tin bước này
        steps.append((path, path_flow, max_flow))

    return steps


# THUẬT TOÁN FLEURY
def _nonzero_degree_vertices(adj):
    return [v for v, neighbors in adj.items() if len(neighbors) > 0]


def _reachable_count(adj, start):
    visited = set()
    stack = [start]

    while stack:
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        for v, _ in adj.get(u, []):
            if v not in visited:
                stack.append(v)

    return len(visited)


def _remove_undirected_edge(adj, u, v):
    removed_weight = None

    for i, (neighbor, weight) in enumerate(adj.get(u, [])):
        if neighbor == v:
            removed_weight = weight
            adj[u].pop(i)
            break

    for i, (neighbor, _) in enumerate(adj.get(v, [])):
        if neighbor == u:
            adj[v].pop(i)
            break

    return removed_weight


def _is_bridge(adj, u, v):
    if len(adj.get(u, [])) <= 1:
        return True

    count_before = _reachable_count(adj, u)
    weight = _remove_undirected_edge(adj, u, v)
    count_after = _reachable_count(adj, u)

    if weight is not None:
        adj[u].append((v, weight))
        adj[v].append((u, weight))

    return count_after < count_before


def _copy_undirected_adj(graph):
    return {v: list(graph.adj_list.get(v, [])) for v in graph.vertices}


def check_euler_undirected(graph):
    if graph.directed:
        return False, "Chuong trinh nay chi ap dung cho do thi vo huong.", []

    adj = _copy_undirected_adj(graph)
    active_vertices = _nonzero_degree_vertices(adj)
    if not active_vertices:
        return False, "Do thi khong co canh nen khong co duong di Euler de tim.", []

    visited = set()
    stack = [active_vertices[0]]
    while stack:
        u = stack.pop()
        if u in visited:
            continue
        visited.add(u)
        for v, _ in adj.get(u, []):
            if v not in visited:
                stack.append(v)

    if any(v not in visited for v in active_vertices):
        return False, "Do thi khong lien thong neu bo qua cac dinh bac 0.", []

    odd_vertices = [v for v in graph.vertices if len(graph.adj_list.get(v, [])) % 2 == 1]
    if len(odd_vertices) == 0:
        return True, "Do thi co chu trinh Euler vi tat ca dinh deu co bac chan.", odd_vertices
    if len(odd_vertices) == 2:
        return True, "Do thi co duong di Euler vi co dung 2 dinh bac le.", odd_vertices

    return False, f"Do thi khong co duong di Euler vi co {len(odd_vertices)} dinh bac le.", odd_vertices


def _choose_fleury_start(graph, start, odd_vertices):
    if start is not None:
        if start not in graph.vertices:
            raise ValueError(f"Dinh bat dau {start} khong ton tai.")
        if len(odd_vertices) == 2 and start not in odd_vertices:
            raise ValueError("Do thi co 2 dinh bac le, Fleury phai bat dau tu mot dinh bac le.")
        if len(graph.adj_list.get(start, [])) == 0:
            raise ValueError("Dinh bat dau khong co canh nao.")
        return start

    if len(odd_vertices) == 2:
        return sorted(odd_vertices)[0]

    return sorted(_nonzero_degree_vertices(graph.adj_list))[0]


def fleury_steps(graph, start=None):
    is_euler, message, odd_vertices = check_euler_undirected(graph)
    if not is_euler:
        raise ValueError(message)

    current = _choose_fleury_start(graph, start, odd_vertices)
    adj = _copy_undirected_adj(graph)
    path = [current]
    used_edges = []
    steps = []
    total_edges = len(graph.get_edges())

    while len(used_edges) < total_edges:
        neighbors = list(adj.get(current, []))
        chosen = None
        chosen_is_bridge = False

        for neighbor, weight in neighbors:
            bridge = _is_bridge(adj, current, neighbor)
            if not bridge:
                chosen = (neighbor, weight)
                chosen_is_bridge = False
                break
            if chosen is None:
                chosen = (neighbor, weight)
                chosen_is_bridge = True

        if chosen is None:
            raise ValueError("Khong the tiep tuc Fleury: dinh hien tai khong con canh hop le.")

        next_vertex, weight = chosen
        _remove_undirected_edge(adj, current, next_vertex)
        used_edges.append((current, next_vertex, weight))
        path.append(next_vertex)

        steps.append({
            "step": len(used_edges),
            "edge": (current, next_vertex, weight),
            "is_bridge": chosen_is_bridge,
            "path": list(path),
            "used_edges": list(used_edges),
            "remaining_edges": total_edges - len(used_edges),
        })

        current = next_vertex

    return steps


def fleury(graph, start=None):
    steps = fleury_steps(graph, start)
    if not steps:
        return [], []
    return steps[-1]["path"], steps[-1]["used_edges"]


# ============================================================
# THUẬT TOÁN HIERHOLZER
# Tìm đường đi / chu trình Euler bằng thuật toán Hierholzer.
# Hiệu quả hơn Fleury: O(E) thay vì O(E²).
# Ý tưởng:
#   - Dùng stack để duyệt các cạnh (DFS), xóa cạnh khi đi qua.
#   - Khi đỉnh hiện tại không còn cạnh nào, lùi lại (backtrack)
#     và thêm đỉnh đó vào chu trình.
#   - Kết quả thu được (đảo ngược) chính là đường đi / chu trình Euler.
# ============================================================

def _choose_hierholzer_start(graph, start, odd_vertices):
    """Chọn đỉnh bắt đầu cho Hierholzer (tương tự Fleury)."""
    if start is not None:
        if start not in graph.vertices:
            raise ValueError(f"Dinh bat dau {start} khong ton tai.")
        if len(odd_vertices) == 2 and start not in odd_vertices:
            raise ValueError(
                "Do thi co 2 dinh bac le, Hierholzer phai bat dau tu mot dinh bac le."
            )
        if len(graph.adj_list.get(start, [])) == 0:
            raise ValueError("Dinh bat dau khong co canh nao.")
        return start

    if len(odd_vertices) == 2:
        return sorted(odd_vertices)[0]

    return sorted(_nonzero_degree_vertices(graph.adj_list))[0]


def hierholzer(graph, start=None):
    """Trả về (đường đi Euler, danh sách cạnh đã dùng)."""
    steps = hierholzer_steps(graph, start)
    if not steps:
        return [], []
    final_step = steps[-1]
    return final_step["final_path"], final_step["used_edges"]


def hierholzer_steps(graph, start=None):
    """
    Trả về danh sách các bước của thuật toán Hierholzer để trực quan hóa.
    Mỗi bước ghi nhận khi một cạnh được duyệt qua (traverse).
    Bước cuối cùng chứa thêm 'final_path' — đường đi / chu trình Euler hoàn chỉnh.
    """
    # Kiểm tra điều kiện Euler (dùng lại hàm check chung)
    is_euler, message, odd_vertices = check_euler_undirected(graph)
    if not is_euler:
        raise ValueError(message)

    # Chọn đỉnh bắt đầu
    current = _choose_hierholzer_start(graph, start, odd_vertices)

    # Tạo bản sao danh sách kề để thao tác (xóa cạnh khi duyệt)
    adj = _copy_undirected_adj(graph)

    stack = [current]       # Stack duyệt
    circuit = []            # Lưu chu trình (xây ngược)
    used_edges = []         # Các cạnh đã duyệt qua
    steps = []              # Lưu từng bước để trực quan hóa
    total_edges = len(graph.get_edges())

    while stack:
        v = stack[-1]

        if adj.get(v, []):
            # Còn cạnh chưa duyệt → đi tiếp
            neighbor, weight = adj[v][0]

            # Xóa cạnh (vô hướng: xóa cả 2 chiều)
            _remove_undirected_edge(adj, v, neighbor)

            # Đẩy đỉnh kế tiếp vào stack
            stack.append(neighbor)

            # Ghi nhận cạnh đã dùng
            used_edges.append((v, neighbor, weight))

            # Lưu bước trực quan hóa
            steps.append({
                "step": len(used_edges),
                "edge": (v, neighbor, weight),
                "action": "traverse",
                "current_vertex": neighbor,
                "stack": list(stack),
                "circuit": list(circuit),
                "path": list(stack),
                "used_edges": list(used_edges),
                "remaining_edges": total_edges - len(used_edges),
                "final_path": None,
            })
        else:
            # Không còn cạnh → lùi lại (backtrack), thêm đỉnh vào chu trình
            circuit.append(stack.pop())

    # Đảo ngược circuit để ra đường đi / chu trình Euler đúng thứ tự
    final_path = list(reversed(circuit))

    # Cập nhật bước cuối cùng với đường đi hoàn chỉnh
    if steps:
        steps[-1]["final_path"] = final_path

    return steps
