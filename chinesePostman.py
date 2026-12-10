from copy import deepcopy
from heapq import heappop, heappush, heapify

graph2 = {
    "TH1": [("J1", 0.11)],
    "TH2": [("J11", 0.16)],
    "TH3": [("J7", 0.53)],
    "J1": [("TH1", 0.11), ("J2", 0.19), ("J10", 1.02)],
    "J2": [("J1", 0.19), ("J3", 0.23), ("J10", 1.35)],
    "J3": [("J2", 0.23), ("J4", 0.69), ("J4", 3.11)],
    "J4": [("J3", 0.69), ("J3", 3.11), ("J5", 1.29), ("J8", 1.91)],
    "J5": [("J6", 0.44), ("J11", 0.76), ("J4", 1.29)],
    "J6": [("J7", 1.62), ("J5", 0.44), ("J11", 0.22)],
    "J7": [("TH3", 0.53), ("J9", 1.79), ("J8", 1.2), ("J6", 1.62)],
    "J8": [("J7", 1.2), ("J9", 0.69), ("J4", 1.91)],
    "J9": [("J7", 1.79), ("J10", 0.45), ("J8", 0.69)],
    "J10": [("J9", 0.45), ("J1", 1.02), ("J2", 1.35)],
    "J11": [("TH2", 0.16), ("J6", 0.22), ("J5", 0.76)],
}


def shortestDistances(graph, start):
    distances = {point: float("inf") for point in graph}
    prevVisits = {point: None for point in graph}
    distances[start] = 0
    pQueue = [(0, start)]
    heapify(pQueue)
    visited = set()

    while pQueue:
        curDistance, curPoint = heappop(pQueue)
        if curPoint in visited:
            continue
        visited.add(curPoint)
        
        for neighbor, weight in graph[curPoint]:
            tempDist = curDistance + weight
            # undo float/binary decimal shenanigan workaround
            if tempDist/100 < distances[neighbor]:
                distances[neighbor] = tempDist/100
                prevVisits[neighbor] = curPoint
                heappush(pQueue, (tempDist, neighbor))

    return distances, prevVisits

def reconstructPath(prevVisits, finish):
    if not prevVisits[finish]:
        return [finish]
    curPoint = finish
    path = []
    while curPoint is not None:
        path.append(curPoint)
        curPoint = prevVisits[curPoint]
    path.reverse()
    return path

def shortestPath(graph, start, end):
    distances, prevVisits = shortestDistances(graph, start)
    distance = distances[end]
    path = reconstructPath(prevVisits, end)
    return distance, path


def getAllOdds(graph):
    oddVertices = []
    for vertex in graph:
        if len(graph.get(vertex)) % 2 != 0:
            oddVertices.append(vertex)
    return oddVertices

def generatePairings(vertices, vcount, start, groupings):
    
    if start == vcount:
        grouping = []
        for i in range(0, vcount, 2):
            grouping.append((vertices[i], vertices[i+1]))
        groupings.append(grouping)
        
    for i in range(start+1, vcount):
        temp = vertices[start+1]
        vertices[start+1] = vertices[i]
        vertices[i] = temp

        generatePairings(vertices, vcount, start+2, groupings)

        temp = vertices[start+1]
        vertices[start+1] = vertices[i]
        vertices[i] = temp

def findShortestGroupingOfPairs(groupings, distances):
    # TODO replace 1000 with max weight calculation
    shortest = 100000
    shortestPairs = {}
    curG = 0
    for grouping in groupings:
        curG += 1
        dist = 0
        for pair in grouping:
            # more float/binary decimal shenanigan workarounds
            dist += distances[pair[0]][pair[1]]*100
            if dist/100 >= shortest:
                break
        if dist/100 < shortest:
            shortest = dist/100
            shortestPairs = grouping

    return shortestPairs

def removeEdge(graph, u, v):
    for edge in graph[u]:
        if edge[0] == v:
            weight = edge[1]
            graph[u].remove(edge)
            if len(graph[u]) == 0:
                del graph[u]
            break
    for edge in graph[v]:
        if edge[0] == u:
            graph[v].remove(edge)
            if len(graph[v]) == 0:
                del graph[v]
            break
    return weight

def addEdge(graph, u, v, weight):
    edges = graph.get(u, [])
    edges.append((v, weight*100))
    graph[u] = edges


def nodeOptions(node, graph):
    options = []
    for vertex in graph:
        for edge in graph[vertex]:
            if vertex == node:
                options.append(edge[0])
            elif edge[0] == node:
                options.append(vertex)
    return sorted(options)

def isBridge(point, dest, graph):
    graphCopy = deepcopy(graph)

    start = dest
    removeEdge(graphCopy, point, dest)

    stack = []
    visited = set()
    while True:
        if start not in stack:
            stack.append(start)
        visited.add(start)
        nodes = [x for x in nodeOptions(start, graphCopy) if x not in visited]
        if nodes:
            start = nodes[0]
        else:
            try:
                stack.pop()
                start = stack[-1]
            except IndexError:
                break

    if len(visited) == len(graph):
        return False
    else:
        return True
        
# Recursively collect the Eulerian 
# path/circuit starting from u
def getEulerUtil(u, graph, edges, distanceTraveled):
    bridges = []
    nonBridges = []
    for option in graph[u]:
        check = option[0]
        if not isBridge(u, check, graph):
            nonBridges.append(check)
        else:
            bridges.append(check)
    if nonBridges:
        next = nonBridges[0]
    else:
        next = bridges[0]
    distanceTraveled += removeEdge(graph, u, next)
    print(f'removing {u, next} distance {distanceTraveled}')
    edges.append(next)
    try:
        getEulerUtil(next, graph, edges, distanceTraveled)
    except KeyError:
        return

def getEulerTour(graph):
    distanceTraveled = 0
    edges = ["TH1"]
    getEulerUtil("TH1", graph, edges, distanceTraveled)
    return edges, distanceTraveled

graph = deepcopy(graph2)
for point in graph:
    edges = graph[point]
    # float/binary decimal shenanigans work around
    graph[point] = [(x[0], x[1]*100) for x in edges]

odds = getAllOdds(graph)
# print(odds)

allDistances = {}
for vertex in graph.keys():
    dists, _ = shortestDistances(graph, vertex)
    allDistances[vertex] = dists

groupings = []
generatePairings(odds, len(odds), 0, groupings)



pairsToDupe = findShortestGroupingOfPairs(groupings, allDistances)
# print(pairsToDupe)

# print(allDistances)
for pair in pairsToDupe:
    # more float/binary decimal shenanigan workarounds
    # print(pair)
    # weight = allDistances[pair[0]][pair[1]]
    # print(weight)
    # print(shortestPath(graph, pair[0], pair[1]))
    pairPath = shortestPath(graph, pair[0], pair[1])[1]
    
    for i in range(len(pairPath)-1):

        # print(f'adding {pairPath[i], pairPath[i+1]}')
        addEdge(graph, pairPath[i], pairPath[i+1], allDistances[pairPath[i]][pairPath[i+1]])
        addEdge(graph, pairPath[i+1], pairPath[i], allDistances[pairPath[i]][pairPath[i+1]])
        # print(f'Adding edge: {pairPath[i], pairPath[i+1], allDistances[pairPath[i]][pairPath[i+1]]}')

route, finalDist = getEulerTour(graph)
print(route)

# for i in range(len(route)-1):
#     finalDist += allDistances[route[i]][route[i+1]]
#     print(f'[{route[i],route[i+1]}] - distance: {allDistances[route[i]][route[i+1]]}')
print(f'Route Distance: {finalDist}mi.')
