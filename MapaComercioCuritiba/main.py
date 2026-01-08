#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Sistema de Modelagem Matemática da Dinâmica Comercial de Curitiba
===================================================================

Este programa executa uma simulação completa da dinâmica comercial
nos 75 bairros de Curitiba usando equações diferenciais parciais.

Componentes:
1. Dados geográficos reais dos bairros
2. Dados comerciais reais (IBGE, Prefeitura de Curitiba)
3. Modelo matemático com EDPs
4. Simulação temporal
5. Geração de mapas
6. Geração de gráficos
7. Relatório completo

Autor: Luiz Tiago Wilcke
Data: Janeiro 2026
"""

import os
import sys
import numpy as np
import pandas as pd
import warnings

warnings.filterwarnings('ignore')

# Diretório base
DIRETORIO_BASE = os.path.dirname(os.path.abspath(__file__))

# Importar módulos
from modulo_dados_geograficos import carregar_dados_geograficos
from modulo_dados_comerciais import carregar_dados_comerciais
from modulo_modelo_matematico import criar_modelo, ParametrosModelo, AnalisadorDinamica
from modulo_simulacao import SimuladorDinamicaCuritiba, TipoCenario
from modulo_visualizacao_mapas import criar_gerador_mapas
from modulo_graficos import criar_gerador_graficos
from modulo_relatorio import criar_gerador_relatorios


def criar_diretorios():
    """Cria estrutura de diretórios para saída."""
    diretorios = [
        os.path.join(DIRETORIO_BASE, 'mapas'),
        os.path.join(DIRETORIO_BASE, 'graficos'),
        os.path.join(DIRETORIO_BASE, 'relatorio'),
        os.path.join(DIRETORIO_BASE, 'dados'),
    ]
    for d in diretorios:
        os.makedirs(d, exist_ok=True)
    return diretorios


def main():
    """
    Função principal que executa todo o pipeline de análise.
    """
    print("=" * 80)
    print("  SISTEMA DE MODELAGEM MATEMÁTICA DA DINÂMICA COMERCIAL DE CURITIBA")
    print("  Autor: Luiz Tiago Wilcke")
    print("=" * 80)
    print()
    
    # Criar diretórios
    print("[SETUP] Criando estrutura de diretórios...")
    diretorios = criar_diretorios()
    dir_mapas, dir_graficos, dir_relatorio, dir_dados = diretorios
    
    # =========================================================================
    # ETAPA 1: Carregar dados
    # =========================================================================
    print("\n" + "=" * 80)
    print("  ETAPA 1: CARREGAMENTO DE DADOS")
    print("=" * 80)
    
    print("\n[1.1] Carregando dados geográficos de Curitiba...")
    dados_geo = carregar_dados_geograficos()
    gdf_bairros = dados_geo.get_geodataframe()
    
    print("\n[1.2] Carregando dados comerciais reais...")
    dados_comerciais = carregar_dados_comerciais()
    df_comerciais = dados_comerciais.obter_dataframe()
    
    print("\n[1.3] Estatísticas gerais:")
    stats = dados_comerciais.obter_estatisticas_gerais()
    print(f"  • Total de bairros: {len(dados_geo.BAIRROS_CURITIBA)}")
    print(f"  • População total (2022): {stats['populacao_total']:,}")
    print(f"  • Total de empresas: {stats['total_empresas']:,}")
    print(f"  • Novas empresas (2024): {stats['novas_empresas_2024']:,}")
    print(f"  • Renda média: R$ {stats['renda_media']:,.2f}")
    
    # Salvar dados
    df_comerciais.to_csv(os.path.join(dir_dados, 'dados_comerciais_curitiba.csv'), index=False)
    print(f"\n✓ Dados salvos em: {dir_dados}/dados_comerciais_curitiba.csv")
    
    # =========================================================================
    # ETAPA 2: Criar e executar simulação
    # =========================================================================
    print("\n" + "=" * 80)
    print("  ETAPA 2: SIMULAÇÃO MATEMÁTICA")
    print("=" * 80)
    
    print("\n[2.1] Inicializando simulador...")
    simulador = SimuladorDinamicaCuritiba()
    
    print("\n[2.2] Executando simulação - Cenário Natural (10 anos)...")
    resultado_natural = simulador.simular(
        cenario=TipoCenario.NATURAL,
        tempo_anos=10.0,
        n_passos=100
    )
    
    print("\n[2.3] Executando simulação - Cenário de Crescimento...")
    resultado_crescimento = simulador.simular(
        cenario=TipoCenario.CRESCIMENTO,
        tempo_anos=10.0,
        n_passos=100
    )
    
    print("\n[2.4] Executando simulação - Cenário de Declínio...")
    resultado_declinio = simulador.simular(
        cenario=TipoCenario.DECLINIO,
        tempo_anos=10.0,
        n_passos=100
    )
    
    # Usar resultado natural como principal
    resultado = resultado_natural
    
    # =========================================================================
    # ETAPA 3: Gerar mapas
    # =========================================================================
    print("\n" + "=" * 80)
    print("  ETAPA 3: GERAÇÃO DE MAPAS")
    print("=" * 80)
    
    print("\n[3.1] Inicializando gerador de mapas...")
    gerador_mapas = criar_gerador_mapas(gdf_bairros, dir_mapas)
    
    # Preparar dados para mapas
    df_mapa = simulador.obter_dados_para_mapa(resultado)
    
    # Adicionar potencial de atratividade
    potencial = simulador.modelo.calcular_potencial_atratividade(
        simulador.populacao, simulador.renda
    )
    df_mapa['potencial'] = potencial
    
    print("\n[3.2] Gerando mapa de densidade comercial inicial...")
    df_inicial = pd.DataFrame({
        'nome_bairro': simulador.bairros,
        'densidade_comercial': resultado.estado_inicial
    })
    gerador_mapas.mapa_densidade_comercial(
        df_inicial,
        titulo='Densidade Comercial Inicial - Curitiba',
        nome_arquivo='mapa_densidade_inicial.png'
    )
    
    print("\n[3.3] Gerando mapa de densidade comercial final...")
    gerador_mapas.mapa_densidade_comercial(
        df_mapa,
        titulo='Densidade Comercial Final (após 10 anos) - Curitiba',
        nome_arquivo='mapa_densidade_final.png'
    )
    
    print("\n[3.4] Gerando mapa de variação comercial...")
    gerador_mapas.mapa_variacao_comercial(
        df_mapa,
        titulo='Variação Comercial Simulada (10 anos) - Curitiba',
        nome_arquivo='mapa_variacao.png'
    )
    
    print("\n[3.5] Gerando mapa de potencial de atratividade...")
    gerador_mapas.mapa_potencial_atratividade(
        df_mapa,
        titulo='Potencial de Atratividade Comercial - Curitiba',
        nome_arquivo='mapa_potencial.png'
    )
    
    print("\n[3.6] Gerando mapa de clusters...")
    gerador_mapas.mapa_clusters(
        df_mapa,
        resultado.metricas.get('clusters', {}),
        titulo='Clusters de Atividade Comercial - Curitiba',
        nome_arquivo='mapa_clusters.png'
    )
    
    print("\n[3.7] Gerando mapa comparativo (inicial vs final)...")
    df_final = df_mapa.copy()
    gerador_mapas.mapa_comparativo(
        df_inicial, df_final,
        titulo='Comparação: Estado Inicial vs Final da Simulação',
        nome_arquivo='mapa_comparativo.png'
    )
    
    # =========================================================================
    # ETAPA 4: Gerar gráficos
    # =========================================================================
    print("\n" + "=" * 80)
    print("  ETAPA 4: GERAÇÃO DE GRÁFICOS")
    print("=" * 80)
    
    print("\n[4.1] Inicializando gerador de gráficos...")
    gerador_graficos = criar_gerador_graficos(dir_graficos)
    
    print("\n[4.2] Gerando gráfico de evolução temporal...")
    gerador_graficos.grafico_evolucao_temporal(
        resultado.tempos,
        resultado.historico_comercio,
        resultado.bairros,
        bairros_destaque=['Centro', 'Cidade Industrial', 'Batel', 'Água Verde', 
                          'Sítio Cercado', 'Boqueirão', 'Portão', 'Cajuru',
                          'Santa Felicidade', 'Rebouças'],
        titulo='Evolução Temporal da Densidade Comercial - Curitiba'
    )
    
    print("\n[4.3] Gerando matriz de correlação...")
    variaveis_corr = ['populacao_2022', 'renda_media', 'total_empresas', 
                      'novas_empresas_2024', 'densidade_comercial', 'densidade_pop']
    gerador_graficos.grafico_correlacao(
        df_comerciais,
        variaveis_corr,
        titulo='Matriz de Correlação - Variáveis Comerciais de Curitiba'
    )
    
    print("\n[4.4] Gerando diagrama de fase...")
    gerador_graficos.grafico_diagrama_fase(
        resultado.historico_comercio,
        resultado.bairros,
        'Centro',
        'Cidade Industrial',
        titulo='Diagrama de Fase: Centro vs Cidade Industrial'
    )
    
    print("\n[4.5] Gerando superfície 3D...")
    gerador_graficos.grafico_superficie_3d(
        resultado.tempos,
        resultado.historico_comercio,
        resultado.bairros,
        titulo='Superfície de Evolução Comercial - Curitiba'
    )
    
    print("\n[4.6] Gerando histogramas de distribuição...")
    gerador_graficos.grafico_histogramas(
        df_comerciais,
        ['populacao_2022', 'renda_media', 'total_empresas', 'densidade_comercial'],
        titulo='Distribuição das Variáveis Comerciais - Curitiba'
    )
    
    print("\n[4.7] Gerando scatter plot multivariado...")
    gerador_graficos.grafico_scatter_multiplo(
        df_comerciais,
        x='populacao_2022',
        y='total_empresas',
        hue='renda_media',
        titulo='Relação: População vs Empresas (cor = Renda)'
    )
    
    print("\n[4.8] Gerando ranking de bairros...")
    gerador_graficos.grafico_barras_ranking(
        df_comerciais,
        'nome_bairro',
        'total_empresas',
        top_n=15,
        titulo='Top 15 Bairros por Número de Empresas - Curitiba'
    )
    
    print("\n[4.9] Gerando gráfico das equações do modelo...")
    gerador_graficos.grafico_equacoes_modelo()
    
    # =========================================================================
    # ETAPA 5: Gerar relatórios
    # =========================================================================
    print("\n" + "=" * 80)
    print("  ETAPA 5: GERAÇÃO DE RELATÓRIOS")
    print("=" * 80)
    
    print("\n[5.1] Inicializando gerador de relatórios...")
    gerador_relatorios = criar_gerador_relatorios(dir_relatorio)
    
    # Preparar dados para relatório
    resultados_dict = {
        'cenario': resultado.cenario.value,
        'metricas': resultado.metricas,
        'analise_estabilidade': resultado.analise_estabilidade,
        'previsoes': resultado.previsoes
    }
    
    print("\n[5.2] Gerando relatório em Markdown...")
    gerador_relatorios.gerar_relatorio_completo(resultados_dict, df_comerciais)
    
    print("\n[5.3] Gerando relatório em HTML...")
    imagens_relatorio = [
        os.path.join('..', 'mapas', 'mapa_densidade_final.png'),
        os.path.join('..', 'mapas', 'mapa_variacao.png'),
        os.path.join('..', 'graficos', 'evolucao_temporal.png'),
        os.path.join('..', 'graficos', 'correlacao.png'),
    ]
    gerador_relatorios.gerar_relatorio_html(resultados_dict, df_comerciais, imagens_relatorio)
    
    # =========================================================================
    # ETAPA 6: Resumo final
    # =========================================================================
    print("\n" + "=" * 80)
    print("  RESUMO FINAL")
    print("=" * 80)
    
    print("\n" + simulador.gerar_relatorio_cenario(resultado))
    
    print("\n" + "=" * 80)
    print("  ARQUIVOS GERADOS")
    print("=" * 80)
    
    print(f"\n📁 Mapas gerados em: {dir_mapas}/")
    for f in os.listdir(dir_mapas):
        if f.endswith('.png'):
            print(f"   • {f}")
    
    print(f"\n📁 Gráficos gerados em: {dir_graficos}/")
    for f in os.listdir(dir_graficos):
        if f.endswith('.png'):
            print(f"   • {f}")
    
    print(f"\n📁 Relatórios gerados em: {dir_relatorio}/")
    for f in os.listdir(dir_relatorio):
        print(f"   • {f}")
    
    print(f"\n📁 Dados salvos em: {dir_dados}/")
    for f in os.listdir(dir_dados):
        print(f"   • {f}")
    
    print("\n" + "=" * 80)
    print("  ✓ ANÁLISE CONCLUÍDA COM SUCESSO!")
    print("  Autor: Luiz Tiago Wilcke")
    print("=" * 80)
    
    return {
        'simulador': simulador,
        'resultados': [resultado_natural, resultado_crescimento, resultado_declinio],
        'dados_geo': dados_geo,
        'dados_comerciais': dados_comerciais
    }


if __name__ == "__main__":
    try:
        resultados = main()
    except Exception as e:
        print(f"\n❌ Erro durante a execução: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
