#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de Simulação de Dinâmica Comercial
==========================================

Este módulo integra os dados geográficos, comerciais e o modelo matemático
para executar simulações completas da dinâmica comercial de Curitiba.

Simula cenários como:
- Evolução natural do comércio
- Impacto de novos empreendimentos
- Declínio de áreas comerciais
- Gentrificação comercial

Autor: Luiz Tiago Wilcke
Data: Janeiro 2026
"""

import numpy as np
import pandas as pd
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional
from enum import Enum

from modulo_dados_geograficos import DadosGeograficosCuritiba, carregar_dados_geograficos
from modulo_dados_comerciais import DadosComerciaisCuritiba, carregar_dados_comerciais
from modulo_modelo_matematico import (
    ModeloMatematicoCuritiba, 
    ParametrosModelo,
    AnalisadorDinamica,
    criar_modelo
)


class TipoCenario(Enum):
    """Tipos de cenários de simulação."""
    NATURAL = "natural"  # Evolução natural sem intervenção
    CRESCIMENTO = "crescimento"  # Estímulo ao crescimento
    DECLINIO = "declínio"  # Cenário de recessão
    GENTRIFICACAO = "gentrificação"  # Mudança de perfil comercial
    CHOQUE_EXTERNO = "choque_externo"  # Evento disruptivo


@dataclass
class ResultadoSimulacao:
    """Estrutura para armazenar resultados da simulação."""
    cenario: TipoCenario
    tempos: np.ndarray
    historico_comercio: np.ndarray
    estado_inicial: np.ndarray
    estado_final: np.ndarray
    bairros: List[str]
    metricas: Dict
    analise_estabilidade: Dict
    previsoes: Dict


class SimuladorDinamicaCuritiba:
    """
    Simulador integrado da dinâmica comercial de Curitiba.
    
    Integra dados reais com o modelo matemático para simular
    a evolução temporal do comércio nos bairros.
    """
    
    def __init__(self):
        """Inicializa o simulador carregando todos os dados necessários."""
        print("=" * 70)
        print("SIMULADOR DE DINÂMICA COMERCIAL DE CURITIBA")
        print("Autor: Luiz Tiago Wilcke")
        print("=" * 70)
        
        # Carregar dados geográficos
        print("\n[1/4] Carregando dados geográficos...")
        self.dados_geo = carregar_dados_geograficos()
        
        # Carregar dados comerciais
        print("[2/4] Carregando dados comerciais...")
        self.dados_comerciais = carregar_dados_comerciais()
        
        # Lista de bairros
        self.bairros = self.dados_geo.BAIRROS_CURITIBA
        self.n_bairros = len(self.bairros)
        
        # Preparar vetores de dados
        print("[3/4] Preparando vetores de dados...")
        self._preparar_vetores()
        
        # Criar modelo matemático
        print("[4/4] Criando modelo matemático...")
        self.parametros = ParametrosModelo()
        self.modelo = criar_modelo(
            self.n_bairros,
            self.dados_geo.matriz_adjacencia,
            self.parametros
        )
        
        # Analisador
        self.analisador = AnalisadorDinamica(self.modelo)
        
        # Resultados
        self.resultados: List[ResultadoSimulacao] = []
        
        print("\n" + "=" * 70)
        print("✓ Simulador inicializado com sucesso!")
        print(f"  • Bairros: {self.n_bairros}")
        print(f"  • População total: {self.populacao.sum():,.0f}")
        print(f"  • Total de empresas: {self.densidade_comercial_inicial.sum():,.0f}")
        print("=" * 70)
    
    def _preparar_vetores(self):
        """Prepara vetores de dados para a simulação."""
        # Criar mapeamento bairro -> índice
        self.bairro_para_idx = {b: i for i, b in enumerate(self.bairros)}
        
        # Vetores de dados reais
        self.populacao = self.dados_comerciais.obter_vetor_populacao(self.bairros)
        self.renda = self.dados_comerciais.obter_vetor_renda(self.bairros)
        self.densidade_comercial_inicial = self.dados_comerciais.obter_vetor_densidade_comercial(self.bairros)
        
        # Normalizar para escala do modelo
        self.densidade_comercial_inicial = np.maximum(self.densidade_comercial_inicial, 1.0)
        
        # Calcular capacidades de suporte locais
        self.capacidade_suporte = self._calcular_capacidade_suporte()
    
    def _calcular_capacidade_suporte(self) -> np.ndarray:
        """
        Calcula a capacidade de suporte comercial para cada bairro.
        
        Baseado em:
        - População
        - Renda
        - Área
        """
        # K = f(população, renda, área)
        pop_norm = self.populacao / self.populacao.max()
        renda_norm = self.renda / self.renda.max()
        
        # Capacidade de suporte proporcional à população e renda
        K = 500 * pop_norm + 300 * renda_norm
        
        return K
    
    def configurar_cenario(self, tipo: TipoCenario) -> ParametrosModelo:
        """
        Configura parâmetros do modelo para diferentes cenários.
        
        Args:
            tipo: Tipo de cenário
            
        Returns:
            Parâmetros configurados
        """
        params = ParametrosModelo()
        
        if tipo == TipoCenario.NATURAL:
            # Parâmetros padrão
            pass
        
        elif tipo == TipoCenario.CRESCIMENTO:
            params.taxa_crescimento = 0.08  # Crescimento mais rápido
            params.taxa_mortalidade = 0.015  # Menos fechamentos
            params.coef_difusao = 0.15  # Mais espalhamento
        
        elif tipo == TipoCenario.DECLINIO:
            params.taxa_crescimento = 0.02  # Crescimento lento
            params.taxa_mortalidade = 0.05  # Mais fechamentos
            params.coef_difusao = 0.05  # Menos espalhamento
        
        elif tipo == TipoCenario.GENTRIFICACAO:
            params.peso_renda = 0.7  # Maior peso da renda
            params.peso_populacao = 0.2
            params.intensidade_competicao = 0.2  # Mais competição
        
        elif tipo == TipoCenario.CHOQUE_EXTERNO:
            params.taxa_mortalidade = 0.1  # Choque inicial
            params.taxa_crescimento = 0.06  # Recuperação
            params.coef_difusao = 0.2  # Redistribuição
        
        return params
    
    def simular(
        self,
        cenario: TipoCenario = TipoCenario.NATURAL,
        tempo_anos: float = 10.0,
        n_passos: int = 100,
        condicao_inicial: Optional[np.ndarray] = None
    ) -> ResultadoSimulacao:
        """
        Executa a simulação para um cenário específico.
        
        Args:
            cenario: Tipo de cenário
            tempo_anos: Tempo de simulação em anos
            n_passos: Número de passos de tempo
            condicao_inicial: Estado inicial (opcional)
            
        Returns:
            Resultado da simulação
        """
        print(f"\n[Simulação] Cenário: {cenario.value}")
        print(f"  Tempo: {tempo_anos} anos, Passos: {n_passos}")
        
        # Configurar parâmetros do cenário
        self.modelo.params = self.configurar_cenario(cenario)
        
        # Condição inicial
        if condicao_inicial is None:
            C0 = self.densidade_comercial_inicial.copy()
        else:
            C0 = condicao_inicial.copy()
        
        # Executar simulação
        tempos, historico = self.modelo.simular(
            C0,
            self.populacao,
            self.renda,
            tempo_simulacao=tempo_anos,
            n_passos=n_passos
        )
        
        # Garantir valores não negativos
        historico = np.maximum(historico, 0)
        
        # Análise de estabilidade do estado final
        analise_estab = self.modelo.analisar_estabilidade(historico[-1])
        
        # Calcular métricas
        metricas = self._calcular_metricas(historico, tempos)
        
        # Previsões
        previsoes = self.analisador.prever_tendencia(historico, tempos, horizonte=5.0)
        
        # Criar resultado
        resultado = ResultadoSimulacao(
            cenario=cenario,
            tempos=tempos,
            historico_comercio=historico,
            estado_inicial=C0,
            estado_final=historico[-1],
            bairros=self.bairros,
            metricas=metricas,
            analise_estabilidade=analise_estab,
            previsoes=previsoes
        )
        
        self.resultados.append(resultado)
        
        print(f"✓ Simulação concluída!")
        print(f"  Estado inicial médio: {C0.mean():.2f}")
        print(f"  Estado final médio: {historico[-1].mean():.2f}")
        print(f"  Variação: {((historico[-1].mean() / C0.mean()) - 1) * 100:.1f}%")
        
        return resultado
    
    def _calcular_metricas(
        self,
        historico: np.ndarray,
        tempos: np.ndarray
    ) -> Dict:
        """Calcula métricas da simulação."""
        estado_inicial = historico[0]
        estado_final = historico[-1]
        
        # Variação total
        variacao_total = estado_final.sum() - estado_inicial.sum()
        variacao_percentual = (variacao_total / estado_inicial.sum()) * 100
        
        # Entropia (diversidade espacial)
        entropia_inicial = self.analisador.calcular_entropia_espacial(estado_inicial)
        entropia_final = self.analisador.calcular_entropia_espacial(estado_final)
        
        # Gini (desigualdade)
        gini_inicial = self.analisador.calcular_indice_gini(estado_inicial)
        gini_final = self.analisador.calcular_indice_gini(estado_final)
        
        # Moran (autocorrelação espacial)
        moran_inicial = self.analisador.calcular_indice_moran(
            estado_inicial, self.dados_geo.matriz_adjacencia
        )
        moran_final = self.analisador.calcular_indice_moran(
            estado_final, self.dados_geo.matriz_adjacencia
        )
        
        # Identificar clusters
        clusters = self.analisador.identificar_clusters(estado_final)
        
        # Bairros com maior crescimento/declínio
        variacao_por_bairro = estado_final - estado_inicial
        idx_maior_crescimento = np.argsort(variacao_por_bairro)[-5:][::-1]
        idx_maior_declinio = np.argsort(variacao_por_bairro)[:5]
        
        return {
            'variacao_total': variacao_total,
            'variacao_percentual': variacao_percentual,
            'entropia_inicial': entropia_inicial,
            'entropia_final': entropia_final,
            'delta_entropia': entropia_final - entropia_inicial,
            'gini_inicial': gini_inicial,
            'gini_final': gini_final,
            'delta_gini': gini_final - gini_inicial,
            'moran_inicial': moran_inicial,
            'moran_final': moran_final,
            'delta_moran': moran_final - moran_inicial,
            'clusters': clusters,
            'bairros_maior_crescimento': [self.bairros[i] for i in idx_maior_crescimento],
            'bairros_maior_declinio': [self.bairros[i] for i in idx_maior_declinio],
            'variacao_por_bairro': variacao_por_bairro,
            'media_inicial': estado_inicial.mean(),
            'media_final': estado_final.mean(),
            'desvio_inicial': estado_inicial.std(),
            'desvio_final': estado_final.std(),
        }
    
    def simular_multiplos_cenarios(
        self,
        tempo_anos: float = 10.0,
        n_passos: int = 100
    ) -> List[ResultadoSimulacao]:
        """
        Simula todos os cenários disponíveis.
        
        Returns:
            Lista de resultados
        """
        resultados = []
        
        for cenario in TipoCenario:
            resultado = self.simular(
                cenario=cenario,
                tempo_anos=tempo_anos,
                n_passos=n_passos
            )
            resultados.append(resultado)
        
        return resultados
    
    def obter_dados_para_mapa(
        self,
        resultado: ResultadoSimulacao,
        tempo_idx: int = -1
    ) -> pd.DataFrame:
        """
        Prepara dados para visualização em mapa.
        
        Args:
            resultado: Resultado da simulação
            tempo_idx: Índice do tempo (-1 para final)
            
        Returns:
            DataFrame com dados para mapeamento
        """
        estado = resultado.historico_comercio[tempo_idx]
        variacao = estado - resultado.estado_inicial
        
        df = pd.DataFrame({
            'nome_bairro': self.bairros,
            'densidade_comercial': estado,
            'densidade_inicial': resultado.estado_inicial,
            'variacao_absoluta': variacao,
            'variacao_percentual': (variacao / (resultado.estado_inicial + 1e-10)) * 100,
            'populacao': self.populacao,
            'renda': self.renda,
            'tempo': resultado.tempos[tempo_idx]
        })
        
        return df
    
    def obter_serie_temporal(
        self,
        resultado: ResultadoSimulacao,
        bairro: str
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Obtém a série temporal para um bairro específico.
        
        Args:
            resultado: Resultado da simulação
            bairro: Nome do bairro
            
        Returns:
            Tupla (tempos, valores)
        """
        if bairro in self.bairro_para_idx:
            idx = self.bairro_para_idx[bairro]
            return resultado.tempos, resultado.historico_comercio[:, idx]
        else:
            raise ValueError(f"Bairro '{bairro}' não encontrado")
    
    def gerar_relatorio_cenario(self, resultado: ResultadoSimulacao) -> str:
        """
        Gera relatório textual do cenário.
        
        Args:
            resultado: Resultado da simulação
            
        Returns:
            Relatório em texto
        """
        m = resultado.metricas
        
        relatorio = f"""
================================================================================
RELATÓRIO DE SIMULAÇÃO - CENÁRIO: {resultado.cenario.value.upper()}
================================================================================
Autor: Luiz Tiago Wilcke
Período simulado: {resultado.tempos[-1]:.1f} anos

RESUMO ESTATÍSTICO
------------------
• Densidade comercial inicial (média): {m['media_inicial']:.2f}
• Densidade comercial final (média): {m['media_final']:.2f}
• Variação total: {m['variacao_percentual']:.1f}%

INDICADORES DE DISTRIBUIÇÃO ESPACIAL
------------------------------------
• Entropia (diversidade):
  - Inicial: {m['entropia_inicial']:.4f}
  - Final: {m['entropia_final']:.4f}
  - Variação: {m['delta_entropia']:.4f}

• Índice de Gini (desigualdade):
  - Inicial: {m['gini_inicial']:.4f}
  - Final: {m['gini_final']:.4f}
  - Variação: {m['delta_gini']:.4f}

• Índice de Moran (autocorrelação espacial):
  - Inicial: {m['moran_inicial']:.4f}
  - Final: {m['moran_final']:.4f}
  - Variação: {m['delta_moran']:.4f}

ANÁLISE DE ESTABILIDADE
-----------------------
• Sistema estável: {resultado.analise_estabilidade['estavel']}
• Tempo característico: {resultado.analise_estabilidade['tempo_caracteristico']:.2f} anos

BAIRROS COM MAIOR CRESCIMENTO
-----------------------------
{', '.join(m['bairros_maior_crescimento'])}

BAIRROS COM MAIOR DECLÍNIO
--------------------------
{', '.join(m['bairros_maior_declinio'])}

CLUSTERS IDENTIFICADOS
----------------------
• Alta atividade: {m['clusters']['n_alta']} bairros
• Média atividade: {m['clusters']['n_media']} bairros
• Baixa atividade: {m['clusters']['n_baixa']} bairros

================================================================================
"""
        return relatorio


def executar_simulacao_completa() -> SimuladorDinamicaCuritiba:
    """Função auxiliar para executar simulação completa."""
    simulador = SimuladorDinamicaCuritiba()
    simulador.simular_multiplos_cenarios()
    return simulador


if __name__ == "__main__":
    # Executar simulação
    simulador = SimuladorDinamicaCuritiba()
    
    # Simular cenário natural
    resultado = simulador.simular(
        cenario=TipoCenario.NATURAL,
        tempo_anos=10.0,
        n_passos=100
    )
    
    # Gerar relatório
    print(simulador.gerar_relatorio_cenario(resultado))
    
    # Mostrar dados para mapa
    print("\nDados para mapa (primeiros 10 bairros):")
    df_mapa = simulador.obter_dados_para_mapa(resultado)
    print(df_mapa.head(10).to_string(index=False))
