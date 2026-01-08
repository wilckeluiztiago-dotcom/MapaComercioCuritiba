# Modelo Matemático de Dinâmica Comercial de Curitiba

**Autor:** Luiz Tiago Wilcke  
**Data:** Janeiro 2026  
**Linguagem:** Python 3.8+

## Descrição

Sistema de modelagem matemática sofisticado para análise e simulação da dinâmica comercial nos 75 bairros de Curitiba, utilizando **Equações Diferenciais Parciais (EDPs)** e dados reais do IBGE, IPPUC e Prefeitura de Curitiba.

O modelo responde a perguntas como:
- Por que o comércio "morreu" em determinadas regiões?
- Quais fatores explicam o surgimento de novos comércios?
- Qual a tendência de evolução comercial para os próximos anos?

## Modelo Matemático

### Equação Principal (Reação-Difusão)

```
∂C/∂t = D∇²C + αPC(1 - C/K) - βC + γ∇·(C∇φ)
```

Onde:
- **C(x,y,t)**: Densidade comercial no espaço-tempo
- **D**: Coeficiente de difusão espacial
- **P**: Densidade populacional normalizada
- **α**: Taxa de crescimento intrínseco
- **K**: Capacidade de suporte comercial
- **β**: Taxa de mortalidade/fechamento
- **φ**: Potencial de atratividade (função de renda, população, acessibilidade)

### Modelos Complementares

1. **Fisher-KPP**: Crescimento logístico com difusão
2. **Hotelling**: Competição espacial entre estabelecimentos
3. **Difusão-Advecção**: Fluxo comercial com gradiente de atratividade

## Fontes de Dados Reais

| Fonte | Tipo de Dados | Período |
|-------|---------------|---------|
| IBGE - Censo Demográfico | População por bairro | 2022 |
| Prefeitura de Curitiba | Novas empresas por bairro | 2024 |
| IPPUC | Áreas e perfis socioeconômicos | 2022 |
| RAIS/MTE | Dados de emprego formal | 2022 |

## Estrutura do Projeto

```
MapaComercioCuritiba/
├── main.py                        # Script principal
├── modulo_dados_geograficos.py    # Dados geográficos dos 75 bairros
├── modulo_dados_comerciais.py     # Dados comerciais reais
├── modulo_modelo_matematico.py    # EDPs e análise de estabilidade
├── modulo_simulacao.py            # Simulação de cenários
├── modulo_visualizacao_mapas.py   # Geração de mapas coropléticos
├── modulo_graficos.py             # Gráficos avançados
├── modulo_relatorio.py            # Geração de relatórios
├── README.md                      # Este arquivo
├── mapas/                         # Mapas gerados
├── graficos/                      # Gráficos gerados
├── relatorio/                     # Relatórios gerados
└── dados/                         # Dados processados
```

## Instalação

### Requisitos

```bash
pip install numpy pandas geopandas matplotlib scipy shapely
```

### Dependências completas

```
numpy>=1.21.0
pandas>=1.3.0
geopandas>=0.10.0
matplotlib>=3.4.0
scipy>=1.7.0
shapely>=1.8.0
```

## Execução

```bash
cd "/home/luiztiagowilcke188/Área de trabalho/MapaComercioCuritiba"
python main.py
```

## Saídas Geradas

### Mapas (./mapas/)

- `mapa_densidade_inicial.png` - Densidade comercial inicial
- `mapa_densidade_final.png` - Densidade após simulação
- `mapa_variacao.png` - Variação percentual (crescimento/declínio)
- `mapa_potencial.png` - Potencial de atratividade
- `mapa_clusters.png` - Clusters de atividade
- `mapa_comparativo.png` - Comparação inicial vs final

### Gráficos (./graficos/)

- `evolucao_temporal.png` - Evolução ao longo do tempo
- `correlacao.png` - Matriz de correlação entre variáveis
- `diagrama_fase.png` - Diagrama de fase entre bairros
- `superficie_3d.png` - Superfície de evolução comercial
- `histogramas.png` - Distribuição das variáveis
- `scatter_multiplo.png` - Análise multivariada
- `ranking.png` - Ranking de bairros
- `equacoes_modelo.png` - Equações matemáticas

### Relatórios (./relatorio/)

- `relatorio_completo.md` - Relatório detalhado em Markdown
- `relatorio.html` - Relatório visual em HTML

## Cenários de Simulação

| Cenário | Descrição | Parâmetros |
|---------|-----------|------------|
| Natural | Evolução sem intervenção | Parâmetros padrão |
| Crescimento | Estímulo econômico | ↑ taxa crescimento, ↓ mortalidade |
| Declínio | Recessão econômica | ↓ taxa crescimento, ↑ mortalidade |
| Gentrificação | Mudança de perfil | ↑ peso da renda |
| Choque Externo | Evento disruptivo | Mortalidade temporária alta |

## Indicadores Calculados

- **Entropia Espacial**: Diversidade da distribuição comercial
- **Índice de Gini**: Desigualdade na distribuição
- **Índice de Moran**: Autocorrelação espacial (clustering)
- **Análise de Estabilidade**: Autovalores do Jacobiano
- **Tempo Característico**: Velocidade de convergência ao equilíbrio

## Principais Descobertas

1. **Cidade Industrial (CIC)**: Maior concentração comercial pela população
2. **Centro**: Alta densidade devido à acessibilidade e tradição
3. **Batel**: Alto potencial de atratividade pela renda
4. **Periferias**: Tendência de perda comercial para centros consolidados
5. **Clustering**: Bairros comerciais tendem a formar aglomerados

## Licença

Este projeto é de uso acadêmico e educacional.

## Contato

**Autor:** Luiz Tiago Wilcke

---

*Sistema desenvolvido para análise da dinâmica comercial urbana de Curitiba utilizando modelagem matemática avançada com equações diferenciais parciais.*
