# Importações
import logging
import os
import sys
import pandas as pd
import paths
import shutil
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager # O que permite ter o webdriver mais atualizado possível

def configurar_log():
    # Formatação dos logs
    log_formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    logger = logging.getLogger()
    logger.setLevel(logging.DEBUG)
    
    # Evita duplicidade
    if logger.hasHandlers():
        logger.handlers.clear()

    # Criação do arquivo que armazena os logs 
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
    
    return logger

def inicializar_driver():
    # Configurando o webdriver
    chrome_options = Options()
    #chrome_options.add_argument("--headless")  # Descomente se quiser rodar em segundo plano  #ativa o modo headless, que executa o Chrome
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument(r"--profile-directory=Default")
    chrome_options.add_experimental_option("detach", True)

    # Inicializa o navegador
    service = Service(ChromeDriverManager().install())# Implementando o ChromeDriverManager
    driver = webdriver.Chrome(service=service, options=chrome_options)
    wait = WebDriverWait(driver, 30)
    
    return driver, wait

def obter_diretorios(logger):
    # Lógica que faz com que procure o diretório onde está o script ou app(.exe)
    # Essa primeira checagem serve para caso eu queira buildar com pyinstaller a minha aplicação
    # Sem essa checagem o .exe usa como referência um caminho específico do sistema
    if getattr(sys, 'frozen', False) and hasattr(sys, '_MEIPASS'):
        pasta = os.path.dirname(os.path.abspath(sys.executable))
    else:
        pasta = os.path.dirname(os.path.abspath(__file__))

    # Pega pasta processados
    pasta_processados = os.path.join(pasta, "processados")

    # Gera a pasta processados no diretório onde está, caso não exista uma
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
        
    # Pega a planilha presente na pasta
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

    return pasta, pasta_processados, planilha

def mover_arquivo(planilha, pasta_processados, logger):
    # Move o arquivo processado para a pasta de processados    
    try:
        shutil.move(planilha, pasta_processados)
        logger.info("Arquivo movido com sucesso.")
    except Exception as e:
        logger.error(f"Problema ao mover o arquivo para a pasta processados. Erro: {e}")

def executar_robo(driver, wait, planilha, logger):
    try:
        # Lendo dados da planilha       
        logger.info(f"Lendo dados da planilha: {planilha}")
        df = pd.read_excel(# Configurando como será pego os dados
            planilha, # Localização planilha
            sheet_name = "Sheet1", # Nome da aba do excel
            header=None, # Informo que não tem cabeçalho para ser mais específico no processo abaixo
            skiprows=1,
            usecols=range(7)# Informo a quantidade de colunas que serão utilizadas
        )
        logger.info(f"Dataframe carregado com {len(df)} linhas.")
        
        # Acessando o site
        url = "https://rpachallenge.com/"
        driver.get(url)
        
        # Lógica principal de webscraping
        try:
            # Clica no botão que Starta o desafio
            botao_start = wait.until(EC.element_to_be_clickable((By.XPATH, paths.BOTAO_START)))
            botao_start.click()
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
                
                # Armazena todas as informações da linha em uma lista
                dados_linha = [primeiro_nome, sobrenome, empresa, funcao, endereco, email, telefone]
                # Checa se na lista há algum valor nulo/Nan/""(vazio) - Forma que simplifica o processo, invés de primeiro_nome or ... or ... or ... == ...| Ou qualquer outra maneira
                if any(pd.isna(x) or x == "" for x in dados_linha):
                    logger.info(f"Linha {index} com campo vazio. Pulando...")
                    continue
                    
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
                # Log informando linha por linha
                logger.info(f"REGISTRO {registro}: {primeiro_nome} - {sobrenome} - {empresa} - {funcao} - {endereco} - {email} - {telefone}.")

        except Exception as e:
            logger.error(f"Problema no looping da lógica principal. Erro: {e}")
            
    except Exception as e:
        logger.error(f"Erro ao ler planilha ou iniciar processo: {e}")
        
if __name__ == "__main__":
    logger = configurar_log()
    
    try:
        # Chama as funções modulares
        pasta_raiz, pasta_proc, planilha_atual = obter_diretorios(logger)
        
        # Chama o driver
        driver, wait = inicializar_driver()
        
        # Chama o executar robô com a lógica principal
        executar_robo(driver, wait, planilha_atual, logger)
        
        # Chama o mover arquivo
        mover_arquivo(planilha_atual, pasta_proc, logger)
        
    except FileNotFoundError:
        logger.error(f"Erro: O arquivo Excel não foi encontrado.")
    except KeyError as e:
        logger.error(f"Erro: O índice de coluna {e} não foi encontrado.")
        logger.error("Isso geralmente significa que sua planilha tem menos colunas do que o script espera.")
    except Exception as e:
        logger.exception(f"Um erro inesperado ocorreu: {e}")
    # Serve para aguardar uma interação do usuário, caso seja realizada a aplicação .exe faz com que dê para visualizar os logs e até mesmo um possível erro
    finally:
        logger.info("Processamento concluído. Pressione Enter para fechar esta janela.")
        input()