import openpyxl
from GeneticAlgorithm import GeneticAlgorithm


def create_search_result_track_output_genetic_algorithm(sa_tracking_dict, file_path, fdr_q_value=None, fdr_df=None):
    wb = openpyxl.Workbook()

    sheet1 = wb.active
    sheet1.title = "Best solution"

    last_generation = max(sa_tracking_dict.keys())
    best_solution = sa_tracking_dict.get(last_generation)
    sheet1.cell(row=1, column=1).value = "Best solution:"
    formatted_best_p = GeneticAlgorithm.format_log_value(best_solution['best_score'])
    sheet1.cell(row=2, column=1).value = f"P-value: {formatted_best_p}"

    # Write FDR Q-value if provided
    if fdr_q_value is not None:
        sheet1.cell(row=3, column=1).value = f"FDR Q-value: {fdr_q_value}"
        start_row = 4
    else:
        start_row = 3

    for row_idx, species in enumerate(sorted(best_solution['best_solution']), start=start_row):
        sheet1.cell(row=row_idx, column=1).value = species

    sheet2 = wb.create_sheet(title="Generations")

    sheet2.cell(row=1, column=1).value = "Generation"
    sheet2.cell(row=1, column=2).value = "p-value"
    row_index = 2

    reverse_index = sorted(sa_tracking_dict.keys(), reverse=True)
    for gen in reverse_index:
        details = sa_tracking_dict.get(gen)

        sheet2.cell(row=row_index, column=1).value = gen
        sheet2.cell(row=row_index, column=2).value = GeneticAlgorithm.format_log_value(details["best_score"])

        sorted_solution = sorted(details['best_solution'])

        col_index = 3
        for species in sorted_solution:
            sheet2.cell(row=row_index, column=col_index).value = species
            col_index += 1

        row_index += 1

    # Save top 50 FDR-corrected candidate combinations in a separate sheet
    if fdr_df is not None:
        sheet3 = wb.create_sheet(title="FDR_Top_Combinations")
        headers = ["Rank", "Raw_P_Value", "FDR_Q_Value", "Significant_0.05", "Feature_Count"]
        for col_idx, header in enumerate(headers, start=1):
            sheet3.cell(row=1, column=col_idx).value = header

        for rank, (_, row) in enumerate(fdr_df.head(50).iterrows(), start=1):
            sheet3.cell(row=rank + 1, column=1).value = rank
            sheet3.cell(row=rank + 1, column=2).value = row['Raw_P_Value']
            sheet3.cell(row=rank + 1, column=3).value = row['FDR_Q_Value']
            sheet3.cell(row=rank + 1, column=4).value = bool(row['Significant_0.05'])
            sheet3.cell(row=rank + 1, column=5).value = sum(row['Combination'])

    wb.save(file_path)


def create_search_result_track_output_simulated_annealing(sa_tracking_dict, file_path):
    wb = openpyxl.Workbook()

    sheet1 = wb.active
    sheet1.title = "Best solution"

    dicts_of_lists = {tuple(x['current_solution']): x['best_score'] for x in list(sa_tracking_dict.values())}
    list_of_lists = sorted([[v, k] for k, v in dicts_of_lists.items()], key=lambda x: x[0])

    best_solution = list_of_lists[0]
    sheet1.cell(row=1, column=1).value = "Best solution:"
    sheet1.cell(row=2, column=1).value = f"P-value: {best_solution[0]}"

    for row_idx, species in enumerate(sorted(best_solution[1]), start=3):
        sheet1.cell(row=row_idx, column=1).value = species

    sheet2 = wb.create_sheet(title="Iterations")

    sheet2.cell(row=1, column=1).value = "Iteration"
    sheet2.cell(row=1, column=2).value = "p-value"
    row_index = 2

    top_k = min(20, len(list_of_lists))

    for n, details in enumerate(list_of_lists[:top_k]):
        sheet2.cell(row=row_index, column=1).value = f'top {n}'
        sheet2.cell(row=row_index, column=2).value = details[0]

        sorted_solution = sorted(details[1])

        col_index = 3
        for species in sorted_solution:
            sheet2.cell(row=row_index, column=col_index).value = species
            col_index += 1

        row_index += 1

    wb.save(file_path)
