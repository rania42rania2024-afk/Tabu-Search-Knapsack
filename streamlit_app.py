
import random
import streamlit as st
import pandas as pd
from io import StringIO
from contextlib import redirect_stdout


# ==========================================
# CONFIGURATION DE L'APPLICATION
# ==========================================

st.set_page_config(
    page_title="Tabu Search - Sac à dos 0-1",
    page_icon="🎒",
    layout="wide"
)

st.title("Résolution du problème du sac à dos 0-1")
st.subheader("Méthode métaheuristique : Tabu Search")

st.write(
    "Cette application permet de saisir les données du problème "
    "et d'exécuter l'algorithme de recherche taboue."
)


# ==========================================
# 1. GENERATE INITIAL SOLUTION
# ==========================================

def generate_initial_solution(weights, capacity):

    n = len(weights)
    solution = [0] * n

    indices = list(range(n))
    random.shuffle(indices)

    total_weight = 0

    for i in indices:

        if total_weight + weights[i] <= capacity:
            solution[i] = 1
            total_weight += weights[i]

    return solution


# ==========================================
# 2. CALCULATE TOTAL PROFIT
# ==========================================

def calculate_profit(solution, profits):

    return sum(
        profits[i] * solution[i]
        for i in range(len(solution))
    )


# ==========================================
# 3. CALCULATE TOTAL WEIGHT
# ==========================================

def calculate_weight(solution, weights):

    return sum(
        weights[i] * solution[i]
        for i in range(len(solution))
    )


# ==========================================
# 4. GENERATE NEIGHBORHOOD
#    ADD, REMOVE AND SWAP
# ==========================================

def generate_neighbors(solution, profits, weights, capacity):

    neighbors = []
    n = len(solution)

    # ADD MOVE
    for i in range(n):

        if solution[i] == 0:

            neighbor = solution.copy()
            neighbor[i] = 1

            if calculate_weight(neighbor, weights) <= capacity:

                move = ("Add", i)

                neighbors.append(
                    (neighbor, calculate_profit(neighbor, profits), move)
                )

    # REMOVE MOVE
    for i in range(n):

        if solution[i] == 1:

            neighbor = solution.copy()
            neighbor[i] = 0

            move = ("Remove", i)

            neighbors.append(
                (neighbor, calculate_profit(neighbor, profits), move)
            )

    # SWAP MOVE
    for i in range(n):

        if solution[i] == 1:

            for j in range(n):

                if solution[j] == 0:

                    neighbor = solution.copy()
                    neighbor[i] = 0
                    neighbor[j] = 1

                    if calculate_weight(neighbor, weights) <= capacity:

                        move = ("Swap", i, j)

                        neighbors.append(
                            (
                                neighbor,
                                calculate_profit(neighbor, profits),
                                move
                            )
                        )

    return neighbors


# ==========================================
# 5. GET REVERSE MOVE
# ==========================================

def get_reverse_move(move):

    if move[0] == "Add":
        return ("Remove", move[1])

    elif move[0] == "Remove":
        return ("Add", move[1])

    elif move[0] == "Swap":
        return ("Swap", move[2], move[1])


# ==========================================
# 6. TABU SEARCH ALGORITHM
# ==========================================

def tabu_search(
    profits,
    weights,
    capacity,
    tabu_tenure,
    max_iter,
    max_no_improve
):

    current_solution = generate_initial_solution(
        weights, capacity
    )

    best_solution = current_solution.copy()

    tabu_list = {}

    iteration = 0
    no_improvement = 0

    print("\n========== INITIAL SOLUTION ==========")
    print("Initial solution:", current_solution)
    print("Initial profit:", calculate_profit(current_solution, profits))
    print("Initial weight:", calculate_weight(current_solution, weights))

    while (
        iteration < max_iter
        and no_improvement < max_no_improve
    ):

        iteration += 1

        print("\n========== ITERATION", iteration, "==========")

        # Remove expired tabu moves
        tabu_list = {
            move: expiry
            for move, expiry in tabu_list.items()
            if expiry >= iteration
        }

        # Generate neighborhood
        neighbors = generate_neighbors(
            current_solution,
            profits,
            weights,
            capacity
        )

        print("\nNumber of neighbors:", len(neighbors))

        if not neighbors:
            print("No neighbors available. Search stopped.")
            break

        # Sort neighbors by decreasing profit
        neighbors.sort(
            key=lambda x: x[1],
            reverse=True
        )

        print("\nSorted Neighbors:")

        for neighbor, profit, move in neighbors:

            print(
                "Solution:", neighbor,
                "| Profit:", profit,
                "| Weight:", calculate_weight(neighbor, weights),
                "| Move:", move
            )

        # Select first admissible neighbor
        selected_neighbor = None

        best_profit = calculate_profit(
            best_solution, profits
        )

        print("\n----- Tabu Test and Aspiration -----")

        for neighbor, profit, move in neighbors:

            print("\nTesting move:", move)

            is_tabu = move in tabu_list

            # Aspiration criterion
            if is_tabu and profit > best_profit:

                print("Tabu move accepted: Aspiration criterion satisfied.")

                selected_neighbor = (neighbor, profit, move)
                break

            elif not is_tabu:

                print("Move is not Tabu: Accepted.")

                selected_neighbor = (neighbor, profit, move)
                break

            else:

                print("Move is Tabu and aspiration is not satisfied.")

        if selected_neighbor is None:

            print("\nNo admissible neighbor. Search stopped.")
            break

        # Update current solution
        current_solution = selected_neighbor[0].copy()
        accepted_move = selected_neighbor[2]

        print("\nNew current solution:", current_solution)

        print(
            "Current profit:",
            calculate_profit(current_solution, profits)
        )

        # Update best solution
        current_profit = calculate_profit(
            current_solution, profits
        )

        if current_profit > best_profit:

            best_solution = current_solution.copy()
            no_improvement = 0

            print("Best solution updated:", best_solution)

        else:

            no_improvement += 1

            print(
                "No improvement. Consecutive iterations without improvement:",
                no_improvement
            )

        # Update tabu list
        reverse_move = get_reverse_move(accepted_move)

        tabu_list[reverse_move] = iteration + tabu_tenure

        print("\nAccepted move:", accepted_move)
        print("Forbidden reverse move:", reverse_move)
        print("Tabu List:")

        for move, expiry in tabu_list.items():

            print(
                move,
                "| Forbidden until iteration:",
                expiry
            )

    # Final results
    print("\n========== FINAL RESULT ==========")

    print("Best solution:", best_solution)

    print(
        "Total profit:",
        calculate_profit(best_solution, profits)
    )

    print(
        "Total weight:",
        calculate_weight(best_solution, weights)
    )

    print("Number of iterations:", iteration)
    print("Final Tabu List:", tabu_list)

    return best_solution, iteration


