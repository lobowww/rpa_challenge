import logging
import os
import sys
import pandas as pd
import time
import paths
import openpyxl
from selenium import webdriver
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger()
logger.setLevel(logging.DEBUG)

# Configurando o webdriver
chrome_options = Options()
#chrome_options.add_argument("--headless")  # Descomente se quiser rodar em segundo plano  #ativa o modo headless, que executa o Chrome
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--window-size=1920,1080")
chrome_options.add_argument(r"--profile-directory=Default")
chrome_options.add_experimental_option("detach", True)
#Inicializa o navegador
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=chrome_options)
wait = WebDriverWait(driver, 30)

logger.info("***INICIANDO ROBÔ***")

try:
    file_handler = logging.FileHandler("processamento.log", encoding='utf-8')
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(log_formatter)
    logger.addHandler(file_handler)
except PermissionError:
    logger.error("ERRO: Não foi possível escrever no arquivo 'processamento.log'. Verifique as permissões ou se o arquivo está aberto.")

console_handler = logging.StreamHandler(sys.stdout)
console_handler.setLevel(logging.INFO)
console_handler.setFormatter(log_formatter)
logger.addHandler(console_handler)

if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
    pasta = os.path.dirname(os.path.abspath(sys.executable))
else:
    pasta = os.path.dirname(os.path.abspath(__file__))
    
pasta_processados = os.path.join(pasta, "processados")

if os.path.exists(pasta_processados):
    if not os.path.isdir(pasta_processados):
        logger.error(f"Erro: O caminho '{pasta_processados}' existe, mas é um arquivo, não uma pasta.")
        logger.error("Por favor, apague ou renomeie o arquivo 'processados' e tente novamente.")
        raise Exception(f"O caminho '{pasta_processados}' é um arquivo, não uma pasta.")
    else:
        logger.info(f"Pasta 'processados' já existe em: {pasta_processados}")
else:
    logger.info(f"A pasta '{pasta_processados}' não foi encontrada. Criando...")
    os.makedirs(pasta_processados)
    logger.info("Pasta 'processados' criada com sucesso.")
    
try:
    planilhas_encontradas = []
    
    for f in os.listdir(pasta):
        if (f.endswith('.xlsx') or f.endswith('.xls')) and not f.startswith('~'):
            caminho_completo = os.path.join(pasta, f)
            planilhas_encontradas.append(caminho_completo)
            
    if len(planilhas_encontradas) == 0:
        logger.error(f"Nenhum arquivo Excel encontrado em: {pasta}")
        raise FileNotFoundError(f"Nenhum arquivo Excel (.xlsx/.xls) foi encontrado na pasta {pasta}")
    
    elif len(planilhas_encontradas) > 1:
        logger.error(f"ERRO: Mais de um arquivo Excel foi encontrado na pasta.")
        logger.error(f"Arquivos encontrados: {planilhas_encontradas}")
        logger.error("Por favor, deixe apenas UM arquivo Excel na pasta para o script saber qual processar.")
        raise Exception("Múltiplos arquivos Excel encontrados. O script não pode adivinhar qual processar.")
    
    planilha = planilhas_encontradas[0]
    logger.info(f"Arquivo encontrado! Script será executado usando: {planilha}")
            
    logger.info(f"Lendo dados da planilha: {planilha}")
    
    df = pd.read_excel(
        planilha,
        sheet_name = "Sheet1",
        header=None,
        skiprows=1,
        usecols=range(7)
    )
    
    logger.info(f"Dataframe carregado com {len(df)} linhas.")
    
    url = "https://rpachallenge.com/"
    driver.get(url)
    time.sleep(10)
    
    driver.maximize_window()
    time.sleep(1)
    try:
        registro = 0
        # Laço da lógica principal
        for index, row in df.iterrows():
            
            # Declaração dos campos
            campo_primeiro_nome = wait.until(EC.presence_of_element_located((By.XPATH, paths.PRIMEIRO_NOME)))
            campo_sobrenome = wait.until(EC.presence_of_element_located((By.XPATH, paths.SOBRENOME)))
            campo_empresa = wait.until(EC.presence_of_element_located((By.XPATH, paths.NOME_EMPRESA)))
            campo_funcao = wait.until(EC.presence_of_element_located((By.XPATH, paths.FUNCAO)))
            campo_endereco = wait.until(EC.presence_of_element_located((By.XPATH, paths.ENDERECO)))
            campo_email = wait.until(EC.presence_of_element_located((By.XPATH, paths.EMAIL)))
            campo_telefone = wait.until(EC.presence_of_element_located((By.XPATH, paths.NUMERO_TELEFONE)))
            botao_enviar = wait.until(EC.element_to_be_clickable((By.XPATH, paths.BOTAO_ENVIAR)))
            
            # Tira os dados de cada linha da planilha
            primeiro_nome = row[0]
            sobrenome = row[1]
            empresa = row[2]
            funcao = row[3]
            endereco = row[4]
            email = row[5]
            telefone = row[6]
            
            dados_linha = [primeiro_nome, sobrenome, empresa, funcao, endereco, email, telefone]
            if any(pd.isna(x) or x == "" for x in dados_linha):
                logger.info(f"Linha {index} com campo vazio. Pulando...")
                
            # Preenche os campos - Limpa cada um antes por boa prática
            campo_primeiro_nome.clear()
            campo_primeiro_nome.send_keys(primeiro_nome)
            
            campo_sobrenome.clear()
            campo_sobrenome.send_keys(sobrenome)
            
            campo_empresa.clear()
            campo_empresa.send_keys(empresa)
            
            campo_funcao.clear()
            campo_funcao.send_keys(funcao)
            
            campo_endereco.clear()
            campo_endereco.send_keys(endereco)
            
            campo_email.clear()
            campo_email.send_keys(email)
            
            campo_telefone.clear()
            campo_telefone.send_keys(telefone)
            
            botao_enviar.click()
            
            registro += 1
            logger.info(f"REGISTRO {registro}: {primeiro_nome} - {sobrenome} - {empresa} - {funcao} - {endereco} - {email} - {telefone}.")
            
    except Exception as e:
        logger.error(f"Problema no looping da lógica principal. Erro: {e}")
except FileNotFoundError:
    logger.error(f"Erro: O arquivo Excel '{planilha}' não foi encontrado.")
except KeyError as e:
    logger.error(f"Erro: O índice de coluna {e} não foi encontrado.")
    logger.error("Isso geralmente significa que sua planilha tem menos colunas do que o script espera.")
except Exception as e:
    logger.exception(f"Um erro inesperado ocorreu: {e}")
finally:
    logger.info("Processamento concluído. Pressione Enter para fechar esta janela.")
    input()