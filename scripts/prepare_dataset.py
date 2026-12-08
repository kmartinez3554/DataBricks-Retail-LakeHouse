from pathlib import Path
import pandas as pd

project_root = Path(__file__).resolve()

project_root = project_root.parent.parent

data_folder = project_root / 'data'

path_to_input_data = data_folder / 'Online_Retail.xlsx'

path_to_output_data = data_folder / 'online_retail_output.csv'

