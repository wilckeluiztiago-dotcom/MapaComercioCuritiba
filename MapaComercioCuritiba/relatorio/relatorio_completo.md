# Relatório de Análise da Dinâmica Comercial de Curitiba

**Autor:** Luiz Tiago Wilcke  
**Data:** 08/01/2026 às 13:25  
**Modelo:** Equações Diferenciais Parciais (EDPs)

---

## 1. Resumo Executivo

Este relatório apresenta os resultados da modelagem matemática da dinâmica comercial 
nos 75 bairros de Curitiba, utilizando um sistema de equações diferenciais parciais 
que considera fatores como população, renda, difusão espacial e competição.

### Principais Descobertas

- **Variação comercial total:** -42.2%
- **Sistema estável:** Sim
- **Tempo característico:** 78.74 anos
- **Índice de Gini (desigualdade):** 0.2637

---

## 2. Fundamentação Matemática

### 2.1 Equação Principal

O modelo é baseado na seguinte equação diferencial parcial:

$$\frac{\partial C}{\partial t} = D \nabla^2 C + \alpha P C \left(1 - \frac{C}{K}\right) - \beta C + \gamma \nabla \cdot (C \nabla \phi)$$

Onde:
- **C(x, y, t)**: Densidade comercial no espaço-tempo
- **D**: Coeficiente de difusão espacial (espalhamento)
- **P**: Densidade populacional normalizada
- **α**: Taxa de crescimento intrínseco
- **K**: Capacidade de suporte comercial do bairro
- **β**: Taxa de mortalidade/fechamento de empresas
- **φ**: Potencial de atratividade comercial
- **γ**: Intensidade da competição espacial

### 2.2 Potencial de Atratividade

$$\phi_i = \alpha_p \tilde{P}_i + \alpha_r \tilde{R}_i + \alpha_a \tilde{A}_i$$

O potencial combina:
- População normalizada (peso: 0.4)
- Renda média normalizada (peso: 0.5)  
- Acessibilidade/conectividade (peso: 0.1)

### 2.3 Discretização

O Laplaciano é discretizado sobre o grafo de adjacência dos bairros:

$$\nabla^2 C_i \approx \sum_j w_{ij}(C_j - C_i)$$

---

## 3. Dados Utilizados

### 3.1 Fontes de Dados

| Fonte | Tipo de Dados | Período |
|-------|---------------|---------|
| IBGE - Censo Demográfico | População por bairro | 2022 |
| Prefeitura de Curitiba | Novas empresas por bairro | 2024 |
| IPPUC | Áreas e perfis socioeconômicos | 2022 |
| RAIS/MTE | Dados de emprego formal | 2022 |

### 3.2 Estatísticas Gerais de Curitiba

| Indicador | Valor |
|-----------|-------|
| População total (2022) | 1.773.718 habitantes |
| Total de empresas ativas (2024) | ~473.195 |
| Novas empresas em 2024 | 70.775 |
| Renda média (2022) | R$ 4.662,13 |
| Densidade demográfica | 4.078,53 hab/km² |

### 3.3 Top 10 Bairros por Número de Empresas

| Bairro | Total Empresas | Novas 2024 | Densidade |
|--------|----------------|------------|-----------|
| Cidade Industrial | 35,979 | 5,370 | 829.4 |
| Centro | 33,754 | 5,038 | 10228.5 |
| Sítio Cercado | 23,228 | 3,467 | 2088.8 |
| Boqueirão | 19,269 | 2,876 | 1302.0 |
| Água Verde | 17,038 | 2,543 | 3579.4 |
| Cajuru | 16,455 | 2,456 | 1424.7 |
| Uberaba | 14,967 | 2,234 | 1030.1 |
| Portão | 14,224 | 2,123 | 3045.8 |
| Rebouças | 13,312 | 1,987 | 4467.1 |
| Xaxim | 12,569 | 1,876 | 1433.2 |


---

## 4. Resultados da Simulação

### 4.1 Métricas de Evolução

| Métrica | Valor Inicial | Valor Final | Variação |
|---------|---------------|-------------|----------|
| Densidade média | 1128.29 | 651.71 | -42.2% |
| Desvio padrão | 1625.96 | 306.46 | - |
| Entropia espacial | 3.6406 | 4.2059 | +0.5654 |
| Índice de Gini | 0.6030 | 0.2637 | -0.3393 |
| Índice de Moran | 0.2177 | 0.4474 | +0.2297 |

### 4.2 Interpretação dos Indicadores

- **Entropia Espacial**: Mede a diversidade/uniformidade da distribuição comercial. 
  Valores maiores indicam distribuição mais uniforme.

