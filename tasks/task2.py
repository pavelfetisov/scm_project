import networkx as nx
import streamlit as st
import pandas as pd
import graphviz


# -----------------------------
# TASK 2
# -----------------------------
def task2():

    # -------------------------------------------------
    # СОЗДАНИЕ ГРАФА
    # -------------------------------------------------
    def define_graph():

        G = nx.DiGraph()

        edges = [
            (0, 1, 25),
            (0, 2, 20),
            (0, 3, 15),

            (1, 4, 15),
            (1, 5, 10),

            (2, 4, 10),
            (2, 5, 10),

            (3, 5, 10),
            (3, 6, 5),

            (4, 5, 5),
            (5, 4, 5),

            (4, 6, 10),
            (5, 6, 15),

            (4, 7, 10),
            (5, 7, 15),
            (6, 7, 20),
        ]

        for u, v, c in edges:
            G.add_edge(u, v, capacity=c)

        return G


    # -------------------------------------------------
    # ПОИСК МАКСИМАЛЬНОГО ПОТОКА
    # -------------------------------------------------
    def calculate_max_flow(G):
        flow_value, flow_dict = nx.maximum_flow(G, 0, 7)
        return flow_value, flow_dict


    # -------------------------------------------------
    # ПОИСК ВСЕХ ПУТЕЙ
    # -------------------------------------------------
    def find_paths(G):

        paths = list(nx.all_simple_paths(G, source=0, target=7))

        path_info = []

        for path in paths:

            capacities = []

            for i in range(len(path) - 1):
                u = path[i]
                v = path[i + 1]
                capacities.append(G[u][v]["capacity"])

            bottleneck = min(capacities)

            path_info.append({
                "path": path,
                "capacity": bottleneck
            })

        path_info.sort(key=lambda x: x["capacity"], reverse=True)

        return path_info


    # -------------------------------------------------
    # ТАБЛИЦА ПОТОКОВ
    # -------------------------------------------------
    def create_df(flow_dict):

        rows = []

        for u in flow_dict:
            for v in flow_dict[u]:

                flow = flow_dict[u][v]

                if flow > 0:
                    rows.append([u, v, flow])

        return pd.DataFrame(rows, columns=["From", "To", "Flow"])


    # -------------------------------------------------
    # ОТРИСОВКА ГРАФА
    # -------------------------------------------------
    def draw_graph(G, flow_dict=None):

        dot = graphviz.Digraph()
        dot.attr(rankdir="LR")

        for node in G.nodes():

            if node == 0:
                dot.node(
                    str(node),
                    color="green",
                    style="filled",
                    fillcolor="lightgreen"
                )

            elif node == 7:
                dot.node(
                    str(node),
                    color="red",
                    shape="doublecircle",
                    style="filled",
                    fillcolor="pink"
                )

            else:
                dot.node(str(node))

        for u, v, data in G.edges(data=True):

            capacity = data["capacity"]

            label = f"cap={capacity}"
            color = "black"
            penwidth = "1"

            if flow_dict:

                flow = flow_dict[u][v]
                label = f"{flow}/{capacity}"

                if flow > 0:
                    color = "red"
                    penwidth = "3"

            dot.edge(
                str(u),
                str(v),
                label=label,
                color=color,
                penwidth=penwidth
            )

        return dot


    # ==============================
    # STREAMLIT UI
    # ==============================
    st.title("Задача максимального потока")

    st.markdown("""
    ### Что показывает программа:

    - граф транспортной сети  
    - мощности дуг  
    - максимальный поток  
    - лучшие пути  
    - распределение потока по дугам  
    """)

    G = define_graph()

    run = st.sidebar.button("Найти максимальный поток")

    if run:

        flow_value, flow_dict = calculate_max_flow(G)
        paths = find_paths(G)

        col1, col2 = st.columns([2, 1])

        with col1:

            st.subheader("Граф сети")
            st.graphviz_chart(draw_graph(G, flow_dict))

            st.markdown("""
            ### Обозначения

            ```text
            поток / мощность
            ```

            пример:
            ```text
            20/30
            ```
            """)

        with col2:

            st.subheader("Результаты")

            st.metric("Максимальный поток", flow_value)

            st.markdown("### Лучшие пути")

            for p in paths:
                st.code(
                    f"{' → '.join(map(str, p['path']))} | capacity = {p['capacity']}"
                )

            st.markdown("### Потоки по дугам")

            df = create_df(flow_dict)
            st.dataframe(df)

            st.markdown("### Flow Dict")
            st.json(flow_dict)