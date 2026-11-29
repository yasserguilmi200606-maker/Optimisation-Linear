
import streamlit as st
import pulp

st.set_page_config(
    page_title="Solveur PL",
    page_icon="📊",
    layout="wide"
)

st.html("""
<style>
    h1, h2, h3 {
        color: #EF4444 !important;
    }

    [data-testid="stMetric"] {
        background-color: #1C1C1C;
        border: 1px solid #3A3A3A;
        border-left: 4px solid #DC2626;
        padding: 20px;
        border-radius: 12px;
    }

    [data-testid="stMetricValue"] {
        color: #F87171;
    }
</style>

<div style="
    background: linear-gradient(135deg, #080808, #8B0000, #DC2626);
    padding: 30px;
    border: 1px solid #DC2626;
    border-radius: 15px;
    margin-bottom: 25px;
">
    <h1 style="color: #FFFFFF !important;">
        📊 OptiLinear
    </h1>

    <h3 style="color: #FFFFFF !important;">
        Solveur de programmation linéaire
    </h3>

    <p style="color: #FECACA;">
        Recherche opérationnelle |
        Méthode graphique et optimisation avec PuLP
    </p>
</div>
""")

# Type d'optimisation
mode = st.selectbox(
    "Type d'optimisation",
    ["Maximisation", "Minimisation"]
)

# Fonction objectif
st.header("1. Fonction objectif")
st.latex("Z = c_1x + c_2y")

col1, col2 = st.columns(2)

c1 = col1.number_input("Coefficient de x", value=3.0)
c2 = col2.number_input("Coefficient de y", value=2.0)

# Contraintes
st.header("2. Contraintes")

n = st.number_input(
    "Nombre de contraintes",
    min_value=1,
    max_value=15,
    value=3
)

contraintes = []

exemples = [(1.0, 1.0, 4.0),
            (1.0, 0.0, 2.0),
            (0.0, 1.0, 3.0)]

for i in range(n):
    st.subheader(f"Contrainte {i+1}")

    a0, b0, d0 = exemples[i] if i < 3 else (1.0, 1.0, 5.0)

    col1, col2, col3, col4 = st.columns(4)

    a = col1.number_input("Coefficient x", value=a0, key=f"a{i}")
    b = col2.number_input("Coefficient y", value=b0, key=f"b{i}")
    signe = col3.selectbox("Signe", ["<=", ">=", "="], key=f"s{i}")
    d = col4.number_input("Second membre", value=d0, key=f"d{i}")

    contraintes.append((a, b, signe, d))

st.latex(r"x \geq 0,\quad y \geq 0")

# Resolution
if st.button("Résoudre le problème", type="primary"):

    sens = pulp.LpMaximize if mode == "Maximisation" else pulp.LpMinimize

    probleme = pulp.LpProblem("Optimisation", sens)

    x = probleme.add_variable("x", lowBound=0)
    y = probleme.add_variable("y", lowBound=0)

    probleme += c1*x + c2*y

    for a, b, signe, d in contraintes:
        if signe == "<=":
            probleme += a*x + b*y <= d
        elif signe == ">=":
            probleme += a*x + b*y >= d
        else:
            probleme += a*x + b*y == d

    resultat = probleme.solve(pulp.COIN_CMD(msg=False))

    st.header("3. Résultats")

    if resultat.status_str == "Optimal":
        st.success("Solution optimale trouvée !")

        col1, col2, col3 = st.columns(3)

        col1.metric("Variable x", round(pulp.value(x), 4))
        col2.metric("Variable y", round(pulp.value(y), 4))
        col3.metric("Valeur optimale Z",
                    round(pulp.value(probleme.objective), 4))

    else:
        st.warning(f"Statut : {resultat.status_str}")

    # Approche graphique
    from graphique import tracer_graphique

    st.header("4. Approche graphique")

    solution = None

    if resultat.status_str == "Optimal":
        solution = (pulp.value(x), pulp.value(y))

    
    fig, sommets = tracer_graphique(
        contraintes, c1, c2, solution
    )

    gauche, droite = st.columns([3, 2])

    with gauche:
        st.pyplot(fig)

    with droite:
        st.subheader("Tableau des sommets")

        tableau = []

        for i, (sx, sy) in enumerate(sommets):
            z = c1*sx + c2*sy

            tableau.append({
                "Sommet": f"S{i+1}",
                "x": round(float(sx), 4),
                "y": round(float(sy), 4),
                "Z": round(float(z), 4)
            })

        if tableau:
            st.dataframe(tableau, hide_index=True)
        else:
            st.info("Aucun sommet admissible.")

        if solution is not None:
            st.success(
                f"Valeur optimale : {pulp.value(probleme.objective):.4f}"
            )

