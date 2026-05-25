import networkx as nx
import streamlit as st
import pandas as pd
import graphviz


# -----------------------------
# KPI TABLE
# -----------------------------
def create_df(cost, time, sec, comp, dev):
    return pd.DataFrame(
        [[cost, time, sec, comp, f"{dev*100:.2f}%"]],
        columns=["Cost", "Time", "Security", "Compound", "Deviation"]
    )


# -----------------------------
# TASK 1
# -----------------------------
def task1():

    # -----------------------------
    # GRAPH
    # -----------------------------
    def define_graph():
        edges = [
            (1,2, {"time":4,"cost":6,"sec":2,"comp":12}),
            (1,3, {"time":2,"cost":7,"sec":1,"comp":10}),
            (1,4, {"time":3,"cost":5,"sec":3,"comp":11}),
            (2,5, {"time":3,"cost":6,"sec":3,"comp":12}),
            (3,5, {"time":5,"cost":5,"sec":3,"comp":13}),
            (4,6, {"time":4,"cost":3,"sec":4,"comp":11}),
            (5,6, {"time":2,"cost":8,"sec":1,"comp":11}),
            (6,7, {"time":5,"cost":5,"sec":3,"comp":13}),
            (6,8, {"time":6,"cost":3,"sec":4,"comp":13}),
            (7,9, {"time":3,"cost":5,"sec":3,"comp":11}),
            (8,9, {"time":4,"cost":6,"sec":2,"comp":12}),
        ]

        G = nx.DiGraph()
        G.add_nodes_from(range(1, 10))
        G.add_edges_from(edges)
        return G


    # -----------------------------
    # KPI CALCULATION
    # -----------------------------
    def calc_kpis(G, path):
        cost = time = sec = comp = 0

        for i in range(len(path) - 1):
            e = G[path[i]][path[i+1]]
            cost += e["cost"]
            time += e["time"]
            sec += e["sec"]
            comp += e["comp"]

        return cost, time, sec, comp


    # -----------------------------
    # SHORTEST PATH
    # -----------------------------
    def shortest_path(G, criterion):
        return nx.shortest_path(G, 1, 9, weight=criterion.lower())


    # -----------------------------
    # OPTIMIZATION
    # -----------------------------
    def anchor_optimization(G, anchor, target, max_iter=6):

        idx_map = {"Cost":0, "Time":1, "Security":2, "Compound":3}
        idx = idx_map[anchor]

        best = None
        best_dev = float("inf")
        tolerance = 0.20

        for i in range(max_iter):

            factor = 1.10 + i * 0.02

            modified = target.copy()
            modified[idx] *= factor

            path = shortest_path(G, anchor)
            cost, time, sec, comp = calc_kpis(G, path)

            current = [cost, time, sec, comp]

            deviations = [
                abs(current[j] - modified[j]) / modified[j]
                for j in range(4)
            ]

            max_dev = max(deviations)

            if max_dev > 0.20:
                tolerance = 0.25

            if max_dev < best_dev:
                best_dev = max_dev
                best = (path, current, max_dev, tolerance)

            if max_dev <= tolerance:
                return path, current, max_dev, tolerance

        return best


    # -----------------------------
    # GRAPH DRAWING
    # -----------------------------
    def draw_graph(G, path=None):
        dot = graphviz.Digraph()

        for node in G.nodes:
            if node == 1:
                dot.node(str(node), color="green")
            elif node == 9:
                dot.node(str(node), color="red", shape="doublecircle")
            else:
                dot.node(str(node))

        for u, v, data in G.edges(data=True):
            label = f"{data['time']},{data['cost']},{data['sec']}"

            if path and u in path and v in path:
                if path.index(v) == path.index(u) + 1:
                    dot.edge(str(u), str(v), label=label, color="red", penwidth="3")
                    continue

            dot.edge(str(u), str(v), label=label)

        return dot


    # -----------------------------
    # STREAMLIT UI
    # -----------------------------
    st.title("Транспортный граф + KPI оптимизация")

    graph = define_graph()

    st.sidebar.header("Параметры")

    anchor = st.sidebar.selectbox(
        "Якорный KPI",
        ["Cost","Time","Security","Compound"]
    )

    cost = st.sidebar.slider("Cost", 1, 50, 10)
    time = st.sidebar.slider("Time", 1, 50, 10)
    sec = st.sidebar.slider("Security", 1, 50, 10)
    comp = st.sidebar.slider("Compound", 1, 70, 10)

    run = st.sidebar.button("Запустить")

    if run:

        target = [cost, time, sec, comp]

        path, result, deviation, tolerance = anchor_optimization(
            graph, anchor, target
        )

        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader("Граф маршрута")
            st.graphviz_chart(draw_graph(graph, path))

        with col2:
            st.subheader("Результаты")

            st.markdown("### Оптимальный путь")
            st.code(" → ".join(map(str, path)))

            st.markdown("### KPI")
            st.metric("Cost", result[0])
            st.metric("Time", result[1])
            st.metric("Security", result[2])
            st.metric("Compound", result[3])

            st.markdown("### Отклонение")
            st.metric("Deviation", f"{deviation*100:.2f}%")

            st.markdown("### Допуск")
            st.metric("Tolerance", f"{tolerance*100:.0f}%")

            st.markdown("### Таблица")
            st.dataframe(create_df(*result, deviation))