# 📰 News Monitor - Feira de Santana

Ferramenta de automação e engenharia de dados (ETL) desenvolvida para monitoramento de notícias locais. O script coleta manchetes via Google Custom Search API, limpa os dados e utiliza Web Scraping para categorizar as notícias por bairro geográfico.

## 💡 Contexto & Motivação
Este projeto nasceu de uma necessidade pessoal real: ao me mudar para Feira de Santana, precisei mapear a segurança e eventos de infraestrutura em bairros específicos para decidir onde morar. 

Como a busca manual diária em diversos portais era inviável, desenvolvi este bot para:
1.  Monitorar termos como "assalto", "polícia", "trânsito" ou "obras".
2.  Cruzar essas notícias com uma lista geoespacial de bairros.
3.  Gerar relatórios de inteligência local.

## 🛠️ Tecnologias Utilizadas
* **Python 3.12+**
* **Pandas:** Manipulação e estruturação de dados (DataFrames).
* **Requests:** Coleta de dados web com tratamento de User-Agent.
* **Google Custom Search API:** Fonte de dados confiável e estruturada.
* **OpenPyXL:** Exportação de relatórios para Excel.
* **Python-Dotenv:** Gestão segura de credenciais.

## 🚀 Como Usar

### 1. Pré-requisitos
* Python instalado.
* Uma conta no Google Cloud Platform (para gerar a API Key).

### 2. Instalação
Clone este repositório e instale as dependências:

```bash
git clone https://github.com/SEU_USUARIO/NewsMonitor.git
cd NewsMonitor
pip install -r requirements.txt
```

### 3. Configuração (.env)
Crie um arquivo chamado `.env` na raiz do projeto e insira suas credenciais (para não deixá-las expostas no código):

```env
GOOGLE_SEARCH_API_KEY=sua_chave_aqui
GOOGLE_SEARCH_ENGINE_ID=seu_id_aqui
```

### 4. Execução
Certifique-se de que o arquivo `bairros_feira.json` está na pasta e execute:

```bash
python main.py
```

## 📊 Saída de Dados
O script gera um arquivo `resultados.xlsx` contendo:
* **Data:** Normalizada para DD/MM/AAAA.
* **Bairro:** Local identificado no texto da notícia (ex: "Tomba", "Centro").
* **Título:** Manchete da matéria.
* **Link:** URL original para leitura completa.

## 🛡️ Tratamento de Erros e Bloqueios
* **User-Agent:** O script utiliza headers de navegador para evitar erros 403 (Forbidden) ao acessar sites de notícias.
* **Timeouts:** Proteção contra travamentos caso um site esteja fora do ar.
* **Locale:** Lógica personalizada para tratamento de datas em diferentes sistemas operacionais (Windows/Linux).

## 📝 Autor
Desenvolvido por **Murilo**.
Projeto focado em Automação e Engenharia de Dados.