# Funcionamento do sistema e cálculo de pontuação

## Fluxo geral

```mermaid
flowchart TD
    A[Usuário envia PDF do relatório GRSAC] --> B[Streamlit: app.py]
    B --> C[Extrair texto do PDF]
    C --> D[Identificar CNPJ válido]

    D --> E{CNPJ encontrado?}
    E -->|Sim| F[Consultar bases locais]
    E -->|Não| G[Solicitar CNPJ manual]
    G --> H{CNPJ manual válido?}
    H -->|Sim| F
    H -->|Não| I[Manter consulta externa como indisponível]

    F --> J[IBAMA: embargo ativo?]
    F --> K[MTE: cadastro de empregadores?]
    I --> J
    I --> K

    B --> L{Modelo BERT habilitado?}
    L -->|Sim| M[Dividir texto em janelas]
    M --> N[Calcular probabilidade de conformidade]
    N --> O[Média das probabilidades]
    L -->|Não| P[BERT não utilizado]

    C --> Q[Analisar texto e segmento]
    J --> R[Aplicar regras]
    K --> R
    O --> R
    P --> R
    Q --> R

    R --> S[Calcular score e nível]
    S --> T[Gerar recomendações]
    T --> U[Exibir dashboard]
    U --> V[Gerar laudo PDF]
```

## Cálculo de pontuação

```mermaid
flowchart LR
    A[Score inicial = 100] --> B[Somar penalidades]
    B --> C[Score final = max 0, 100 - penalidades]
    C --> D{Faixa do score}

    D -->|0 <= score < 30| E[Nível 1 - Não conforme]
    D -->|30 <= score < 50| F[Nível 2 - Baixo]
    D -->|50 <= score < 70| G[Nível 3 - Médio]
    D -->|70 <= score < 85| H[Nível 4 - Alto]
    D -->|85 <= score <= 100| I[Nível 5 - Excelência]
```

### Penalidades

| Verificação | Condição | Penalidade |
|---|---|---:|
| Tabela EST | Ausente e segmento S1 ou S2 | -20 |
| Tabela GVR | Ausente para qualquer segmento | -15 |
| Tabela GER | Ausente e segmento S1 ou S2 | -15 |
| Greenwashing | Alegação suspeita sem evidência suficiente | Até -15 no total |
| IBAMA | CNPJ com embargo ativo | -30 |
| MTE | CNPJ na lista suja | -30 |
| BERT | Probabilidade de conformidade menor que 50% | -10 |

O greenwashing é avaliado por categoria. Cada categoria pode gerar até 5 pontos de penalidade, limitada a 15 pontos no conjunto. A penalidade é omitida quando há evidência de certificação, auditoria, verificação, metodologia ou padrão reconhecido; a categoria de expressão contraditória é sempre penalizada.

### Regras das tabelas

| Tabela | S1 | S2 | S3 | S4 | S5 |
|---|:---:|:---:|:---:|:---:|:---:|
| GVR - Governança de riscos SAC | Obrigatória | Obrigatória | Obrigatória | Obrigatória | Obrigatória |
| EST - Estratégia e impactos | Obrigatória | Obrigatória | Facultativa | Facultativa | Facultativa |
| GER - Gerenciamento de riscos SAC | Obrigatória | Obrigatória | Facultativa | Facultativa | Facultativa |
| MEM - Métricas e indicadores | Facultativa | Facultativa | Facultativa | Facultativa | Facultativa |
| OPO - Oportunidades | Facultativa | Facultativa | Facultativa | Facultativa | Facultativa |

## Exemplo de cálculo

Considere um relatório do segmento S1 com:

- tabela EST ausente: -20;
- tabela GVR presente;
- tabela GER presente;
- uma ocorrência de greenwashing sem evidência: -5;
- embargo IBAMA ativo: -30;
- CNPJ ausente na lista suja MTE;
- BERT com probabilidade de conformidade igual a 65%.

```text
Score = 100 - (20 + 5 + 30)
Score = 45
Nível = Nível 2 - Baixo
```

O BERT não gera penalidade porque sua probabilidade é maior ou igual a 50%.
