import os
from _heapq import heappush, heappop, heapify


def run(n, m, hubs, us, vs, ws):
    if m == 0:
        return f"{len(set(hubs))} 0"
    if len(hubs) == n:
        return f"{n} 0"
    if m > 2 * n * n:
        best = [{} for _ in range(n)]
        for u, v, w in zip(us, vs, ws):
            if u != v:
                d = best[u]
                old = d.get(v)
                if old is None or w < old:
                    d[v] = w
        adj = [[(w << 13) | v for v, w in d.items()] for d in best]
    else:
        adj = [[] for _ in range(n)]
        for u, v, w in zip(us, vs, ws):
            adj[u].append((w << 13) | v)
    dist = [1 << 62] * n
    push, pop = heappush, heappop
    cnt = tot = 0
    if max(ws[::m // 512 or 1]) <= 128:
        buckets = {0: list(hubs)}
        for h in hubs:
            dist[h] = 0
        heap = [0]
        while heap:
            d = pop(heap)
            bucket = buckets.pop(d, None)
            if bucket is None:
                continue
            for u in bucket:
                if dist[u] != d:
                    continue
                cnt += 1
                tot += d
                if cnt == n:
                    return f"{cnt} {tot}"
                dist[u] = -1
                for e in adj[u]:
                    v = e & 8191
                    nd = d + (e >> 13)
                    if nd < dist[v]:
                        dist[v] = nd
                        b = buckets.get(nd)
                        if b is None:
                            buckets[nd] = [v]
                            push(heap, nd)
                        else:
                            b.append(v)
        return f"{cnt} {tot}"
    heap = []
    for h in hubs:
        if dist[h]:
            dist[h] = 0
            heap.append(h)
    heapify(heap)
    while heap:
        x = pop(heap)
        d = x >> 13
        u = x & 8191
        if d != dist[u]:
            continue
        cnt += 1
        tot += d
        if cnt == n:
            break
        for e in adj[u]:
            v = e & 8191
            nd = d + (e >> 13)
            if nd < dist[v]:
                dist[v] = nd
                push(heap, (nd << 13) | v)
    return f"{cnt} {tot}"


def plain(data):
    a = list(map(int, data.split()))
    if not a:
        return ""
    i = 1
    out = []
    for _ in range(a[0]):
        n, m, s = a[i], a[i + 1], a[i + 2]
        i += 3
        hubs = a[i:i + s]
        i += s
        end = i + 3 * m
        out.append(run(n, m, hubs, a[i:end:3], a[i + 1:end:3],
                       a[i + 2:end:3]))
        i = end
    return "\n".join(out) + "\n"


def solve(data):
    if len(data) <= 150000:
        return plain(data)
    try:
        get = {str(k).encode(): k for k in range(5000)}.__getitem__
        toks = data.split()
        if not toks:
            return ""
        i = 1
        out = []
        for _ in range(int(toks[0])):
            n, m, s = int(toks[i]), int(toks[i + 1]), int(toks[i + 2])
            i += 3
            hubs = list(map(get, toks[i:i + s]))
            i += s
            end = i + 3 * m
            if s == n:
                out.append(f"{n} 0")
            elif m == 0:
                out.append(f"{len(set(hubs))} 0")
            else:
                out.append(run(n, m, hubs, list(map(get, toks[i:end:3])),
                               list(map(get, toks[i + 1:end:3])),
                               list(map(int, toks[i + 2:end:3]))))
            i = end
        return "\n".join(out) + "\n"
    except (KeyError, ValueError, IndexError):
        return plain(data)


in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
names = sorted(x for x in os.listdir(in_dir) if x.endswith(".in"))
name = names[0] if names else sorted(os.listdir(in_dir))[0]
with open(in_dir + "/" + name, "rb") as f:
    result = solve(f.read())
out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
with open(out_dir + "/" + out_name, "w") as f:
    f.write(result)
