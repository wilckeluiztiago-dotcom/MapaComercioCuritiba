#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de Gráficos e Visualizações
===================================

Este módulo gera gráficos avançados para análise da dinâmica comercial,
incluindo:
- Evolução temporal por bairro
- Análise de correlação
- Diagramas de fase
- Superfícies 3D
- Histogramas e distribuições
- Análise de bifurcação

Autor: Luiz Tiago Wilcke
Data: Janeiro 2026
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from mpl_toolkits.mplot3d import Axes3D
from scipy import stats
from typing import Dict, List, Tuple, Optional
import os
import warnings

warnings.filterwarnings('ignore')

# Configurações de estilo
plt.style.use('seaborn-v0_8-whitegrid')
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10
plt.rcParams['figure.figsize'] = (12, 8)
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12


class GeradorGraficos:
    """
    Gerador de gráficos avançados para análise da dinâmica comercial.
    """
    
    # Paleta de cores
    CORES = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd',
             '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
    
    def __init__(self, diretorio_saida: str = "./graficos"):
        """
        Inicializa o gerador de gráficos.
        
        Args:
            diretorio_saida: Diretório para salvar os gráficos
        """
        self.diretorio = diretorio_saida
        os.makedirs(self.diretorio, exist_ok=True)
        print(f"✓ Gerador de gráficos inicializado")
        print(f"  Diretório de saída: {self.diretorio}")
    
    def grafico_evolucao_temporal(
        self,
        tempos: np.ndarray,
        historico: np.ndarray,
        bairros: List[str],
        bairros_destaque: Optional[List[str]] = None,
        titulo: str = 'Evolução Temporal da Densidade Comercial',
        salvar: bool = True,
        nome_arquivo: str = 'evolucao_temporal.png'
    ) -> plt.Figure:
        """
        Gera gráfico de evolução temporal do comércio.
        
        Args:
            tempos: Array de tempos
            historico: Array (n_tempos, n_bairros)
            bairros: Lista de nomes dos bairros
            bairros_destaque: Bairros a destacar (se None, usa top 10)
        """
        fig, axes = plt.subplots(2, 1, figsize=(14, 10))
        
        # Top plot: Média e desvio padrão
        media = historico.mean(axis=1)
        desvio = historico.std(axis=1)
        
        axes[0].plot(tempos, media, 'b-', linewidth=2, label='Média')
        axes[0].fill_between(
            tempos, media - desvio, media + desvio,
            alpha=0.3, color='blue', label='±1 Desvio Padrão'
        )
        axes[0].set_xlabel('Tempo (anos)')
        axes[0].set_ylabel('Densidade Comercial Média')
        axes[0].set_title('Evolução da Média Global', fontsize=12)
        axes[0].legend(loc='upper right')
        axes[0].grid(True, alpha=0.3)
        
        # Bottom plot: Bairros específicos
        if bairros_destaque is None:
            # Selecionar top 10 bairros por densidade final
            idx_top = np.argsort(historico[-1])[-10:][::-1]
            bairros_destaque = [bairros[i] for i in idx_top]
        
        for i, bairro in enumerate(bairros_destaque):
            if bairro in bairros:
                idx = bairros.index(bairro)
                axes[1].plot(
                    tempos, historico[:, idx],
                    color=self.CORES[i % len(self.CORES)],
                    linewidth=1.5,
                    label=bairro
                )
        
        axes[1].set_xlabel('Tempo (anos)')
        axes[1].set_ylabel('Densidade Comercial')
        axes[1].set_title('Evolução por Bairro (Top 10)', fontsize=12)
        axes[1].legend(loc='center left', bbox_to_anchor=(1, 0.5), fontsize=8)
        axes[1].grid(True, alpha=0.3)
        
        fig.suptitle(titulo, fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig
    
    def grafico_correlacao(
        self,
        dados: pd.DataFrame,
        variaveis: List[str],
        titulo: str = 'Matriz de Correlação',
        salvar: bool = True,
        nome_arquivo: str = 'correlacao.png'
    ) -> plt.Figure:
        """
        Gera matriz de correlação entre variáveis.
        """
        correlacao = dados[variaveis].corr()
        
        fig, ax = plt.subplots(figsize=(10, 8))
        
        im = ax.imshow(correlacao, cmap='RdBu_r', vmin=-1, vmax=1, aspect='auto')
        
        # Adicionar colorbar
        cbar = plt.colorbar(im, ax=ax)
        cbar.set_label('Coeficiente de Correlação')
        
        # Adicionar rótulos
        ax.set_xticks(range(len(variaveis)))
        ax.set_yticks(range(len(variaveis)))
        ax.set_xticklabels(variaveis, rotation=45, ha='right')
        ax.set_yticklabels(variaveis)
        
        # Adicionar valores
        for i in range(len(variaveis)):
            for j in range(len(variaveis)):
                text = ax.text(
                    j, i, f'{correlacao.iloc[i, j]:.2f}',
                    ha='center', va='center', fontsize=9,
                    color='white' if abs(correlacao.iloc[i, j]) > 0.5 else 'black'
                )
        
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig
    
    def grafico_diagrama_fase(
        self,
        historico: np.ndarray,
        bairros: List[str],
        bairro1: str,
        bairro2: str,
        titulo: str = 'Diagrama de Fase',
        salvar: bool = True,
        nome_arquivo: str = 'diagrama_fase.png'
    ) -> plt.Figure:
        """
        Gera diagrama de fase entre dois bairros.
        """
        idx1 = bairros.index(bairro1) if bairro1 in bairros else 0
        idx2 = bairros.index(bairro2) if bairro2 in bairros else 1
        
        x = historico[:, idx1]
        y = historico[:, idx2]
        
        fig, ax = plt.subplots(figsize=(10, 10))
        
        # Trajetória com cores gradientes
        n_pontos = len(x)
        for i in range(n_pontos - 1):
            cor = plt.cm.viridis(i / n_pontos)
            ax.plot(x[i:i+2], y[i:i+2], color=cor, linewidth=1.5)
        
        # Marcar início e fim
        ax.scatter(x[0], y[0], color='green', s=200, marker='o', zorder=5, label='Início')
        ax.scatter(x[-1], y[-1], color='red', s=200, marker='s', zorder=5, label='Fim')
        
        # Adicionar setas de direção
        intervalo = max(1, n_pontos // 10)
        for i in range(0, n_pontos - intervalo, intervalo):
            dx = x[i + intervalo] - x[i]
            dy = y[i + intervalo] - y[i]
            ax.annotate(
                '', xy=(x[i + intervalo], y[i + intervalo]),
                xytext=(x[i], y[i]),
                arrowprops=dict(arrowstyle='->', color='gray', lw=1)
            )
        
        ax.set_xlabel(f'Densidade Comercial - {bairro1}', fontsize=12)
        ax.set_ylabel(f'Densidade Comercial - {bairro2}', fontsize=12)
        ax.set_title(titulo, fontsize=14, fontweight='bold')
        ax.legend(loc='upper right')
        ax.grid(True, alpha=0.3)
        
        # Colorbar para tempo
        sm = plt.cm.ScalarMappable(cmap='viridis')
        sm.set_array([])
        cbar = plt.colorbar(sm, ax=ax, label='Tempo (normalizado)')
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig
    
    def grafico_superficie_3d(
        self,
        tempos: np.ndarray,
        historico: np.ndarray,
        bairros: List[str],
        titulo: str = 'Superfície de Evolução Comercial',
        salvar: bool = True,
        nome_arquivo: str = 'superficie_3d.png'
    ) -> plt.Figure:
        """
        Gera superfície 3D da evolução comercial.
        """
        # Reduzir dados para visualização
        n_bairros_plot = min(30, historico.shape[1])
        n_tempos_plot = min(50, len(tempos))
        
        # Selecionar bairros mais relevantes
        idx_bairros = np.argsort(historico[-1])[-n_bairros_plot:]
        idx_tempos = np.linspace(0, len(tempos) - 1, n_tempos_plot, dtype=int)
        
        X, Y = np.meshgrid(range(n_bairros_plot), tempos[idx_tempos])
        Z = historico[np.ix_(idx_tempos, idx_bairros)]
        
        fig = plt.figure(figsize=(14, 10))
        ax = fig.add_subplot(111, projection='3d')
        
        surf = ax.plot_surface(
            X, Y, Z,
            cmap='viridis',
            edgecolor='none',
            alpha=0.8
        )
        
        ax.set_xlabel('Bairro (índice)', fontsize=10)
        ax.set_ylabel('Tempo (anos)', fontsize=10)
        ax.set_zlabel('Densidade Comercial', fontsize=10)
        ax.set_title(titulo, fontsize=14, fontweight='bold', pad=20)
        
        fig.colorbar(surf, ax=ax, shrink=0.5, aspect=10, label='Densidade')
        
        ax.view_init(elev=25, azim=45)
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig
    
    def grafico_histogramas(
        self,
        dados: pd.DataFrame,
        colunas: List[str],
        titulo: str = 'Distribuição das Variáveis',
        salvar: bool = True,
        nome_arquivo: str = 'histogramas.png'
    ) -> plt.Figure:
        """
        Gera histogramas múltiplos.
        """
        n_cols = len(colunas)
        n_rows = (n_cols + 2) // 3
        
        fig, axes = plt.subplots(n_rows, 3, figsize=(15, 4 * n_rows))
        axes = axes.flatten() if n_rows > 1 else [axes] if n_cols == 1 else axes
        
        for i, col in enumerate(colunas):
            if i < len(axes):
                ax = axes[i]
                valores = dados[col].dropna()
                
                # Histograma
                ax.hist(valores, bins=20, color=self.CORES[i % len(self.CORES)],
                        alpha=0.7, edgecolor='white')
                
                # Estatísticas
                media = valores.mean()
                mediana = valores.median()
                ax.axvline(media, color='red', linestyle='--', linewidth=2, label=f'Média: {media:.1f}')
                ax.axvline(mediana, color='green', linestyle='-', linewidth=2, label=f'Mediana: {mediana:.1f}')
                
                ax.set_xlabel(col)
                ax.set_ylabel('Frequência')
                ax.set_title(f'Distribuição: {col}', fontsize=11)
                ax.legend(fontsize=8)
                ax.grid(True, alpha=0.3)
        
        # Ocultar eixos extras
        for j in range(i + 1, len(axes)):
            axes[j].set_visible(False)
        
        fig.suptitle(titulo, fontsize=16, fontweight='bold', y=1.02)
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig
    
    def grafico_scatter_multiplo(
        self,
        dados: pd.DataFrame,
        x: str,
        y: str,
        hue: Optional[str] = None,
        tamanho: Optional[str] = None,
        titulo: str = 'Análise Multivariada',
        salvar: bool = True,
        nome_arquivo: str = 'scatter_multiplo.png'
    ) -> plt.Figure:
        """
        Gera gráfico de dispersão com cores e tamanhos.
        """
        fig, ax = plt.subplots(figsize=(12, 10))
        
        # Configurar cores
        if hue is not None and hue in dados.columns:
            cores = dados[hue]
            cmap = 'viridis'
        else:
            cores = 'steelblue'
            cmap = None
        
        # Configurar tamanhos
        if tamanho is not None and tamanho in dados.columns:
            tamanhos = 100 * (dados[tamanho] - dados[tamanho].min()) / (dados[tamanho].max() - dados[tamanho].min()) + 20
        else:
            tamanhos = 100
        
        scatter = ax.scatter(
            dados[x], dados[y],
            c=cores, s=tamanhos,
            cmap=cmap, alpha=0.7,
            edgecolors='white', linewidths=0.5
        )
        
        if hue is not None and cmap is not None:
            cbar = plt.colorbar(scatter, ax=ax)
            cbar.set_label(hue)
        
        # Regressão linear
        mask = ~(np.isnan(dados[x]) | np.isnan(dados[y]))
        if mask.sum() > 2:
            slope, intercept, r_value, p_value, std_err = stats.linregress(
                dados[x][mask], dados[y][mask]
            )
            x_line = np.linspace(dados[x].min(), dados[x].max(), 100)
            ax.plot(x_line, slope * x_line + intercept, 'r--', linewidth=2,
                    label=f'Regressão (R²={r_value**2:.3f})')
        
        ax.set_xlabel(x, fontsize=12)
        ax.set_ylabel(y, fontsize=12)
        ax.set_title(titulo, fontsize=14, fontweight='bold')
        ax.legend(loc='upper left')
        ax.grid(True, alpha=0.3)
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig
    
    def grafico_barras_ranking(
        self,
        dados: pd.DataFrame,
        coluna_nome: str,
        coluna_valor: str,
        top_n: int = 15,
        titulo: str = 'Ranking',
        salvar: bool = True,
        nome_arquivo: str = 'ranking.png'
    ) -> plt.Figure:
        """
        Gera gráfico de barras horizontal com ranking.
        """
        # Ordenar e pegar top N
        dados_sorted = dados.nlargest(top_n, coluna_valor)
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        # Cores baseadas no valor
        cores = plt.cm.Blues(np.linspace(0.3, 1, len(dados_sorted)))[::-1]
        
        y_pos = range(len(dados_sorted))
        bars = ax.barh(
            y_pos, dados_sorted[coluna_valor],
            color=cores, edgecolor='white', height=0.7
        )
        
        ax.set_yticks(y_pos)
        ax.set_yticklabels(dados_sorted[coluna_nome])
        ax.invert_yaxis()
        
        # Adicionar valores nas barras
        for i, (bar, valor) in enumerate(zip(bars, dados_sorted[coluna_valor])):
            ax.text(
                bar.get_width() + max(dados_sorted[coluna_valor]) * 0.01,
                bar.get_y() + bar.get_height()/2,
                f'{valor:.1f}',
                va='center', fontsize=9
            )
        
        ax.set_xlabel(coluna_valor, fontsize=12)
        ax.set_title(titulo, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig
    
    def grafico_comparacao_cenarios(
        self,
        resultados: List[Dict],
        metrica: str = 'media_final',
        titulo: str = 'Comparação entre Cenários',
        salvar: bool = True,
        nome_arquivo: str = 'comparacao_cenarios.png'
    ) -> plt.Figure:
        """
        Compara métricas entre diferentes cenários de simulação.
        """
        cenarios = [r.get('cenario', f'Cenário {i}') for i, r in enumerate(resultados)]
        valores = [r.get('metricas', {}).get(metrica, 0) for r in resultados]
        
        fig, ax = plt.subplots(figsize=(10, 6))
        
        x = range(len(cenarios))
        bars = ax.bar(x, valores, color=self.CORES[:len(cenarios)], edgecolor='white')
        
        ax.set_xticks(x)
        ax.set_xticklabels(cenarios, rotation=45, ha='right')
        ax.set_ylabel(metrica.replace('_', ' ').title())
        ax.set_title(titulo, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='y')
        
        # Adicionar valores nas barras
        for bar, valor in zip(bars, valores):
            ax.text(
                bar.get_x() + bar.get_width()/2,
                bar.get_height() + max(valores) * 0.02,
                f'{valor:.2f}',
                ha='center', fontsize=10
            )
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig
    
    def grafico_analise_bifurcacao(
        self,
        valores_parametro: np.ndarray,
        equilibrios: np.ndarray,
        nome_parametro: str = 'Parâmetro',
        titulo: str = 'Diagrama de Bifurcação',
        salvar: bool = True,
        nome_arquivo: str = 'bifurcacao.png'
    ) -> plt.Figure:
        """
        Gera diagrama de bifurcação.
        """
        fig, ax = plt.subplots(figsize=(12, 8))
        
        ax.plot(valores_parametro, equilibrios, 'b-', linewidth=2, marker='o', markersize=4)
        
        # Identificar pontos de bifurcação (mudanças bruscas)
        derivada = np.gradient(equilibrios, valores_parametro)
        pontos_bifurcacao = np.where(np.abs(derivada) > np.percentile(np.abs(derivada), 95))[0]
        
        for idx in pontos_bifurcacao:
            ax.axvline(valores_parametro[idx], color='red', linestyle='--', alpha=0.5)
            ax.scatter(valores_parametro[idx], equilibrios[idx], color='red', s=100, zorder=5)
        
        ax.set_xlabel(nome_parametro, fontsize=12)
        ax.set_ylabel('Equilíbrio Médio', fontsize=12)
        ax.set_title(titulo, fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        if len(pontos_bifurcacao) > 0:
            ax.legend(['Equilíbrio', 'Ponto de Bifurcação'], loc='upper right')
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig
    
    def grafico_equacoes_modelo(
        self,
        titulo: str = 'Modelo Matemático de Dinâmica Comercial',
        salvar: bool = True,
        nome_arquivo: str = 'equacoes_modelo.png'
    ) -> plt.Figure:
        """
        Gera uma figura com as equações do modelo matemático.
        """
        fig, ax = plt.subplots(figsize=(14, 12))
        ax.axis('off')
        
        # Texto sem LaTeX complexo para evitar problemas de parsing
        texto = """
MODELO MATEMÁTICO DE DINÂMICA COMERCIAL DE CURITIBA
====================================================
Autor: Luiz Tiago Wilcke

════════════════════════════════════════════════════════════════════════

EQUAÇÃO PRINCIPAL (Reação-Difusão):

    dC/dt = D∇²C + αPC(1 - C/K) - βC + γ∇·(C∇φ)

onde:
    • C(x, y, t) = Densidade comercial no espaço-tempo
    • D = Coeficiente de difusão espacial
    • P = Densidade populacional normalizada
    • α = Taxa de crescimento intrínseco
    • K = Capacidade de suporte comercial
    • β = Taxa de mortalidade/fechamento
    • φ = Potencial de atratividade

════════════════════════════════════════════════════════════════════════

POTENCIAL DE ATRATIVIDADE:

    φᵢ = αₚP̃ᵢ + αᵣR̃ᵢ + αₐÃᵢ

onde P̃, R̃, Ã são valores normalizados de população, renda e acessibilidade.

════════════════════════════════════════════════════════════════════════

MODELO DE FISHER-KPP:

    dC/dt = D∇²C + rC(1 - C/K)

Crescimento logístico com difusão espacial.

════════════════════════════════════════════════════════════════════════

MODELO DE COMPETIÇÃO (Hotelling):

    dCᵢ/dt = Cᵢ(πᵢ - π̄) - δCᵢ

onde πᵢ é o lucro local e π̄ é a média.

════════════════════════════════════════════════════════════════════════

DISCRETIZAÇÃO (Laplaciano em Grafos):

    ∇²Cᵢ ≈ Σⱼ wᵢⱼ(Cⱼ - Cᵢ)

Matriz Laplaciana: L = D - A
onde D é a matriz de graus e A é a matriz de adjacência.

════════════════════════════════════════════════════════════════════════
        """
        
        ax.text(0.05, 0.95, texto, fontsize=12, verticalalignment='top',
                transform=ax.transAxes, family='monospace',
                bbox=dict(boxstyle='round', facecolor='#f0f0f0', alpha=0.8))
        
        ax.set_title(titulo, fontsize=16, fontweight='bold', pad=20)
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight', facecolor='white')
            print(f"✓ Gráfico salvo: {caminho}")
        
        return fig


def criar_gerador_graficos(diretorio: str = "./graficos") -> GeradorGraficos:
    """Função auxiliar para criar gerador de gráficos."""
    return GeradorGraficos(diretorio)


if __name__ == "__main__":
    print("=" * 70)
    print("MÓDULO DE GRÁFICOS - DINÂMICA COMERCIAL")
    print("Autor: Luiz Tiago Wilcke")
    print("=" * 70)
    
    gerador = criar_gerador_graficos()
    
    # Gerar gráfico de equações
    gerador.grafico_equacoes_modelo()
    
    print("\n✓ Testes concluídos!")
