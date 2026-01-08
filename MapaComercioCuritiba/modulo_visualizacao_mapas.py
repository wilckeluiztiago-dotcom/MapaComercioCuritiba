#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de Visualização de Mapas de Curitiba
============================================

Este módulo gera mapas coropléticos e visualizações espaciais
dos resultados da simulação de dinâmica comercial.

Tipos de mapas:
- Mapa de densidade comercial atual
- Mapa de variação comercial (crescimento/declínio)
- Mapa de potencial de atratividade
- Animações temporais da simulação
- Mapas comparativos entre cenários

Autor: Luiz Tiago Wilcke
Data: Janeiro 2026
"""

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import matplotlib.patheffects as path_effects
from matplotlib.patches import Patch
from matplotlib.colors import LinearSegmentedColormap, Normalize
from matplotlib.animation import FuncAnimation, PillowWriter
from mpl_toolkits.axes_grid1 import make_axes_locatable
from typing import Dict, List, Tuple, Optional
import os
import warnings

warnings.filterwarnings('ignore')

# Configurações de estilo
plt.rcParams['font.family'] = 'DejaVu Sans'
plt.rcParams['font.size'] = 10
plt.rcParams['axes.titlesize'] = 14
plt.rcParams['axes.labelsize'] = 12
plt.rcParams['figure.titlesize'] = 16


class GeradorMapasCuritiba:
    """
    Gerador de mapas e visualizações espaciais para Curitiba.
    
    Gera mapas coropléticos baseados nos resultados do modelo matemático.
    """
    
    # Paletas de cores personalizadas
    PALETA_COMERCIO = LinearSegmentedColormap.from_list(
        'comercio',
        ['#f7fbff', '#deebf7', '#c6dbef', '#9ecae1', '#6baed6', 
         '#4292c6', '#2171b5', '#08519c', '#08306b']
    )
    
    PALETA_VARIACAO = LinearSegmentedColormap.from_list(
        'variacao',
        ['#d73027', '#f46d43', '#fdae61', '#fee090', '#ffffbf',
         '#e0f3f8', '#abd9e9', '#74add1', '#4575b4']
    )
    
    PALETA_CRESCIMENTO = LinearSegmentedColormap.from_list(
        'crescimento',
        ['#67000d', '#a50f15', '#cb181d', '#ef3b2c', '#fb6a4a',
         '#fc9272', '#fcbba1', '#fee0d2', '#fff5f0'][::-1]  # Verde para vermelho em caso de declínio
    )
    
    def __init__(
        self,
        gdf_bairros: gpd.GeoDataFrame,
        diretorio_saida: str = "./mapas"
    ):
        """
        Inicializa o gerador de mapas.
        
        Args:
            gdf_bairros: GeoDataFrame com geometrias dos bairros
            diretorio_saida: Diretório para salvar os mapas
        """
        self.gdf = gdf_bairros.copy()
        self.diretorio = diretorio_saida
        
        # Criar diretório se não existir
        os.makedirs(self.diretorio, exist_ok=True)
        
        print(f"✓ Gerador de mapas inicializado")
        print(f"  Diretório de saída: {self.diretorio}")
    
    def _preparar_dados(
        self,
        dados: pd.DataFrame,
        coluna_bairro: str = 'nome_bairro'
    ) -> gpd.GeoDataFrame:
        """Mescla dados do modelo com geometrias."""
        gdf_merged = self.gdf.merge(
            dados,
            left_on='nome_bairro',
            right_on=coluna_bairro,
            how='left'
        )
        return gdf_merged
    
    def mapa_densidade_comercial(
        self,
        dados: pd.DataFrame,
        coluna_valor: str = 'densidade_comercial',
        titulo: str = 'Densidade Comercial por Bairro - Curitiba',
        salvar: bool = True,
        nome_arquivo: str = 'mapa_densidade_comercial.png'
    ) -> plt.Figure:
        """
        Gera mapa coroplético de densidade comercial.
        
        Args:
            dados: DataFrame com dados por bairro
            coluna_valor: Nome da coluna com valores
            titulo: Título do mapa
            salvar: Se True, salva o arquivo
            nome_arquivo: Nome do arquivo de saída
            
        Returns:
            Figura matplotlib
        """
        gdf_dados = self._preparar_dados(dados)
        
        fig, ax = plt.subplots(1, 1, figsize=(14, 12))
        
        # Plotar mapa
        gdf_dados.plot(
            column=coluna_valor,
            ax=ax,
            cmap=self.PALETA_COMERCIO,
            edgecolor='white',
            linewidth=0.5,
            legend=False,
            missing_kwds={'color': 'lightgrey'}
        )
        
        # Colorbar
        divider = make_axes_locatable(ax)
        cax = divider.append_axes("right", size="3%", pad=0.1)
        sm = plt.cm.ScalarMappable(
            cmap=self.PALETA_COMERCIO,
            norm=Normalize(
                vmin=gdf_dados[coluna_valor].min(),
                vmax=gdf_dados[coluna_valor].max()
            )
        )
        sm.set_array([])
        cbar = plt.colorbar(sm, cax=cax)
        cbar.set_label('Densidade Comercial\n(empresas/km²)', fontsize=11)
        
        # Adicionar rótulos dos bairros principais
        self._adicionar_rotulos_principais(ax, gdf_dados, coluna_valor, n_top=10)
        
        # Título e formatação
        ax.set_title(titulo, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Longitude', fontsize=11)
        ax.set_ylabel('Latitude', fontsize=11)
        ax.set_aspect('equal')
        
        # Adicionar informações
        ax.text(
            0.02, 0.02,
            'Autor: Luiz Tiago Wilcke\nFonte: IBGE/IPPUC/Prefeitura de Curitiba',
            transform=ax.transAxes,
            fontsize=8,
            verticalalignment='bottom',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
        )
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Mapa salvo: {caminho}")
        
        return fig
    
    def mapa_variacao_comercial(
        self,
        dados: pd.DataFrame,
        coluna_variacao: str = 'variacao_percentual',
        titulo: str = 'Variação Comercial - Curitiba',
        salvar: bool = True,
        nome_arquivo: str = 'mapa_variacao_comercial.png'
    ) -> plt.Figure:
        """
        Gera mapa de variação comercial (crescimento/declínio).
        
        Cores divergentes: vermelho (declínio) -> branco (neutro) -> azul (crescimento)
        """
        gdf_dados = self._preparar_dados(dados)
        
        fig, ax = plt.subplots(1, 1, figsize=(14, 12))
        
        # Determinar limites simétricos para escala divergente
        vmax = max(abs(gdf_dados[coluna_variacao].min()), 
                   abs(gdf_dados[coluna_variacao].max()))
        vmin = -vmax
        
        # Plotar mapa
        gdf_dados.plot(
            column=coluna_variacao,
            ax=ax,
            cmap='RdYlGn',
            edgecolor='white',
            linewidth=0.5,
            legend=False,
            vmin=vmin,
            vmax=vmax,
            missing_kwds={'color': 'lightgrey'}
        )
        
        # Colorbar
        divider = make_axes_locatable(ax)
        cax = divider.append_axes("right", size="3%", pad=0.1)
        sm = plt.cm.ScalarMappable(
            cmap='RdYlGn',
            norm=Normalize(vmin=vmin, vmax=vmax)
        )
        sm.set_array([])
        cbar = plt.colorbar(sm, cax=cax)
        cbar.set_label('Variação (%)\nVermelho: Declínio | Verde: Crescimento', fontsize=10)
        
        # Destacar bairros com maior variação
        self._adicionar_rotulos_extremos(ax, gdf_dados, coluna_variacao, n_extremos=5)
        
        # Título e formatação
        ax.set_title(titulo, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Longitude', fontsize=11)
        ax.set_ylabel('Latitude', fontsize=11)
        ax.set_aspect('equal')
        
        # Legenda explicativa
        ax.text(
            0.02, 0.02,
            'Autor: Luiz Tiago Wilcke\nModelo: Equações Diferenciais Parciais',
            transform=ax.transAxes,
            fontsize=8,
            verticalalignment='bottom',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
        )
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Mapa salvo: {caminho}")
        
        return fig
    
    def mapa_clusters(
        self,
        dados: pd.DataFrame,
        clusters: Dict,
        titulo: str = 'Clusters de Atividade Comercial - Curitiba',
        salvar: bool = True,
        nome_arquivo: str = 'mapa_clusters.png'
    ) -> plt.Figure:
        """
        Gera mapa de clusters de atividade comercial.
        """
        gdf_dados = self._preparar_dados(dados)
        
        # Criar coluna de categoria
        categorias = []
        for i, row in gdf_dados.iterrows():
            bairro_idx = gdf_dados.index.get_loc(i)
            if bairro_idx in clusters.get('alta_atividade', []):
                categorias.append('Alta')
            elif bairro_idx in clusters.get('baixa_atividade', []):
                categorias.append('Baixa')
            else:
                categorias.append('Média')
        
        gdf_dados['categoria'] = categorias
        
        fig, ax = plt.subplots(1, 1, figsize=(14, 12))
        
        # Cores para cada categoria
        cores = {'Alta': '#2166ac', 'Média': '#f7f7f7', 'Baixa': '#b2182b'}
        
        for categoria, cor in cores.items():
            gdf_cat = gdf_dados[gdf_dados['categoria'] == categoria]
            gdf_cat.plot(
                ax=ax,
                color=cor,
                edgecolor='gray',
                linewidth=0.5
            )
        
        # Legenda
        legend_elements = [
            Patch(facecolor='#2166ac', edgecolor='gray', label=f'Alta Atividade ({clusters.get("n_alta", 0)} bairros)'),
            Patch(facecolor='#f7f7f7', edgecolor='gray', label=f'Média Atividade ({clusters.get("n_media", 0)} bairros)'),
            Patch(facecolor='#b2182b', edgecolor='gray', label=f'Baixa Atividade ({clusters.get("n_baixa", 0)} bairros)')
        ]
        ax.legend(handles=legend_elements, loc='lower right', fontsize=10)
        
        # Título e formatação
        ax.set_title(titulo, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Longitude', fontsize=11)
        ax.set_ylabel('Latitude', fontsize=11)
        ax.set_aspect('equal')
        
        ax.text(
            0.02, 0.02,
            'Autor: Luiz Tiago Wilcke',
            transform=ax.transAxes,
            fontsize=8,
            verticalalignment='bottom',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
        )
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Mapa salvo: {caminho}")
        
        return fig
    
    def mapa_evolucao_temporal(
        self,
        historico: np.ndarray,
        tempos: np.ndarray,
        bairros: List[str],
        titulo_base: str = 'Evolução Comercial - Curitiba',
        salvar: bool = True,
        nome_arquivo: str = 'evolucao_temporal.gif',
        fps: int = 2
    ):
        """
        Gera animação da evolução temporal do comércio.
        
        Args:
            historico: Array (n_tempos, n_bairros) com história da simulação
            tempos: Array de tempos
            bairros: Lista de nomes dos bairros
            titulo_base: Título base do mapa
            salvar: Se True, salva como GIF
            nome_arquivo: Nome do arquivo de saída
            fps: Frames por segundo
        """
        n_frames = min(len(tempos), 20)  # Limitar frames
        indices = np.linspace(0, len(tempos) - 1, n_frames, dtype=int)
        
        fig, ax = plt.subplots(1, 1, figsize=(14, 12))
        
        # Limites globais para cores consistentes
        vmin = historico.min()
        vmax = historico.max()
        
        def atualizar(frame_idx):
            ax.clear()
            
            idx = indices[frame_idx]
            tempo_atual = tempos[idx]
            valores = historico[idx]
            
            # Preparar dados
            dados_frame = pd.DataFrame({
                'nome_bairro': bairros,
                'densidade_comercial': valores
            })
            gdf_dados = self._preparar_dados(dados_frame)
            
            # Plotar
            gdf_dados.plot(
                column='densidade_comercial',
                ax=ax,
                cmap=self.PALETA_COMERCIO,
                edgecolor='white',
                linewidth=0.5,
                vmin=vmin,
                vmax=vmax,
                legend=False
            )
            
            ax.set_title(
                f'{titulo_base}\nAno: {tempo_atual:.1f}',
                fontsize=16,
                fontweight='bold'
            )
            ax.set_xlabel('Longitude')
            ax.set_ylabel('Latitude')
            ax.set_aspect('equal')
            
            return ax
        
        # Primeira chamada para colorbar
        atualizar(0)
        divider = make_axes_locatable(ax)
        cax = divider.append_axes("right", size="3%", pad=0.1)
        sm = plt.cm.ScalarMappable(
            cmap=self.PALETA_COMERCIO,
            norm=Normalize(vmin=vmin, vmax=vmax)
        )
        sm.set_array([])
        plt.colorbar(sm, cax=cax, label='Densidade Comercial')
        
        if salvar:
            print(f"  Gerando animação ({n_frames} frames)...")
            anim = FuncAnimation(
                fig, atualizar, frames=n_frames, interval=1000//fps, repeat=True
            )
            caminho = os.path.join(self.diretorio, nome_arquivo)
            anim.save(caminho, writer=PillowWriter(fps=fps))
            print(f"✓ Animação salva: {caminho}")
        
        plt.close(fig)
    
    def mapa_comparativo(
        self,
        dados_inicial: pd.DataFrame,
        dados_final: pd.DataFrame,
        coluna_valor: str = 'densidade_comercial',
        titulo: str = 'Comparação: Início vs Final da Simulação',
        salvar: bool = True,
        nome_arquivo: str = 'mapa_comparativo.png'
    ) -> plt.Figure:
        """
        Gera mapa comparativo lado a lado.
        """
        gdf_inicial = self._preparar_dados(dados_inicial)
        gdf_final = self._preparar_dados(dados_final)
        
        fig, axes = plt.subplots(1, 2, figsize=(18, 10))
        
        # Limites comuns
        vmin = min(gdf_inicial[coluna_valor].min(), gdf_final[coluna_valor].min())
        vmax = max(gdf_inicial[coluna_valor].max(), gdf_final[coluna_valor].max())
        
        # Mapa inicial
        gdf_inicial.plot(
            column=coluna_valor,
            ax=axes[0],
            cmap=self.PALETA_COMERCIO,
            edgecolor='white',
            linewidth=0.5,
            vmin=vmin,
            vmax=vmax,
            legend=False
        )
        axes[0].set_title('Estado Inicial', fontsize=14, fontweight='bold')
        axes[0].set_aspect('equal')
        
        # Mapa final
        plot = gdf_final.plot(
            column=coluna_valor,
            ax=axes[1],
            cmap=self.PALETA_COMERCIO,
            edgecolor='white',
            linewidth=0.5,
            vmin=vmin,
            vmax=vmax,
            legend=False
        )
        axes[1].set_title('Estado Final', fontsize=14, fontweight='bold')
        axes[1].set_aspect('equal')
        
        # Colorbar compartilhada
        fig.subplots_adjust(right=0.9)
        cax = fig.add_axes([0.92, 0.15, 0.02, 0.7])
        sm = plt.cm.ScalarMappable(
            cmap=self.PALETA_COMERCIO,
            norm=Normalize(vmin=vmin, vmax=vmax)
        )
        sm.set_array([])
        cbar = plt.colorbar(sm, cax=cax)
        cbar.set_label('Densidade Comercial', fontsize=11)
        
        fig.suptitle(titulo, fontsize=16, fontweight='bold', y=0.98)
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Mapa salvo: {caminho}")
        
        return fig
    
    def mapa_potencial_atratividade(
        self,
        dados: pd.DataFrame,
        coluna_potencial: str = 'potencial',
        titulo: str = 'Potencial de Atratividade Comercial - Curitiba',
        salvar: bool = True,
        nome_arquivo: str = 'mapa_potencial.png'
    ) -> plt.Figure:
        """
        Gera mapa do potencial de atratividade calculado pelo modelo.
        """
        gdf_dados = self._preparar_dados(dados)
        
        fig, ax = plt.subplots(1, 1, figsize=(14, 12))
        
        gdf_dados.plot(
            column=coluna_potencial,
            ax=ax,
            cmap='YlOrRd',
            edgecolor='white',
            linewidth=0.5,
            legend=False,
            missing_kwds={'color': 'lightgrey'}
        )
        
        # Colorbar
        divider = make_axes_locatable(ax)
        cax = divider.append_axes("right", size="3%", pad=0.1)
        sm = plt.cm.ScalarMappable(
            cmap='YlOrRd',
            norm=Normalize(
                vmin=gdf_dados[coluna_potencial].min(),
                vmax=gdf_dados[coluna_potencial].max()
            )
        )
        sm.set_array([])
        cbar = plt.colorbar(sm, cax=cax)
        cbar.set_label('Potencial de Atratividade\n(φ = αP + βR + γA)', fontsize=10)
        
        ax.set_title(titulo, fontsize=16, fontweight='bold', pad=20)
        ax.set_xlabel('Longitude', fontsize=11)
        ax.set_ylabel('Latitude', fontsize=11)
        ax.set_aspect('equal')
        
        ax.text(
            0.02, 0.02,
            'Autor: Luiz Tiago Wilcke\nφ = Potencial (Pop. + Renda + Acessibilidade)',
            transform=ax.transAxes,
            fontsize=8,
            verticalalignment='bottom',
            bbox=dict(boxstyle='round', facecolor='white', alpha=0.8)
        )
        
        plt.tight_layout()
        
        if salvar:
            caminho = os.path.join(self.diretorio, nome_arquivo)
            plt.savefig(caminho, dpi=150, bbox_inches='tight')
            print(f"✓ Mapa salvo: {caminho}")
        
        return fig
    
    def _adicionar_rotulos_principais(
        self,
        ax: plt.Axes,
        gdf: gpd.GeoDataFrame,
        coluna: str,
        n_top: int = 10
    ):
        """Adiciona rótulos aos bairros mais relevantes."""
        top_bairros = gdf.nlargest(n_top, coluna)
        
        for idx, row in top_bairros.iterrows():
            centroide = row.geometry.centroid
            ax.annotate(
                row['nome_bairro'],
                xy=(centroide.x, centroide.y),
                fontsize=7,
                ha='center',
                va='center',
                color='black',
                fontweight='bold',
                path_effects=[
                    path_effects.withStroke(linewidth=2, foreground='white')
                ]
            )
    
    def _adicionar_rotulos_extremos(
        self,
        ax: plt.Axes,
        gdf: gpd.GeoDataFrame,
        coluna: str,
        n_extremos: int = 5
    ):
        """Adiciona rótulos aos bairros com valores extremos."""
        # Maiores valores
        top = gdf.nlargest(n_extremos, coluna)
        # Menores valores
        bottom = gdf.nsmallest(n_extremos, coluna)
        
        for df_subset, cor in [(top, 'darkgreen'), (bottom, 'darkred')]:
            for idx, row in df_subset.iterrows():
                centroide = row.geometry.centroid
                ax.annotate(
                    row['nome_bairro'],
                    xy=(centroide.x, centroide.y),
                    fontsize=7,
                    ha='center',
                    va='center',
                    color=cor,
                    fontweight='bold',
                    path_effects=[
                        path_effects.withStroke(linewidth=2, foreground='white')
                    ]
                )


def criar_gerador_mapas(
    gdf_bairros: gpd.GeoDataFrame,
    diretorio: str = "./mapas"
) -> GeradorMapasCuritiba:
    """Função auxiliar para criar gerador de mapas."""
    return GeradorMapasCuritiba(gdf_bairros, diretorio)


if __name__ == "__main__":
    print("=" * 70)
    print("MÓDULO DE VISUALIZAÇÃO DE MAPAS - CURITIBA")
    print("Autor: Luiz Tiago Wilcke")
    print("=" * 70)
    
    # Teste básico
    from modulo_dados_geograficos import carregar_dados_geograficos
    
    dados_geo = carregar_dados_geograficos()
    gerador = criar_gerador_mapas(dados_geo.get_geodataframe())
    
    # Criar dados de teste
    n_bairros = len(dados_geo.BAIRROS_CURITIBA)
    dados_teste = pd.DataFrame({
        'nome_bairro': dados_geo.BAIRROS_CURITIBA,
        'densidade_comercial': np.random.uniform(50, 500, n_bairros),
        'variacao_percentual': np.random.uniform(-30, 50, n_bairros)
    })
    
    print("\nGerando mapas de teste...")
    gerador.mapa_densidade_comercial(dados_teste, titulo='Teste - Densidade Comercial')
    gerador.mapa_variacao_comercial(dados_teste, titulo='Teste - Variação')
    
    print("\n✓ Testes concluídos!")
