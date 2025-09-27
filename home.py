import os
import sys
import platform
import subprocess
import time
import zipfile
import requests
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import WebDriverException
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import NoSuchElementException, TimeoutException
from agents.agent import generate_viewer_response



list_mensages = []
max_messages = 10
streamer_name = "sacy"
stream_topics = "-Valorant\n-Valorant champions\n-League of legends\n-Jogos"
def verificar_instalacao_pacotes():
    """Verifica se os pacotes necessários estão instalados e os instala se necessário"""
    pacotes_necessarios = ['selenium', 'requests']

    try:
        for pacote in pacotes_necessarios:
            __import__(pacote)
        print("Todos os pacotes necessários já estão instalados.")
    except ImportError:
        print("Alguns pacotes necessários não estão instalados. Instalando...")
        try:
            subprocess.check_call([sys.executable, '-m', 'pip', 'install', *pacotes_necessarios])
            print("Pacotes instalados com sucesso!")
        except subprocess.CalledProcessError as e:
            print(f"Erro ao instalar pacotes: {e}")
            sys.exit(1)

def verificar_e_baixar_chromedriver():
    """Verifica se o ChromeDriver está instalado e baixa a versão correta se necessário"""
    try:
        # Tentar criar uma instância do ChromeDriver para verificar se está instalado
        service = Service()
        driver = webdriver.Chrome(service=service)
        driver.quit()
        print("ChromeDriver já está instalado e funcionando.")
        return True
    except (WebDriverException, Exception) as e:
        print(f"ChromeDriver não encontrado ou com problemas: {e}")
        print("Iniciando processo de download do ChromeDriver...")

        # Determinar a versão do Chrome instalada
        try:
            if platform.system() == "Windows":
                result = subprocess.run(
                    ['reg', 'query',
                     'HKEY_LOCAL_MACHINE\\SOFTWARE\\Microsoft\\Windows\\CurrentVersion\\App Paths\\chrome.exe', '/v',
                     'Path'],
                    capture_output=True, text=True
                )
                chrome_path = result.stdout.split()[-1] + '\\chrome.exe'
            else:
                chrome_path = subprocess.check_output(["which", "google-chrome"]).decode().strip()

            version = subprocess.check_output([chrome_path, "--version"]).decode()
            chrome_version = version.split()[2]  # Versão completa (ex: 114.0.5735.90)
            major_version = chrome_version.split('.')[0]  # Versão principal (ex: 114)
        except Exception as e:
            print(f"Não foi possível determinar a versão do Chrome: {e}")
            print("Instalando a versão mais recente do ChromeDriver...")
            major_version = None

        # Baixar o ChromeDriver correspondente
        try:
            if major_version:
                url = f"https://chromedriver.storage.googleapis.com/LATEST_RELEASE_{major_version}"
                latest_version = requests.get(url).text.strip()
                download_url = f"https://chromedriver.storage.googleapis.com/{latest_version}/chromedriver_{get_platform_suffix()}"
            else:
                download_url = "https://chromedriver.storage.googleapis.com/LATEST_RELEASE/chromedriver_linux64.zip"

            print(f"Baixando ChromeDriver de: {download_url}")

            # Criar diretório para o ChromeDriver se não existir
            driver_dir = os.path.join(os.path.expanduser("~"), "chromedriver")
            os.makedirs(driver_dir, exist_ok=True)

            # Baixar e extrair
            zip_path = os.path.join(driver_dir, "chromedriver.zip")
            response = requests.get(download_url)
            with open(zip_path, 'wb') as f:
                f.write(response.content)

            with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                zip_ref.extractall(driver_dir)

            # Tornar executável (Unix)
            if platform.system() != "Windows":
                driver_path = os.path.join(driver_dir, "chromedriver")
                os.chmod(driver_path, 0o755)

            # Adicionar ao PATH
            os.environ["PATH"] += os.pathsep + driver_dir
            print("ChromeDriver instalado com sucesso!")
            return True

        except Exception as e:
            print(f"Erro ao baixar ou instalar o ChromeDriver: {e}")
            return False

def get_platform_suffix():
    """Retorna o sufixo da plataforma para download do ChromeDriver"""
    system = platform.system()
    if system == "Windows":
        return "win32.zip"
    elif system == "Linux":
        return "linux64.zip"
    elif system == "Darwin":
        if platform.machine() == "arm64":
            return "mac_arm64.zip"
        else:
            return "mac64.zip"
    else:
        raise Exception("Sistema operacional não suportado")

def configurar_driver():
    """Configura e retorna uma instância do WebDriver do Chrome"""
    chrome_options = webdriver.ChromeOptions()
    #chrome_options.add_argument("--headless")  # Executa em modo headless
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    try:
        service = Service()
        driver = webdriver.Chrome(service=service, options=chrome_options)
        return driver
    except WebDriverException as e:
        print(f"Erro ao iniciar o WebDriver: {e}")
        sys.exit(1)