# ==========================================
# 7. USER INPUTS
# ==========================================

st.header("1. Données du problème")

number_items = st.number_input(
    "Nombre d'objets",
    min_value=1,
    max_value=100,
    value=4,
    step=1
)

# Initial data table
initial_data = pd.DataFrame({
    "Objet": [f"Objet {i + 1}" for i in range(number_items)],
    "Profit": [10.0] * number_items,
    "Poids": [2.0] * number_items
})

st.write("Saisissez le profit et le poids de chaque objet :")

with st.form("knapsack_form"):

    edited_data = st.data_editor(
        initial_data,
        hide_index=True,
        use_container_width=True,
        disabled=["Objet"],
        column_config={
            "Profit": st.column_config.NumberColumn(
                "Profit",
                min_value=0.0,
                step=1.0
            ),
            "Poids": st.column_config.NumberColumn(
                "Poids",
                min_value=0.01,
                step=1.0
            )
        }
    )

    capacity = st.number_input(
        "Capacité du sac à dos",
        min_value=0.0,
        value=10.0,
        step=1.0
    )

    st.header("2. Paramètres de Tabu Search")

    col1, col2, col3 = st.columns(3)

    with col1:
        tabu_tenure = st.number_input(
            "Durée taboue",
            min_value=1,
            value=3,
            step=1
        )

    with col2:
        max_iter = st.number_input(
            "Nombre maximal d'itérations",
            min_value=1,
            value=50,
            step=1
        )

    with col3:
        max_no_improve = st.number_input(
            "Itérations maximales sans amélioration",
            min_value=1,
            value=15,
            step=1
        )

    run_button = st.form_submit_button(
        "Lancer l'algorithme",
        use_container_width=True
    )


# ==========================================
# 8. EXECUTION AND RESULTS
# ==========================================

if run_button:

    # Check data
    if edited_data.empty:
        st.error("Veuillez saisir au moins un objet.")

    elif edited_data[["Profit", "Poids"]].isnull().any().any():
        st.error("Veuillez compléter tous les profits et les poids.")

    elif (edited_data["Profit"] < 0).any():
        st.error("Les profits doivent être positifs ou nuls.")

    elif (edited_data["Poids"] <= 0).any():
        st.error("Les poids doivent être strictement positifs.")

    else:

        profits = edited_data["Profit"].astype(float).tolist()
        weights = edited_data["Poids"].astype(float).tolist()

        if capacity < 0:
            st.error("La capacité doit être positive ou nulle.")

        else:

            st.header("3. Exécution de l'algorithme")

            output = StringIO()

            with st.spinner("Exécution de Tabu Search en cours..."):

                with redirect_stdout(output):

                    best_solution, iterations = tabu_search(
                        profits,
                        weights,
                        capacity,
                        int(tabu_tenure),
                        int(max_iter),
                        int(max_no_improve)
                    )

            # Calculate final values
            final_profit = calculate_profit(best_solution, profits)
            final_weight = calculate_weight(best_solution, weights)

            st.success("Exécution terminée !")

            st.subheader("Résultats finaux")

            col1, col2, col3 = st.columns(3)

            with col1:
                st.metric("Profit total", final_profit)

            with col2:
                st.metric("Poids total", final_weight)

            with col3:
                st.metric("Nombre d'itérations", iterations)

            st.write("**Meilleure solution obtenue :**")

            result_table = edited_data.copy()
            result_table["Sélection"] = best_solution

            st.dataframe(
                result_table,
                hide_index=True,
                use_container_width=True
            )

            st.write(
                "**Vecteur de décision :**",
                best_solution
            )

            st.write(
                "**Vérification de la capacité :**",
                f"{final_weight} ≤ {capacity}"
            )

            # Detailed execution log
            with st.expander("Consulter le détail des itérations"):

                st.code(
                    output.getvalue(),
                    language="text"
                )

