import networkx as nx
import streamlit as st
import pandas as pd
import graphviz


# -----------------------------
# TASK 3
# -----------------------------
def task3():

    # -------------------------------------------------
    # СОЗДАНИЕ ГРАФА
    # -------------------------------------------------
    def define_graph():

        G = nx.DiGraph()

        edges = [
            (0, 1, 15, 4),
            (0, 2, 8, 4),

            (1, 2, 20, 2),
            (1, 3, 4, 2),
            (1, 4, 10, 6),

            (2, 3, 15, 1),
            (2, 4, 4, 3),

            (3, 4, 20, 2),
            (4, 2, 5, 3),
        ]

        for u, v, cap, cost in edges:
            G.add_edge(u, v, capacity=cap, weight=cost)

        # DEMAND
        G.nodes[0]["demand"] = -20
        G.nodes[1]["demand"] = 0
        G.nodes[2]["demand"] = 0
        G.nodes[3]["demand"] = 5
        G.nodes[4]["demand"] = 15

        return G


    # -------------------------------------------------
    # MIN COST FLOW
    # -------------------------------------------------
    def calculate_min_cost_flow(G):
        flow_dict = nx.min_cost_flow(G)
        total_cost = nx.cost_of_flow(G, flow_dict)
        return flow_dict, total_cost


    # -------------------------------------------------
    # ВСЕ ПУТИ
    # -------------------------------------------------
    def find_paths(G):

        paths = list(nx.all_simple_paths(G, source=0, target=4))

        result = []

        for path in paths:

            total_cost = 0
            capacities = []

            for i in range(len(path) - 1):
                u = path[i]
                v = path[i + 1]

                capacities.append(G[u][v]["capacity"])
                total_cost += G[u][v]["weight"]

            bottleneck = min(capacities)

            result.append({
                "path": path,
                "capacity": bottleneck,
                "cost": total_cost
            })

        result.sort(key=lambda x: x["cost"])

        return result


    # -------------------------------------------------
    # ТАБЛИЦА ПОТОКОВ
    # -------------------------------------------------
    def create_flow_df(G, flow_dict):

        rows = []

        for u in flow_dict:
            for v in flow_dict[u]:

                flow = flow_dict[u][v]

                if flow > 0:

                    capacity = G[u][v]["capacity"]
                    cost = G[u][v]["weight"]

                    rows.append([
                        u, v, flow, capacity, cost, flow * cost
                    ])

        return pd.DataFrame(
            rows,
            columns=["From", "To", "Flow", "Capacity", "Cost", "Total Cost"]
        )


    # -------------------------------------------------
    # БАЛАНС УЗЛОВ
    # -------------------------------------------------
    def create_balance_df(G, flow_dict):

        rows = []

        for node in G.nodes():

            incoming = 0
            outgoing = 0

            for u in G.predecessors(node):
                incoming += flow_dict[u][node]

            for v in G.successors(node):
                outgoing += flow_dict[node][v]

            demand = G.nodes[node]["demand"]

            rows.append([node, incoming, outgoing, demand])

        return pd.DataFrame(
            rows,
            columns=["Node", "Incoming", "Outgoing", "Demand"]
        )


    # -------------------------------------------------
    # ОТРИСОВКА ГРАФА
    # -------------------------------------------------
    def draw_graph(G, flow_dict=None):

        dot = graphviz.Digraph()
        dot.attr(rankdir="LR")

        for node in G.nodes():

            demand = G.nodes[node]["demand"]
            label = f"{node}\n(demand={demand})"

            if demand < 0:
                dot.node(str(node), label, style="filled", fillcolor="lightgreen")
            elif demand > 0:
                dot.node(str(node), label, style="filled", fillcolor="pink")
            else:
                dot.node(str(node), label, style="filled", fillcolor="lightblue")

        for u, v, data in G.edges(data=True):

            cap = data["capacity"]
            cost = data["weight"]

            label = f"cap={cap}\ncost={cost}"
            color = "black"
            width = "1"

            if flow_dict:

                flow = flow_dict[u][v]
                label = f"flow={flow}\ncap={cap}\ncost={cost}"

                if flow > 0:
                    color = "red"
                    width = "3"

            dot.edge(str(u), str(v), label=label, color=color, penwidth=width)

        return dot


    # ==============================
    # STREAMLIT UI
    # ==============================
    st.title("Задача потока минимальной стоимости")

    st.markdown("""
    ### Что делает программа

    - строит транспортную сеть  
    - ищет поток минимальной стоимости  
    - показывает маршруты  
    - считает стоимость  
    - проверяет баланс узлов  
    """)

    G = define_graph()

    run = st.sidebar.button("Найти минимальную стоимость")

    if run:

        flow_dict, total_cost = calculate_min_cost_flow(G)
        paths = find_paths(G)

        flow_df = create_flow_df(G, flow_dict)
        balance_df = create_balance_df(G, flow_dict)

        col1, col2 = st.columns([2, 1])

        with col1:
            st.subheader("Граф сети")
            st.graphviz_chart(draw_graph(G, flow_dict))

        with col2:
            st.subheader("Результаты")

            st.metric("Минимальная стоимость", total_cost)

            st.markdown("### Пути")
            for p in paths:
                st.code(
                    f"{' → '.join(map(str, p['path']))}\n"
                    f"capacity = {p['capacity']}\n"
                    f"cost = {p['cost']}"
                )

            st.markdown("### Flow Dict")
            st.json(flow_dict)

        st.markdown("---")

        st.subheader("Потоки по ребрам")
        st.dataframe(flow_df)

        st.subheader("Баланс узлов")
        st.dataframe(balance_df)