def configurar_driver_headless():

    chrome_options = webdriver.ChromeOptions()

    # Configurações essenciais para bypass
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--start-maximized")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")

    # Engana a detecção de headless
    chrome_options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option("useAutomationExtension", False)

    # Configurações avançadas para renderização
    chrome_options.add_argument("--disable-gpu")  # Às vezes necessário
    chrome_options.add_argument("--enable-webgl")
    chrome_options.add_argument("--disable-software-rasterizer")

    # Headless moderno (Chrome 94+)
    chrome_options.add_argument("--headless=new")  # Melhor renderização

    service = Service()
    driver = webdriver.Chrome(service=service, options=chrome_options)

    # Script para evitar detecção
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver
def get_chat_messages(driver):
    # Localizar o container principal do chat
    chat_container = WebDriverWait(driver, 15).until(
        EC.presence_of_element_located(
            (By.CSS_SELECTOR, '[data-test-selector="chat-scrollable-area__message-container"]'))
    )
    while True:
        print("Chat messages")
        print(chat_container.text)
        time.sleep(2)
    try:

        print("Chat container")
        print(chat_container.text)
        # Buscar todas as mensagens visíveis
        messages = chat_container.find_elements(By.CSS_SELECTOR, '[data-a-target="chat-line-message"]')
        print("AQUI 1")
        print(messages)

        chat_data = []

        for message in messages:
            try:
                print("AQUI 2")
                print(message.text)
                # Extrair username (usando data-test-selector)
                username = message.find_element(
                    By.CSS_SELECTOR, '[data-test-selector="message-username"]'
                ).text

                # Extrair texto da mensagem (usando data-a-target)
                text = message.find_element(
                    By.CSS_SELECTOR, '[data-a-target="chat-message-text"]'
                ).text

                chat_data.append({
                    'username': username,
                    'message': text
                })

            except NoSuchElementException:
                # Ignorar mensagens sem username/texto (system messages, etc)
                continue

        return chat_data

    except TimeoutException:
        print("Chat container não encontrado")
        return []
    except Exception as e:
        print(f"Erro ao buscar mensagens: {str(e)}")
        return []

def monitorar_chat(driver):
    try:
        # 1. Verificar se há iframe do chat e mudar para ele
        try:
            chat_frame = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "iframe[title='Chat da Twitch']"))
            )
            driver.switch_to.frame(chat_frame)
            print("Mudou para o iframe do chat")
        except:
            print("Nenhum iframe do chat encontrado - continuando no DOM principal")

        # 2. Esperar pelo container do chat
        chat_container = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, '[data-test-selector="chat-scrollable-area__message-container"]'))
        )
        print("Container do chat encontrado")

        # 3. Monitorar mensagens continuamente
        ultima_mensagem = ""
        while True:
            # Buscar todas as mensagens visíveis
            mensagens = chat_container.find_elements(
                By.CSS_SELECTOR, '[data-a-target="chat-line-message"]')

            if mensagens:
                # Pegar a última mensagem
                nova_mensagem = mensagens[-1].text

                if nova_mensagem != ultima_mensagem and nova_mensagem.strip():
                    ultima_mensagem = nova_mensagem

                    # Extração detalhada (opcional)
                    try:
                        username = mensagens[-1].find_element(
                            By.CSS_SELECTOR, '[data-test-selector="message-username"]'
                        ).text
                        texto = mensagens[-1].find_element(
                            By.CSS_SELECTOR, '[data-a-target="chat-message-text"]'
                        ).text
                        #print(f"Detalhado: {username}: {texto}")
                        if len(list_mensages) >= 10:
                            chat_history = ""
                            for i in list_mensages:
                                chat_history+=f"{i}\n"

                            print("Chat history")
                            print(chat_history)
                            viewer_bot = generate_viewer_response(streamer_name,chat_history,stream_topics)
                            print(f"Viewer bot : {viewer_bot}")
                            list_mensages.pop(0)
                            list_mensages.append(f"{username}: {texto}")
                        else:
                            list_mensages.append(f"{username}: {texto}")
                    except Exception as e:
                        pass
                        #print("Não foi possível extrair detalhes:", str(e))

            time.sleep(1)

    except Exception as e:
        print("Erro ao monitorar chat:", str(e))
    finally:
        # Voltar ao contexto principal (se estava em iframe)
        driver.switch_to.default_content()

def main():
    # Verificar e instalar pacotes se necessário
    verificar_instalacao_pacotes()

    # Verificar e instalar ChromeDriver se necessário
    if not verificar_e_baixar_chromedriver():
        print("Não foi possível configurar o ChromeDriver automaticamente.")
        print("Por favor, instale manualmente o ChromeDriver compatível com sua versão do Chrome.")
        sys.exit(1)

    # Configurar o driver do Selenium
    driver = configurar_driver_headless()

    try:
        # Exemplo de uso: acessar o Google
        driver.get(f"https://www.twitch.tv/{streamer_name}")
        print(f"Título da página: {driver.title}")
        #streamer_name = driver.find_element(By.CSS_SELECTOR,"#live-channel-stream-information > div > div > div.Layout-sc-1xcs6mc-0.kYbRHX > div.Layout-sc-1xcs6mc-0.evfzyg > div.Layout-sc-1xcs6mc-0.denZNh.metadata-layout__support > div.Layout-sc-1xcs6mc-0.jjAyLi > div > a > h1")
        #print("Streamer name: ", streamer_name.text)
        monitorar_chat(driver)

    finally:
        driver.quit()
        print("Navegador fechado.")


if __name__ == "__main__":
    main()