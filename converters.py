def adj_list_to_matrix(adj_list, vertices=None):
    if vertices is None:
        vertices = sorted(adj_list.keys())
    index = {v: i for i, v in enumerate(vertices)}
    n = len(vertices)
    matrix = [[0] * n for _ in range(n)]
    for u in adj_list:
        for v, w in adj_list[u]:
            matrix[index[u]][index[v]] = w
    return matrix, vertices

def matrix_to_adj_list(matrix, vertex_labels=None):
    n = len(matrix)
    if vertex_labels is None:
        vertex_labels = list(range(n))
    adj_list = {vertex_labels[i]: [] for i in range(n)}
    for i in range(n):
        for j in range(n):
            if matrix[i][j] != 0:
                adj_list[vertex_labels[i]].append((vertex_labels[j], matrix[i][j]))
    return adj_list

def adj_list_to_edge_list(adj_list):
    edge_list = []
    seen = set()
    for u in adj_list:
        for v, w in adj_list[u]:
            if (u, v) not in seen:
                edge_list.append((u, v, w))
                seen.add((u, v))
    return edge_list

def edge_list_to_adj_list(edge_list):
    adj_list = {}
    for u, v, w in edge_list:
        adj_list.setdefault(u, []).append((v, w))
        # Đối với đồ thị vô hướng, cần thêm cả chiều ngược lại khi chuyển, nhưng để đơn giản, hàm này chỉ tạo danh sách kề theo chiều đã cho.
        # Tuy nhiên, nếu edge_list đã bao gồm cả hai chiều, thì ok.
    return adj_list
