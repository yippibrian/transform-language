"""Whole graph oracle. Vertices are never identified across panels."""
from collections import defaultdict


def expand(leaves, seams):
    graph = defaultdict(set)

    def edge(a, b):
        graph[a].add(b)
        graph[b].add(a)

    for i, edges in enumerate(leaves):
        for u, v in edges:
            edge((i, u), (i, v))
    for i, mode in enumerate(seams):
        if mode == "overlay":
            pairs = zip(range(4), range(4))
        elif mode == "join":
            pairs = [(2, 0), (3, 1)]
        elif mode == "reverse_join":
            pairs = [(2, 1), (3, 0)]
        else:
            raise ValueError(mode)
        for u, v in pairs:
            edge((i, u), (i+1, v))
    last = len(leaves)-1
    ports = [(0, 0), (0, 1), (last, 2), (last, 3)]
    result = []
    for start in ports:
        reached = {start}
        todo = [start]
        while todo:
            for dest in graph[todo.pop()]:
                if dest not in reached:
                    reached.add(dest)
                    todo.append(dest)
        result.append(next(i for i, v in enumerate(ports) if v in reached))
    # Renumber first occurrences without using the production encoder.
    keys = list(dict.fromkeys(result))
    return tuple(keys.index(x) for x in result)


def planar_join(left, right):
    """Independent traversal of two explicit panels; separate seam vertices."""
    width = len(left)//2
    ports = [(0,i) for i in range(width)] + [(1,i) for i in range(width,2*width)]
    graph = defaultdict(set)

    def edge(a,b):
        graph[a].add(b)
        graph[b].add(a)

    for side,word in enumerate((left,right)):
        for i in range(2*width):
            for j in range(i):
                if word[i] == word[j]:
                    edge((side,i),(side,j))
    for i in range(width):
        edge((0,width+i),(1,i))
    result = []
    for start in ports:
        reached = {start}
        todo = [start]
        while todo:
            for dest in graph[todo.pop()]:
                if dest not in reached:
                    reached.add(dest)
                    todo.append(dest)
        result.append(next(i for i,v in enumerate(ports) if v in reached))
    keys = list(dict.fromkeys(result))
    return tuple(keys.index(x) for x in result)
