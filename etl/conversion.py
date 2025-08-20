import pandas as pd
import os
import json
import re

class IBGESidraProcessor:
    def __init__(self,
                 input_path='../data/raw/ibge_sidra_raw.json',
                 output_dir='../data/staging',
                 output_filename='ibge_sidra_staging.csv'):
        self.input_path = input_path
        self.output_dir = output_dir
        self.output_path = os.path.join(output_dir, output_filename)
        self.df_raw = None
        self.df_clean = None
        self.df_filtered = None

    def convert_portuguese_month_to_datetime(self, month_year_text):
        months = {
            'janeiro': '01',
            'fevereiro': '02',
            'março': '03',
            'abril': '04',
            'maio': '05',
            'junho': '06',
            'julho': '07',
            'agosto': '08',
            'setembro': '09',
            'outubro': '10',
            'novembro': '11',
            'dezembro': '12'
        }
        if not isinstance(month_year_text, str):
            return None
        month_year_text = month_year_text.lower()
        match = re.match(r'(\w+)\s+(\d{4})', month_year_text)
        if match:
            month_pt = match.group(1)
            year = match.group(2)
            month_num = months.get(month_pt)
            if month_num:
                return f'{year}-{month_num}-01'  
        return None
    
    def load_data(self):
        print("Starting data loading...")
        try:
            with open(self.input_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            data_real = data[1:]  
            self.df_raw = pd.DataFrame(data_real)
            print(f"[OK] File loaded. Rows: {len(self.df_raw)} | Columns: {len(self.df_raw.columns)}")
            print("DEBUG: First rows of loaded DataFrame:")
            print(self.df_raw.head())
        except Exception as e:
            print(f"[ERROR] Failed to load JSON: {e}")
            raise

    def clean_data(self):
        print("Starting data cleaning and transformation...")
        self.df_raw.rename(columns={
            'D1N': 'Municipio',
            'D2N': 'Month',
            'V': 'Value',
            'D3N': 'Variable'
        }, inplace=True)

        self.df_raw['Value'] = pd.to_numeric(self.df_raw['Value'], errors='coerce')

        self.df_raw['Month'] = self.df_raw['Month'].apply(self.convert_portuguese_month_to_datetime)
        self.df_raw['Month'] = pd.to_datetime(self.df_raw['Month'], errors='coerce')

        self.df_clean = self.df_raw.dropna()
        print(f"[INFO] Rows after removing nulls: {len(self.df_clean)}")
        print("DEBUG: First rows after cleaning:")
        print(self.df_clean.head())


    def filter_data(self):
        print("Available unique 'Variable' values before filtering:")
        print(self.df_clean['Variable'].unique())

        print("Applying filter: keeping all variables containing 'IPCA'")
        self.df_filtered = self.df_clean[self.df_clean['Variable'].str.contains('IPCA', na=False)]
        print(f"[INFO] Rows after filter: {len(self.df_filtered)}")
        print("DEBUG: First rows after filter:")
        print(self.df_filtered.head())

    def save_data(self):
        print("Saving processed file...")
        os.makedirs(self.output_dir, exist_ok=True)
        try:
            self.df_filtered.to_csv(self.output_path, index=False, encoding='utf-8', sep= ';')
            print(f"[SAVED] File saved at: {self.output_path}")
        except Exception as e:
            print(f"[ERROR] Failed to save CSV: {e}")

    def show_sample(self, n=5):
        print(f"\n Sample of the final DataFrame ({n} rows):")
        print(self.df_filtered.head(n))


    def run(self):
        try:
            self.load_data()
            self.clean_data()
            self.filter_data()
            self.save_data()
            self.show_sample()
            print("Transformation completed.")
        except Exception as e:
            print(f"[FAILURE] Process interrupted: {e}")


if __name__ == "__main__":
    processor = IBGESidraProcessor()
    processor.run()