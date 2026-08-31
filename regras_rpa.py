import json
import logging
import time
import sqlite3
from datetime import datetime

# Configuração de log exigida na avaliação de Qualidade de Código
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

class MotorRegrasRPA:
    def __init__(self, arquivo_contexto="dados_tecnicos_motor.json"):
        self.arquivo_contexto = arquivo_contexto
        self.dados_tecnicos = self._carregar_contexto_scraping()
        self._inicializar_banco()

    def _inicializar_banco(self):
        # Cria um banco de dados local real para gravar os eventos do Digital Twin
        try:
            conn = sqlite3.connect('historico_digital_twin.db')
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS log_eventos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT,
                    tag_motor TEXT,
                    temperatura REAL,
                    status TEXT,
                    acao_recomendada TEXT
                )
            ''')
            conn.commit()
            conn.close()
        except Exception as e:
            logging.error(f"Erro ao inicializar banco de dados: {e}")

    def _carregar_contexto_scraping(self):
        try:
            with open(self.arquivo_contexto, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            logging.error(f"Erro ao carregar o arquivo JSON: {e}")
            return None

    def processar_telemetria_sensores(self, dados_sensor):
        logging.info(f"RPA: Processando telemetria do ativo {dados_sensor['tag_motor']}...")
        time.sleep(0.5) 
        
        try:
            limite_temp = self.dados_tecnicos['limites_operacionais']['limite_temp_tolerancia_c']
            temp_atual = dados_sensor['temperatura_c']
            url_guia = self.dados_tecnicos['documentacao']['troubleshooting_url']

            status = "Operação Normal"
            acao_sugerida = "Continuar monitoramento padrão."
            
            if temp_atual >= limite_temp:
                status = "Crítico/Manutenção"
                acao_sugerida = f"Parada imediata! Limite excedido. Guia: {url_guia}"
            elif temp_atual >= (limite_temp * 0.90): 
                status = "Alerta"
                acao_sugerida = "Inspecionar sistema de ventilação. Temperatura alta."

            registro_evento = {
                "timestamp": datetime.now().isoformat(),
                "tag_motor": dados_sensor['tag_motor'],
                "temperatura_medida": temp_atual,
                "status_atualizado": status,
                "acao_recomendada": acao_sugerida
            }

            self._atualizar_banco_dados(registro_evento)
            return registro_evento

        except Exception as e:
            logging.error(f"Erro no motor de regras do RPA: {e}")
            return None

    def _atualizar_banco_dados(self, registro):
        # Gravação (INSERT) autônoma no banco de dados
        try:
            conn = sqlite3.connect('historico_digital_twin.db')
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO log_eventos (timestamp, tag_motor, temperatura, status, acao_recomendada)
                VALUES (?, ?, ?, ?, ?)
            ''', (registro['timestamp'], registro['tag_motor'], registro['temperatura_medida'], 
                  registro['status_atualizado'], registro['acao_recomendada']))
            conn.commit()
            conn.close()
            
            logging.info(f"BD ATUALIZADO: Status '{registro['status_atualizado']}' salvo com sucesso.")
            if registro['status_atualizado'] != 'Operação Normal':
                logging.warning(f"AÇÃO AUTOMÁTICA: {registro['acao_recomendada']}")
            logging.info("-" * 50)
        except Exception as e:
            logging.error(f"Falha na integração com o banco de dados: {e}")