- **Índice de Gini**: Mede a desigualdade na distribuição. 
  Valores próximos de 0 indicam igualdade; próximos de 1, desigualdade extrema.

- **Índice de Moran**: Mede a autocorrelação espacial. 
  Valores positivos indicam clustering (bairros similares próximos).

### 4.3 Bairros com Maior Crescimento

Umbará, Campo de Santana, Ganchinho, Jardim das Américas, Prado Velho

### 4.4 Bairros com Maior Declínio

Centro, Batel, Hauer, Juvevê, Rebouças

---

## 5. Análise de Estabilidade

### 5.1 Equilíbrio do Sistema

O sistema foi analisado quanto à sua estabilidade linear:

- **Sistema estável:** Sim
- **Autovalor dominante:** -0.0127 + 0.0000i
- **Tempo característico:** 78.74 anos

### 5.2 Interpretação

O sistema tende ao equilíbrio de forma estável, o que significa que pequenas perturbações serão absorvidas.

---

## 6. Clusters de Atividade Comercial

### 6.1 Classificação dos Bairros

| Categoria | Número de Bairros | Percentual |
|-----------|-------------------|------------|
| Alta Atividade | 3 | 4.0% |
| Média Atividade | 59 | 78.7% |
| Baixa Atividade | 13 | 17.3% |

---

## 7. Fatores que Explicam a Dinâmica Comercial

### 7.1 Por que alguns bairros têm comércio "morto"?

Com base no modelo, identificamos os seguintes fatores:

1. **Baixa densidade populacional**: Bairros com menos habitantes têm menor demanda
2. **Renda média baixa**: Reduz o potencial de consumo local
3. **Baixa acessibilidade**: Bairros periféricos com pouca conectividade
4. **Competição de vizinhos**: Fluxo comercial para bairros mais atrativos
5. **Alta taxa de mortalidade empresarial**: Fechamentos superam aberturas

### 7.2 Por que novos comércios surgem em certas regiões?

1. **Alto potencial de atratividade**: Combinação de população + renda
2. **Efeito de aglomeração**: Empresas atraem outras empresas
3. **Difusão espacial**: Expansão a partir de centros comerciais existentes
4. **Capacidade de suporte não saturada**: Espaço para novos negócios

### 7.3 Casos Específicos

#### Centro de Curitiba
- Alta densidade comercial histórica
- Boa acessibilidade (transporte público)
- Diversificação de atividades
- Desafio: competição com shoppings

#### Cidade Industrial (CIC)
- Maior bairro em área e população
- Preços imobiliários mais acessíveis
- Crescimento de microempresas
- Foco em indústria e serviços

#### Batel
- Alta renda média
- Comércio de luxo
- Baixa taxa de mortalidade empresarial
- Público de maior poder aquisitivo

---

## 8. Conclusões

1. O modelo de equações diferenciais parciais captura adequadamente a dinâmica 
   de crescimento e declínio comercial nos bairros de Curitiba.

2. A distribuição comercial apresenta forte autocorrelação espacial (clusters).

3. Os principais drivers da atividade comercial são: população, renda e acessibilidade.

4. Bairros periféricos tendem a perder atividade comercial para centros mais 
   consolidados devido ao efeito de advecção do modelo.

5. A estabilidade do sistema sugere que intervenções localizadas podem ter efeitos 
   duradouros na revitalização de áreas comerciais em declínio.

---

## 9. Limitações e Trabalhos Futuros

### Limitações
- Geometrias dos bairros são aproximadas
- Dados de renda são estimativas baseadas em médias
- Modelo não considera fatores externos (políticas públicas, crises econômicas)

### Trabalhos Futuros
- Incorporar dados de mobilidade urbana
- Modelar setores específicos (varejo, serviços, alimentação)
- Validar com séries históricas mais longas
- Incluir variáveis de infraestrutura urbana

---

## 10. Referências

1. IBGE - Instituto Brasileiro de Geografia e Estatística. Censo Demográfico 2022.
2. Prefeitura de Curitiba - Secretaria de Planejamento, Finanças e Orçamento. 2024.
3. IPPUC - Instituto de Pesquisa e Planejamento Urbano de Curitiba.
4. Fisher, R.A. (1937). The wave of advance of advantageous genes. Annals of Eugenics.
5. Hotelling, H. (1929). Stability in Competition. Economic Journal.

---

**Documento gerado automaticamente pelo Sistema de Modelagem de Dinâmica Comercial de Curitiba**  
**Autor: Luiz Tiago Wilcke**
