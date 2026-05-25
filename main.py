import streamlit as st

from tasks.task1 import task1
from tasks.task2 import task2
from tasks.task3 import task3

# ==============================
# CONFIG
# ==============================
st.set_page_config(
    page_title="Transport Systems",
    layout="wide"
)


# ==============================
# SIDEBAR MENU
# ==============================
st.sidebar.title("Выбор задачи")

task = st.sidebar.radio(
    "Выберите задачу:",
    [
        "KPI оптимизация (Task 1)",
        "Максимальный поток (Task 2)",
        "Минимальная стоимость потока (Task 3)"
    ]
)


# ==============================
# ROUTER
# ==============================
if task == "KPI оптимизация (Task 1)":
    task1()

elif task == "Максимальный поток (Task 2)":
    task2()

elif task == "Минимальная стоимость потока (Task 3)":
    task3()