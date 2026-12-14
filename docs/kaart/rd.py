"""WGS84 (lat, lon) to RD New (EPSG:28992) x, y in metres.

The approximation formulas of Schreutelkamp and Strang van Hees ("Benaderingsformules voor de
transformatie tussen RD- en WGS84-kaartcoordinaten", 2001); about 1 m accurate in the Netherlands,
far finer than this map needs. Used for the OpenStreetMap data; the CBS borders come in RD already.
"""

_R = [(0, 1, 190094.945), (1, 1, -11832.228), (2, 1, -114.221), (0, 3, -32.391), (1, 0, -0.705),
      (3, 1, -2.340), (1, 3, -0.608), (0, 2, -0.008), (2, 3, 0.148)]
_S = [(1, 0, 309056.544), (0, 2, 3638.893), (2, 0, 73.077), (1, 2, -157.984), (3, 0, 59.788),
      (0, 1, 0.433), (2, 2, -6.439), (1, 1, -0.032), (0, 4, 0.092), (1, 4, -0.054)]


def wgs84_to_rd(lat, lon):
    dp = 0.36 * (lat - 52.15517440)
    dl = 0.36 * (lon - 5.38720621)
    x = 155000 + sum(c * dp ** p * dl ** q for p, q, c in _R)
    y = 463000 + sum(c * dp ** p * dl ** q for p, q, c in _S)
    return x, y


if __name__ == "__main__":
    # check against PDOK Locatieserver: Hunneperkade 42 Deventer, ll (6.17531058, 52.25302871) -> rd (208814.396, 474180.223)
    print(wgs84_to_rd(52.25302871, 6.17531058))
