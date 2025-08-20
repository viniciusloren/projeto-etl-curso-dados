import requests
import os 
import pandas as pd
import json 

class ExtractorIBGE_SIDRA:
    def __init__(self,
                 api_url= 'https://apisidra.ibge.gov.br/values/t/1419/n6/all',
                 output_path = '../data/ibge_sidra_raw.json'):
        self.api_url = api_url
        self.output_path = output_path
        self.dados_api = None
        self.df = pd.DataFrame()
    
    def extrair_api(self):
        try:
            response = requests.get(self.api_url, timeout=10)
            if response.status_code == 200:
                self.dados_api = response.json()
                print(f"[API SIDRA] Dados recebidos com sucesso. Registros: {len(self.dados_api)}")
                self._salvar_json()
                self._json_para_df()
            else:
                print(f"[ERRO] API SIDRA retornou código: {response.status_code}")
                print(f"Conteúdo da resposta: {response.text}")
        except requests.exceptions.RequestException as e:
            print(f"[ERRO] Erro na requisição: {e}")


    def _salvar_json(self):
        try:
            os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
            with open(self.output_path, 'w', encoding='utf-8') as f:
                json.dump(self.dados_api, f, ensure_ascii=False, indent=2)
            print(f"[SALVO] Arquivo salvo em: {self.output_path}")
        except Exception as e:
            print(f"[ERRO] Erro ao salvar JSON: {e}")

    
    def _json_para_df(self):
        if self.dados_api and len(self.dados_api) > 1:
            header = self.dados_api[0]
            data = self.dados_api[1:]
            self.df = pd.DataFrame(data, columns=header)
            print(f"[DATAFRAME] DataFrame criado com {len(self.df)} linhas e {len(self.df.columns)} colunas")
        else:
            print("[ERRO] Dados insuficientes para criar DataFrame")

    
    def visualizar_exemplo(self):
        print("\n📌 Exemplo do DataFrame:")
        if not self.df.empty:
            print(self.df.head())
        else:
            print("DataFrame vazio.")


    def run(self):
        print("🚀 Iniciando extração de dados da API SIDRA do IBGE...")
        self.extrair_api()
        self.visualizar_exemplo()
        print("✅ Extração concluída.")

classe = ExtractorIBGE_SIDRA()
classe.run()