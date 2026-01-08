#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de Modelo Matemático de Dinâmica Comercial
=================================================

Este módulo implementa um modelo sofisticado de equações diferenciais parciais (EDPs)
para simular e analisar a dinâmica comercial nos bairros de Curitiba.

Modelos Implementados:
1. Equação de Fisher-KPP: Propagação e crescimento logístico
2. Modelo de Difusão-Advecção: Fluxo comercial com gradiente de atratividade
3. Modelo de Hotelling: Competição espacial entre estabelecimentos
4. Sistema de Reação-Difusão: Interação entre comércio, população e renda

Autor: Luiz Tiago Wilcke
Data: Janeiro 2026
"""

import numpy as np
from scipy.integrate import odeint, solve_ivp
from scipy.sparse import diags, csr_matrix
from scipy.sparse.linalg import spsolve
from scipy.linalg import eig
from dataclasses import dataclass
from typing import Dict, List, Tuple, Optional, Callable
from enum import Enum
import warnings


class TipoModelo(Enum):
    """Tipos de modelos matemáticos disponíveis."""
    FISHER_KPP = "fisher_kpp"
    DIFUSAO_ADVECCAO = "difusao_adveccao"
    HOTELLING = "hotelling"
    REACAO_DIFUSAO = "reacao_difusao"
    COMPLETO = "completo"


@dataclass
class ParametrosModelo:
    """Parâmetros do modelo matemático."""
    # Parâmetros de difusão
    coef_difusao: float = 0.1  # D - Coeficiente de difusão espacial
    
    # Parâmetros de crescimento (Fisher-KPP)
    taxa_crescimento: float = 0.05  # r - Taxa de crescimento intrínseco
    capacidade_suporte: float = 1000.0  # K - Capacidade de suporte (densidade máxima)
    
    # Parâmetros de mortalidade/fechamento
    taxa_mortalidade: float = 0.02  # β - Taxa de fechamento de empresas
    
    # Parâmetros de atratividade
    peso_populacao: float = 0.4  # α_p - Influência da população
    peso_renda: float = 0.5  # α_r - Influência da renda
    peso_acessibilidade: float = 0.1  # α_a - Influência da acessibilidade
    
    # Parâmetros de competição (Hotelling)
    intensidade_competicao: float = 0.1  # γ - Intensidade da competição
    
    # Parâmetros numéricos
    delta_tempo: float = 0.01  # Δt - Passo de tempo
    tempo_total: float = 10.0  # Tempo total de simulação (anos)


class ModeloMatematicoCuritiba:
    """
    Modelo matemático de dinâmica comercial baseado em EDPs.
    
    Equação Principal:
    ∂C/∂t = D∇²C + αPC(1 - C/K) - βC + γ∇·(C∇φ)
    
    Onde:
    - C(x,y,t): Densidade comercial no espaço-tempo
    - D: Coeficiente de difusão
    - P: Densidade populacional normalizada
    - α: Taxa de crescimento
    - K: Capacidade de suporte
    - β: Taxa de mortalidade
    - φ: Potencial de atratividade (função de renda, acessibilidade)
    """
    
    def __init__(
        self,
        n_bairros: int,
        matriz_adjacencia: np.ndarray,
        parametros: Optional[ParametrosModelo] = None
    ):
        """
        Inicializa o modelo matemático.
        
        Args:
            n_bairros: Número de bairros
            matriz_adjacencia: Matriz de adjacência entre bairros
            parametros: Parâmetros do modelo
        """
        self.n_bairros = n_bairros
        self.A = matriz_adjacencia
        self.params = parametros if parametros else ParametrosModelo()
        
        # Construir operadores diferenciais discretos
        self._construir_laplaciano()
        
        # Histórico de simulação
        self.historico_comercio: List[np.ndarray] = []
        self.historico_tempo: List[float] = []
        
        print(f"✓ Modelo matemático inicializado para {n_bairros} bairros")
    
    def _construir_laplaciano(self):
        """
        Constrói o operador Laplaciano discreto para o grafo de bairros.
        
        ∇²C ≈ Σⱼ wᵢⱼ(Cⱼ - Cᵢ)
        
        Onde wᵢⱼ são os pesos da matriz de adjacência.
        """
        # Matriz Laplaciana: L = D - A
        # D = matriz diagonal com graus
        graus = self.A.sum(axis=1)
        self.matriz_graus = np.diag(graus)
        self.laplaciano = self.matriz_graus - self.A
        
        # Laplaciano normalizado para estabilidade numérica
        graus_inv = np.where(graus > 0, 1.0 / graus, 0.0)
        self.laplaciano_normalizado = np.diag(graus_inv) @ self.laplaciano
        
        print("✓ Operador Laplaciano discreto construído")
    
    def calcular_potencial_atratividade(
        self,
        populacao: np.ndarray,
        renda: np.ndarray,
        acessibilidade: Optional[np.ndarray] = None
    ) -> np.ndarray:
        """
        Calcula o potencial de atratividade φ para cada bairro.
        
        φᵢ = α_p·P̃ᵢ + α_r·R̃ᵢ + α_a·Aᵢ
        
        Onde P̃, R̃ são valores normalizados de população e renda.
        
        Args:
            populacao: Vetor de população por bairro
            renda: Vetor de renda média por bairro
            acessibilidade: Vetor opcional de acessibilidade
            
        Returns:
            Vetor de potencial de atratividade
        """
        # Normalização min-max
        pop_norm = (populacao - populacao.min()) / (populacao.max() - populacao.min() + 1e-10)
        renda_norm = (renda - renda.min()) / (renda.max() - renda.min() + 1e-10)
        
        if acessibilidade is None:
            # Estimar acessibilidade pelo grau de conectividade
            acessibilidade = self.A.sum(axis=1)
        
        acess_norm = (acessibilidade - acessibilidade.min()) / (acessibilidade.max() - acessibilidade.min() + 1e-10)
        
        potencial = (
            self.params.peso_populacao * pop_norm +
            self.params.peso_renda * renda_norm +
            self.params.peso_acessibilidade * acess_norm
        )
        
        return potencial
    
    def gradiente_potencial(self, potencial: np.ndarray) -> np.ndarray:
        """
        Calcula o gradiente discreto do potencial de atratividade.
        
        ∇φᵢ ≈ Σⱼ wᵢⱼ(φⱼ - φᵢ)
        
        Returns:
            Vetor de gradiente do potencial
        """
        gradiente = np.zeros(self.n_bairros)
        for i in range(self.n_bairros):
            for j in range(self.n_bairros):
                if self.A[i, j] > 0:
                    gradiente[i] += self.A[i, j] * (potencial[j] - potencial[i])
        return gradiente
    
    def equacao_fisher_kpp(
        self,
        C: np.ndarray,
        populacao: np.ndarray
    ) -> np.ndarray:
        """
        Aplica a equação de Fisher-KPP para crescimento logístico com difusão.
        
        ∂C/∂t = D∇²C + rC(1 - C/K)
        
        Args:
            C: Densidade comercial atual
            populacao: Densidade populacional (afeta capacidade de suporte)
            
        Returns:
            Taxa de variação dC/dt
        """
        # Termo de difusão: D∇²C
        termo_difusao = -self.params.coef_difusao * (self.laplaciano @ C)
        
        # Capacidade de suporte local proporcional à população
        K_local = self.params.capacidade_suporte * (populacao / populacao.mean())
        
        # Termo de reação: rC(1 - C/K)
        termo_reacao = self.params.taxa_crescimento * C * (1 - C / K_local)
        
        return termo_difusao + termo_reacao
    
    def equacao_difusao_adveccao(
        self,
        C: np.ndarray,
        potencial: np.ndarray
    ) -> np.ndarray:
        """
        Aplica a equação de difusão-advecção.
        
        ∂C/∂t = D∇²C - v·∇C + S
        
        Onde v é proporcional ao gradiente do potencial de atratividade.
        
        Args:
            C: Densidade comercial atual
            potencial: Potencial de atratividade
            
        Returns:
            Taxa de variação dC/dt
        """
        # Termo de difusão
        termo_difusao = -self.params.coef_difusao * (self.laplaciano @ C)
        
        # Termo de advecção: fluxo em direção a áreas mais atrativas
        grad_phi = self.gradiente_potencial(potencial)
        termo_adveccao = -C * grad_phi
        
        return termo_difusao + termo_adveccao
    
    def equacao_hotelling(
        self,
        C: np.ndarray,
        lucro_medio: np.ndarray
    ) -> np.ndarray:
        """
        Modelo de competição espacial de Hotelling.
        
        dCᵢ/dt = Cᵢ(πᵢ - π̄) - δCᵢ
        
        Onde πᵢ é o lucro local e π̄ é a média.
        
        Args:
            C: Densidade comercial
            lucro_medio: Lucro médio por bairro (estimativa)
            
        Returns:
            Taxa de variação dC/dt
        """
        lucro_total = np.mean(lucro_medio)
        termo_competicao = C * (lucro_medio - lucro_total)
        termo_saida = -self.params.taxa_mortalidade * C
        
        return self.params.intensidade_competicao * termo_competicao + termo_saida
    
    def sistema_completo(
        self,
        t: float,
        C: np.ndarray,
        populacao: np.ndarray,
        renda: np.ndarray
    ) -> np.ndarray:
        """
        Sistema completo de EDOs que combina todos os mecanismos.
        
        ∂C/∂t = D∇²C + αPC(1 - C/K) - βC + γ∇·(C∇φ)
        
        Args:
            t: Tempo atual
            C: Densidade comercial
            populacao: Vetor de população
            renda: Vetor de renda
            
        Returns:
            Taxa de variação dC/dt
        """
        # Garantir valores não negativos
        C = np.maximum(C, 0)
        
        # Calcular potencial de atratividade
        potencial = self.calcular_potencial_atratividade(populacao, renda)
        
        # 1. Termo de difusão: D∇²C
        termo_difusao = -self.params.coef_difusao * (self.laplaciano_normalizado @ C)
        
        # 2. Capacidade de suporte local
        pop_normalizada = populacao / populacao.mean()
        K_local = self.params.capacidade_suporte * pop_normalizada
        
        # 3. Termo de crescimento logístico: rC(1 - C/K)
        termo_crescimento = self.params.taxa_crescimento * C * (1 - C / K_local)
        
        # 4. Termo de mortalidade: -βC
        termo_mortalidade = -self.params.taxa_mortalidade * C
        
        # 5. Termo de advecção: γ∇·(C∇φ)
        grad_phi = self.gradiente_potencial(potencial)
        termo_adveccao = self.params.intensidade_competicao * C * grad_phi
        
        # Combinar todos os termos
        dCdt = termo_difusao + termo_crescimento + termo_mortalidade + termo_adveccao
        
        return dCdt
    
    def simular(
        self,
        condicao_inicial: np.ndarray,
        populacao: np.ndarray,
        renda: np.ndarray,
        tempo_simulacao: Optional[float] = None,
        n_passos: int = 100
    ) -> Tuple[np.ndarray, np.ndarray]:
        """
        Executa a simulação do modelo completo.
        
        Args:
            condicao_inicial: Densidade comercial inicial por bairro
            populacao: Vetor de população
            renda: Vetor de renda
            tempo_simulacao: Tempo total de simulação (anos)
            n_passos: Número de passos de tempo para salvar
            
        Returns:
            Tupla (tempos, historico_comercio)
        """
        if tempo_simulacao is None:
            tempo_simulacao = self.params.tempo_total
        
        tempos = np.linspace(0, tempo_simulacao, n_passos)
        
        # Função wrapper para solve_ivp
        def sistema(t, C):
            return self.sistema_completo(t, C, populacao, renda)
        
        # Resolver sistema de EDOs
        print(f"  Simulando dinâmica comercial por {tempo_simulacao} anos...")
        
        solucao = solve_ivp(
            sistema,
            [0, tempo_simulacao],
            condicao_inicial,
            method='RK45',
            t_eval=tempos,
            max_step=0.1
        )
        
        self.historico_tempo = solucao.t
        self.historico_comercio = solucao.y.T  # Transpor para (n_tempos, n_bairros)
        
        print(f"✓ Simulação concluída: {len(self.historico_tempo)} pontos temporais")
        
        return self.historico_tempo, self.historico_comercio
    
    def analisar_estabilidade(self, ponto_equilibrio: np.ndarray) -> Dict:
        """
        Analisa a estabilidade linear do sistema em torno de um ponto de equilíbrio.
        
        Calcula os autovalores do Jacobiano linearizado.
        
        Args:
            ponto_equilibrio: Estado de equilíbrio do sistema
            
        Returns:
            Dicionário com análise de estabilidade
        """
        # Jacobiano aproximado do sistema
        n = self.n_bairros
        jacobiano = np.zeros((n, n))
        
        # Perturbação para diferenças finitas
        epsilon = 1e-6
        
        # Calcular Jacobiano numericamente
        C_eq = ponto_equilibrio.copy()
        pop_media = np.ones(n) * 50000  # Estimativa
        renda_media = np.ones(n) * 4000  # Estimativa
        
        f0 = self.sistema_completo(0, C_eq, pop_media, renda_media)
        
        for j in range(n):
            C_pert = C_eq.copy()
            C_pert[j] += epsilon
            f1 = self.sistema_completo(0, C_pert, pop_media, renda_media)
            jacobiano[:, j] = (f1 - f0) / epsilon
        
        # Calcular autovalores
        autovalores, autovetores = eig(jacobiano)
        
        # Análise de estabilidade
        partes_reais = np.real(autovalores)
        estavel = np.all(partes_reais < 0)
        
        # Encontrar modos mais instáveis
        idx_ordenados = np.argsort(partes_reais)[::-1]
        
        return {
            'jacobiano': jacobiano,
            'autovalores': autovalores,
            'autovetores': autovetores,
            'partes_reais': partes_reais,
            'partes_imaginarias': np.imag(autovalores),
            'estavel': estavel,
            'autovalor_dominante': autovalores[idx_ordenados[0]],
            'modo_dominante': autovetores[:, idx_ordenados[0]],
            'tempo_caracteristico': 1.0 / np.abs(np.real(autovalores[idx_ordenados[0]])) if np.real(autovalores[idx_ordenados[0]]) != 0 else np.inf
        }
    
    def calcular_pontos_criticos(
        self,
        populacao: np.ndarray,
        renda: np.ndarray
    ) -> np.ndarray:
        """
        Calcula os pontos críticos (equilíbrios) do sistema.
        
        No equilíbrio: dC/dt = 0
        
        Para o modelo simplificado: C* = K(1 - β/r) se r > β
        
        Returns:
            Vetor de densidades comerciais de equilíbrio
        """
        # Capacidade de suporte local
        pop_normalizada = populacao / populacao.mean()
        K_local = self.params.capacidade_suporte * pop_normalizada
        
        # Equilíbrio não-trivial do modelo logístico com mortalidade
        r = self.params.taxa_crescimento
        beta = self.params.taxa_mortalidade
        
        if r > beta:
            C_equilibrio = K_local * (1 - beta / r)
        else:
            # Sistema colapsa se mortalidade > crescimento
            C_equilibrio = np.zeros(self.n_bairros)
        
        # Ajuste pelo potencial de atratividade
        potencial = self.calcular_potencial_atratividade(populacao, renda)
        C_equilibrio *= (1 + potencial)
        
        return C_equilibrio
    
    def analise_bifurcacao(
        self,
        parametro_nome: str,
        valores_parametro: np.ndarray,
        populacao: np.ndarray,
        renda: np.ndarray
    ) -> Dict:
        """
        Realiza análise de bifurcação variando um parâmetro.
        
        Args:
            parametro_nome: Nome do parâmetro a variar
            valores_parametro: Valores do parâmetro
            populacao: Vetor de população
            renda: Vetor de renda
            
        Returns:
            Dicionário com resultados da análise de bifurcação
        """
        equilibrios = []
        estabilidades = []
        autovalores_dominantes = []
        
        param_original = getattr(self.params, parametro_nome)
        
        for valor in valores_parametro:
            setattr(self.params, parametro_nome, valor)
            
            # Calcular equilíbrio
            C_eq = self.calcular_pontos_criticos(populacao, renda)
            equilibrios.append(C_eq.mean())
            
            # Analisar estabilidade
            analise = self.analisar_estabilidade(C_eq)
            estabilidades.append(analise['estavel'])
            autovalores_dominantes.append(analise['autovalor_dominante'])
        
        # Restaurar parâmetro original
        setattr(self.params, parametro_nome, param_original)
        
        return {
            'parametro': parametro_nome,
            'valores': valores_parametro,
            'equilibrios_medios': np.array(equilibrios),
            'estabilidades': estabilidades,
            'autovalores_dominantes': np.array(autovalores_dominantes)
        }
    
    def obter_fluxos(self, C: np.ndarray, potencial: np.ndarray) -> np.ndarray:
        """
        Calcula a matriz de fluxos comerciais entre bairros.
        
        Fᵢⱼ = min(Cᵢ, Cⱼ) · Aᵢⱼ · (φⱼ - φᵢ)
        
        Returns:
            Matriz de fluxos (positivo = saída, negativo = entrada)
        """
        n = self.n_bairros
        fluxos = np.zeros((n, n))
        
        for i in range(n):
            for j in range(n):
                if self.A[i, j] > 0:
                    densidade_contato = min(C[i], C[j])
                    gradiente_local = potencial[j] - potencial[i]
                    fluxos[i, j] = densidade_contato * self.A[i, j] * gradiente_local
        
        return fluxos


class AnalisadorDinamica:
    """
    Classe para análise avançada da dinâmica comercial.
    """
    
    def __init__(self, modelo: ModeloMatematicoCuritiba):
        """Inicializa o analisador."""
        self.modelo = modelo
    
    def calcular_entropia_espacial(self, C: np.ndarray) -> float:
        """
        Calcula a entropia de Shannon da distribuição espacial do comércio.
        
        H = -Σ pᵢ log(pᵢ)
        
        Onde pᵢ = Cᵢ / ΣCⱼ
        """
        C = np.maximum(C, 1e-10)  # Evitar log(0)
        total = C.sum()
        if total == 0:
            return 0.0
        p = C / total
        return -np.sum(p * np.log(p))
    
    def calcular_indice_gini(self, C: np.ndarray) -> float:
        """
        Calcula o índice de Gini da distribuição comercial.
        
        Mede a desigualdade na distribuição espacial.
        """
        C_sorted = np.sort(C)
        n = len(C)
        cumsum = np.cumsum(C_sorted)
        return (n + 1 - 2 * np.sum(cumsum) / cumsum[-1]) / n if cumsum[-1] > 0 else 0
    
    def calcular_indice_moran(
        self,
        C: np.ndarray,
        matriz_pesos: np.ndarray
    ) -> float:
        """
        Calcula o índice I de Moran para autocorrelação espacial.
        
        I = (N/W) * (Σᵢⱼ wᵢⱼ(Cᵢ - C̄)(Cⱼ - C̄)) / (Σᵢ(Cᵢ - C̄)²)
        """
        n = len(C)
        C_mean = C.mean()
        C_dev = C - C_mean
        
        W = matriz_pesos.sum()
        if W == 0 or np.sum(C_dev**2) == 0:
            return 0.0
        
        numerador = 0.0
        for i in range(n):
            for j in range(n):
                numerador += matriz_pesos[i, j] * C_dev[i] * C_dev[j]
        
        denominador = np.sum(C_dev**2)
        
        return (n / W) * (numerador / denominador)
    
    def identificar_clusters(
        self,
        C: np.ndarray,
        limiar_alto: float = 0.8,
        limiar_baixo: float = 0.2
    ) -> Dict:
        """
        Identifica clusters de alta e baixa atividade comercial.
        
        Returns:
            Dicionário com índices de bairros em cada categoria
        """
        C_normalizado = (C - C.min()) / (C.max() - C.min() + 1e-10)
        
        alto = np.where(C_normalizado >= limiar_alto)[0]
        medio = np.where((C_normalizado > limiar_baixo) & (C_normalizado < limiar_alto))[0]
        baixo = np.where(C_normalizado <= limiar_baixo)[0]
        
        return {
            'alta_atividade': alto.tolist(),
            'media_atividade': medio.tolist(),
            'baixa_atividade': baixo.tolist(),
            'n_alta': len(alto),
            'n_media': len(medio),
            'n_baixa': len(baixo)
        }
    
    def prever_tendencia(
        self,
        historico: np.ndarray,
        tempos: np.ndarray,
        horizonte: float = 5.0
    ) -> Dict:
        """
        Prevê tendências futuras baseado no histórico.
        
        Usa regressão linear para cada bairro.
        """
        n_bairros = historico.shape[1]
        tendencias = np.zeros(n_bairros)
        previsoes = np.zeros(n_bairros)
        
        tempo_futuro = tempos[-1] + horizonte
        
        for i in range(n_bairros):
            # Ajuste linear: C = a + b*t
            coefs = np.polyfit(tempos, historico[:, i], 1)
            tendencias[i] = coefs[0]  # Coeficiente angular (taxa de variação)
            previsoes[i] = np.polyval(coefs, tempo_futuro)
        
        return {
            'tendencias': tendencias,
            'previsoes': previsoes,
            'horizonte': horizonte,
            'bairros_crescimento': np.where(tendencias > 0)[0].tolist(),
            'bairros_declinio': np.where(tendencias < 0)[0].tolist()
        }


def criar_modelo(
    n_bairros: int,
    matriz_adjacencia: np.ndarray,
    parametros: Optional[ParametrosModelo] = None
) -> ModeloMatematicoCuritiba:
    """Função auxiliar para criar modelo."""
    return ModeloMatematicoCuritiba(n_bairros, matriz_adjacencia, parametros)


if __name__ == "__main__":
    # Teste do módulo
    print("=" * 70)
    print("MÓDULO DE MODELO MATEMÁTICO - DINÂMICA COMERCIAL")
    print("Autor: Luiz Tiago Wilcke")
    print("=" * 70)
    
    # Criar exemplo simples com 5 bairros
    n = 5
    
    # Matriz de adjacência exemplo (grafo circular)
    A = np.array([
        [0, 1, 0, 0, 1],
        [1, 0, 1, 0, 0],
        [0, 1, 0, 1, 0],
        [0, 0, 1, 0, 1],
        [1, 0, 0, 1, 0]
    ], dtype=float)
    
    # Criar modelo
    modelo = criar_modelo(n, A)
    
    # Condições iniciais
    C0 = np.array([100, 150, 80, 120, 90], dtype=float)
    populacao = np.array([50000, 80000, 30000, 60000, 40000], dtype=float)
    renda = np.array([4000, 6000, 3500, 5000, 4500], dtype=float)
    
    # Simular
    tempos, historico = modelo.simular(C0, populacao, renda, tempo_simulacao=5.0, n_passos=50)
    
    print("\nResultados da simulação:")
    print(f"  Estado inicial: {C0}")
    print(f"  Estado final: {historico[-1]}")
    
    # Análise de estabilidade
    print("\nAnálise de estabilidade:")
    analise = modelo.analisar_estabilidade(historico[-1])
    print(f"  Sistema estável: {analise['estavel']}")
    print(f"  Autovalor dominante: {analise['autovalor_dominante']:.4f}")
    print(f"  Tempo característico: {analise['tempo_caracteristico']:.2f} anos")
    
    # Analisador
    analisador = AnalisadorDinamica(modelo)
    print(f"\nEntropia espacial: {analisador.calcular_entropia_espacial(historico[-1]):.4f}")
    print(f"Índice de Gini: {analisador.calcular_indice_gini(historico[-1]):.4f}")
    print(f"Índice de Moran: {analisador.calcular_indice_moran(historico[-1], A):.4f}")
