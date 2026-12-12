"""Illustrative unweighted connectivity graph, not a radio simulation."""
from collections import deque

def path(graph, start, goal):
    queue = deque([(start,)])
    seen = {start}
    while queue:
        route = queue.popleft()
        if route[-1] == goal:
            return route
        for neighbor in graph.get(route[-1], []):
            if neighbor not in seen:
                seen.add(neighbor)
                queue.append(route + (neighbor,))
    return None

if __name__ == '__main__':
    for label, graph in [('Direct', {'D4':['GCS','D3'], 'D3':['GCS']}), ('Relay', {'D4':['D3'], 'D3':['GCS']}), ('Partition', {'D4':[]})]:
        route = path(graph, 'D4', 'GCS')
        print(label, ':', ' -> '.join(route) if route else 'Buffer locally')
