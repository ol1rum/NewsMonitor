import os
import json
import requests
import pandas as pd
from datetime import datetime, timedelta
from dotenv import load_dotenv
import math


# Carrega as variáveis do arquivo .env
load_dotenv()

class BuscadorNoticias:
    def __init__(self):
        self.api_key = os.getenv("GOOGLE_SEARCH_API_KEY")
        self.engine_id = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
        self.base_url = "https://www.googleapis.com/customsearch/v1"
        
        if not self.api_key or not self.engine_id:
            raise ValueError("ERRO: Chaves de API não encontradas. Verifique o arquivo .env")

    def carregarBairros(self, caminho_json="bairros_feira.json"):
        """Carrega a lista de bairros de um arquivo JSON local."""
        try:
            with open(caminho_json, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            print(f"Erro: Arquivo '{caminho_json}' não encontrado.")
            return []

    def buscarNoticias(
        self,
        termo: str,
        dias: int = 1,
        filtrar_duplicatas: bool = True,
        max_resultados: int = 100
    ):
        # Transformando valor bool em 1 ou 0
        filtro = 1 if filtrar_duplicatas else 0

        # ajustando logica de quantidade de pesquisas (maximo de 10 por requisição)
        total_paginas = math.ceil(max_resultados / 10) if max_resultados > 10 else 1

        # iniciando a pesquisa
        resultados = []
        print(f'Páginas totais: {total_paginas}')
        for pagina in range(total_paginas):
            if max_resultados == 0:
                break

            # ajustando logica de quantidade de resultados
            if max_resultados > 10 and pagina + 1 == total_paginas:
                qtd_pagina = max_resultados % 10 or 10
            elif max_resultados > 10 and pagina + 1 < total_paginas:
                qtd_pagina = 10
            else:
                qtd_pagina = max_resultados
            
            print(f'Página {pagina+1}')
            parametros = {
                'q': termo,
                'key': self.api_key,
                'cx': self.engine_id,
                'dateRestrict': f"d{dias}",
                'filter': filtro,
                'num': qtd_pagina,
                'start': pagina * 10
            }
            response = requests.get(self.base_url, params=parametros)

            # Verificando se a resposta foi bem sucedida
            if response.status_code == 200:
                dados_json = response.json()

                # Salvando os resultados
                try:
                    resultados = resultados + dados_json['items']
                except KeyError:
                    print(f"\033[1;31m{dados_json}\033[m")
            else:
                print(f"Erro na requisição: {response.status_code}")

        return resultados

    def processarResultados(self, itens: list, bairros_alvo: list = []) -> pd.DataFrame:
        """Filtra os resultados e identifica se citam os bairros alvo."""
        if not itens:
            print("Nenhum resultado retornado pela API.")
            return pd.DataFrame()

        noticias = {
            "Data": [],
            "Titulo": [],
            "Link": [],
            "Bairro": []
        }

        print("Processando resultados...")
        for n, item in enumerate(itens):
            print(f"{n+1}/{len(itens)}")

            titulo = item.get('title', '')
            link = item.get('link', '')
            resumo = item.get('snippet', '')

            try:
                # descobrindo data
                texto_data = resumo[:resumo.index('...') - 1]

                # -------- dias ---------
                data = datetime.now()
                if 'há' in texto_data and 'dias' in texto_data or 'dia' in texto_data:
                    dias = texto_data.split(' ')[1]
                    data = datetime.now() - timedelta(int(dias))

                # -------- horas ---------
                elif 'há' in texto_data:
                    data = datetime.now()

                else:
                    # Tratamento manual de meses para evitar erro de locale (ex: 'dez.' vs 'Dec')
                    meses = {
                        'jan.': '01', 'fev.': '02', 'mar.': '03', 'abr.': '04',
                        'mai.': '05', 'maio': '05', 'jun.': '06', 'jul.': '07',
                        'ago.': '08', 'set.': '09', 'out.': '10', 'nov.': '11', 'dez.': '12'
                    }
                    for mes_txt, mes_num in meses.items():
                        if mes_txt in texto_data:
                            texto_data = texto_data.replace(mes_txt, mes_num)
                            break
                    
                    data = datetime.strptime(texto_data, '%d de %m de %Y')
                data = data.date()
                    
                noticias["Data"].append(data)
                noticias["Titulo"].append(titulo)
                noticias["Link"].append(link)

            except Exception as error:
                print(f"Error: {error}")
                continue

            # =============== PESQUISA POR BAIRROS ===============
            try:
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
                }
                response = requests.get(link, headers=headers, timeout=10)
                
                response.encoding = response.apparent_encoding 
                html_site = response.text

            except requests.exceptions.RequestException as e:
                print(f"Erro ao acessar {link}: {e}")
                noticias['Bairro'].append("erro")
                continue

            for bairro in bairros_alvo:
                if bairro.lower() in html_site.lower():
                    noticias['Bairro'].append(bairro)
                    break
            else:
                noticias['Bairro'].append("Não encontrado")


        df_noticias = pd.DataFrame(noticias)
        df_noticias['Data'] = pd.to_datetime(df_noticias['Data'])
        df_noticias.drop_duplicates(subset=['Titulo', 'Data'], inplace=True, keep='first')
        
        df_noticias = df_noticias.sort_values(by='Data', ascending=False)
        df_noticias = df_noticias.reset_index(drop=True)

        df_noticias = df_noticias[df_noticias['Bairro'] != 'erro']  # deletar sites nao acessados

        df_excel = df_noticias.copy()
        df_excel['Data'] = df_excel['Data'].dt.strftime("%d/%m/%Y")  #type: ignore

        df_excel.to_excel("resultados.xlsx", index=False)
        
        print("Processamento concluído.")
        return df_noticias


if __name__ == "__main__":
    app = BuscadorNoticias()
    resultados = app.buscarNoticias("assassinatos feira de santana", max_resultados=20, dias=20)
    app.processarResultados(resultados, app.carregarBairros())
