import lib

def gen_dists():
    wps = 'roygbv'
    dists: dict[str, dict[str, int]] = {}
    for o, wp in enumerate(wps):
        dists[wp] = {}
        for d, n in enumerate(wps):
            dist = d - o
            if dist <= 0:
                dist  += len(wps)
            dists[wp][n] = dist
    return dists

def p1():
    dists = gen_dists()

    current = 'r'
    s = 0
    for wp in lib.read():
        # print(current, '->', wp, dists[current][wp])
        s += dists[current][wp]
        current = wp
    print(s)

def p2():
    dists = gen_dists()

    wps: dict[str, int] = {}
    for wp in lib.read():
        if wp not in wps:
            wps[wp] = 0
        wps[wp] += 1

    def get_max_dist(current: str, accumulated_dist: int, wps_: dict[str, int]) -> int:
        max_dist = accumulated_dist
        # print(wps_)
        for potential_next in wps_:
            potential_accumulated_dist = accumulated_dist + dists[current][potential_next] + len(dists) * (wps_[potential_next] - 1)
            remaining = { k: v for k, v in wps_.items() if k != potential_next }
            d = get_max_dist(potential_next, potential_accumulated_dist, remaining)
            max_dist = max(max_dist, d)
        return max_dist

    print(get_max_dist('r', 0, wps))

p2()
