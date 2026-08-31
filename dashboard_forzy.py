import streamlit as st
import time
from regras_rpa import MotorRegrasRPA

# Configuração da página do Digital Twin
st.set_page_config(page_title="Digital Twin - FORZY", layout="wide")

st.title("🏭 Digital Twin - Inteligência Operacional FORZY")
st.markdown("---")

# Instancia o robô de regras que lê o JSON gerado no Pilar 1
rpa = MotorRegrasRPA()

# Layout dividido em duas colunas para organização
col1, col2 = st.columns(2)

with col1:
    st.subheader("📡 Simulador de Telemetria")
    st.write("Ajuste a temperatura para testar a resposta automatizada do RPA.")
    
    # Slider para simular a variação de temperatura do motor
    temp_input = st.slider("Temperatura Atual do Motor (ºC)", min_value=50, max_value=200, value=120)
    btn_simular = st.button("Processar Leitura via RPA")

with col2:
    st.subheader("⚙️ Painel de Ação e Status")
    
    if btn_simular:
        with st.spinner("Analisando telemetria e cruzando com especificações técnicas..."):
            time.sleep(0.5) # Simula latência de processamento
            
            # Estrutura a leitura e envia para o seu motor de regras
            telemetria = {"tag_motor": "WEG-W22-220V", "temperatura_c": temp_input}
            resultado = rpa.processar_telemetria_sensores(telemetria)
            
            if resultado:
                st.write(f"**Identificação do Ativo:** {resultado['tag_motor']}")
                st.write(f"**Temperatura Registrada:** {resultado['temperatura_medida']} ºC")
                
                # Atualização dinâmica de status baseada no retorno do RPA
                if resultado['status_atualizado'] == 'Operação Normal':
                    st.success(f"Status Atual: {resultado['status_atualizado']}")
                    st.info(f"Recomendação: {resultado['acao_recomendada']}")
                elif resultado['status_atualizado'] == 'Alerta':
                    st.warning(f"Status Atual: {resultado['status_atualizado']}")
                    st.warning(f"Recomendação: {resultado['acao_recomendada']}")
                else:
                    st.error(f"Status Atual: {resultado['status_atualizado']}")
                    st.error(f"Ação Crítica: {resultado['acao_recomendada']}")