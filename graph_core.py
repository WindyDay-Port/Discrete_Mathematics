class Graph:
    def __init__(self, directed=False):
        self.directed = directed
        self.adj_list = {}   # dict: vertex -> list of (neighbor, weight)
        self.vertices = set()

    def add_vertex(self, v):
        if v not in self.vertices:
            self.vertices.add(v)
            self.adj_list.setdefault(v, [])

    def add_edge(self, u, v, weight=1):
        self.add_vertex(u)
        self.add_vertex(v)
        self.adj_list[u].append((v, weight))
        if not self.directed:
            self.adj_list[v].append((u, weight))

    def get_vertices(self):
        return list(self.vertices)

    def get_edges(self):
        edges = []
        seen = set()
        for u in self.adj_list:
            for v, w in self.adj_list[u]:
                if not self.directed:
                    if (u, v) in seen or (v, u) in seen:
                        continue
                    seen.add((u, v))
                edges.append((u, v, w))
        return edges

    def get_adj_list(self):
        return self.adj_list

    def get_adj_matrix(self):
        # Trả về ma trận kề dạng dict của dict (hoặc list nếu đỉnh là số)
        vertices = sorted(self.vertices)
        index = {v: i for i, v in enumerate(vertices)}
        n = len(vertices)
        matrix = [[0] * n for _ in range(n)]
        for u in self.adj_list:
            for v, w in self.adj_list[u]:
                matrix[index[u]][index[v]] = w
        return matrix, vertices

    def get_edge_list(self):
        return self.get_edges()

    def to_undirected(self):
        if self.directed:
            # Tạo bản sao vô hướng (giữ nguyên trọng số, nếu có cạnh hai chiều thì lấy trung bình? thường thì giữ nguyên)
            new_g = Graph(directed=False)
            for u in self.adj_list:
                for v, w in self.adj_list[u]:
                    new_g.add_edge(u, v, w)
            return new_g
        else:
            return self

    @classmethod
    def from_adj_list(cls, adj_list, directed=False):
        g = cls(directed)
        for u, neighbors in adj_list.items():
            for v, w in neighbors:
                g.add_edge(u, v, w)
        return g

    @classmethod
    def from_adj_matrix(cls, matrix, vertex_labels=None, directed=False):
        n = len(matrix)
        if vertex_labels is None:
            vertex_labels = list(range(n))
        g = cls(directed)
        for i in range(n):
            for j in range(n):
                if matrix[i][j] != 0:
                    g.add_edge(vertex_labels[i], vertex_labels[j], matrix[i][j])
        return g

    @classmethod
    def from_edge_list(cls, edge_list, directed=False):
        g = cls(directed)
        for u, v, w in edge_list:
            g.add_edge(u, v, w)
        return g
