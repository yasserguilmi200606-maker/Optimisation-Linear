
import numpy as np
import matplotlib.pyplot as plt
plt.style.use("dark_background")

from itertools import combinations


def tracer_graphique(contraintes, c1, c2, solution=None):

    def admissible(x, y):
        if x < -1e-7 or y < -1e-7:
            return False

        for a, b, signe, d in contraintes:
            v = a*x + b*y

            if signe == "<=" and v > d + 1e-7:
                return False
            if signe == ">=" and v < d - 1e-7:
                return False
            if signe == "=" and abs(v-d) > 1e-7:
                return False

        return True

    def intersections(droites):
        points = []

        for r1, r2 in combinations(droites, 2):
            A = np.array([r1[:2], r2[:2]])
            B = np.array([r1[2], r2[2]])

            if abs(np.linalg.det(A)) > 1e-10:
                p = np.linalg.solve(A, B)

                if admissible(*p):
                    if not any(np.allclose(p, q) for q in points):
                        points.append(p)

        return points

    # Droites des contraintes et axes
    droites = [(a, b, d) for a, b, s, d in contraintes]
    droites += [(1, 0, 0), (0, 1, 0)]

    sommets = intersections(droites)

    # Limites automatiques du graphique
    points = sommets.copy()

    if solution is not None:
        points.append(solution)

    xmax = 1.25 * max([4] + [p[0] for p in points])
    ymax = 1.25 * max([4] + [p[1] for p in points])

    # Region admissible dans la fenetre visible
    limites = droites + [(1, 0, xmax), (0, 1, ymax)]

    region = [
        p for p in intersections(limites)
        if p[0] <= xmax + 1e-7
        and p[1] <= ymax + 1e-7
    ]

    fig, ax = plt.subplots(figsize=(9, 6))

    X = np.linspace(0, xmax, 500)

    # Representation des contraintes
    for i, (a, b, signe, d) in enumerate(contraintes):

        label = f"C{i+1}: {a:g}x + {b:g}y {signe} {d:g}"

        if b != 0:
            ax.plot(X, (d-a*X)/b, label=label)
        elif a != 0:
            ax.axvline(d/a, label=label)

    # Coloration de la region admissible
    if len(region) >= 3:
        P = np.array(region)
        centre = P.mean(axis=0)

        angles = np.arctan2(
            P[:, 1]-centre[1],
            P[:, 0]-centre[0]
        )

        P = P[np.argsort(angles)]

        ax.fill(
            P[:, 0], P[:, 1],
            color="green", alpha=0.25,
            edgecolor="green",
            label="Region admissible visible"
        )

    elif len(region) == 2:
        P = np.array(region)
        ax.plot(P[:, 0], P[:, 1],
                color="green", linewidth=4,
                label="Region admissible")

    elif len(region) == 1:
        ax.scatter(*region[0], color="green",
                   label="Region admissible")

    # Affichage des sommets
    for sx, sy in sommets:
        ax.scatter(sx, sy, color="black", s=25)
        ax.annotate(
            f"({sx:.2f}, {sy:.2f})",
            (sx, sy),
            xytext=(5, 8),
            textcoords="offset points",
            fontsize=8
        )

    # Solution optimale
    if solution is not None:

        sx, sy = solution
        Z = c1*sx + c2*sy

        ax.scatter(sx, sy, color="red", s=100,
                   zorder=5, label="Solution optimale")

        if c2 != 0:
            ax.plot(X, (Z-c1*X)/c2, "r--",
                    label=f"Z = {Z:.2f}")
        elif c1 != 0:
            ax.axvline(Z/c1, color="red",
                       linestyle="--",
                       label=f"Z = {Z:.2f}")

    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)

    ax.set_xlabel("Variable x")
    ax.set_ylabel("Variable y")
    ax.set_title("Approche graphique")
    ax.grid(alpha=0.25)
    ax.legend()

    fig.tight_layout()

    return fig, sommets
