# ranking-expansao-gold Specification

## Purpose

Classificar candidatos à expansão na Paraíba e registrar as razões, os insumos e a robustez de cada publicação do ranking.

## Requirements

### Requirement: RE1 Elegibilidade e cobertura

O ranking SHALL avaliar o cadastro ativo da UF 25, usar referências estaduais comuns de população, base de crescimento e VAB, exigir população de pelo menos 30.000, excluir as duas unidades simuladas e pontuar somente perfis completos. Cada município avaliado SHALL ter situação e motivo quando excluído.

#### Scenario: Piso e motivos

- **WHEN** um município tem 29.999 habitantes, outro tem 30.000 com perfil completo e um terceiro é unidade atual
- **THEN** o primeiro fica abaixo do piso, o segundo pode ser classificado e a unidade atual é excluída da expansão
- **AND** falta de insumo, ausência confirmada e inconsistência são diagnosticadas sem transformar nulos em zero ou atribuir notas e posições aos excluídos

#### Scenario: Cobertura impeditiva

- **WHEN** qualquer uma das duas referências carece de perfil válido ou há menos de dez candidatos pontuáveis
- **THEN** a operação registra a causa e preserva a publicação válida anterior, quando houver

### Requirement: RE2 Normalização e similaridade

Os quatro critérios brutos SHALL usar min-max entre elegíveis completos, na escala 0–100. Cada unidade SHALL ser projetada na mesma escala com coordenadas limitadas a 0–100. A semelhança SHALL ser 100 menos a menor distância absoluta média nas quatro coordenadas às duas unidades.

#### Scenario: Escala e perfil de referência

- **WHEN** mínimo e máximo coincidem para um critério
- **THEN** a nota desse critério é 50 para candidatos e referências
- **AND** em critérios não constantes, valores de referência fora da escala são limitados aos extremos, inclusive se a unidade estiver abaixo do piso

### Requirement: RE3 Score, posição e explicabilidade

O ranking SHALL ponderar participação industrial, VAB industrial, população, crescimento e semelhança por 30%, 20%, 20%, 15% e 15%. A ordenação SHALL usar score decrescente sem arredondamento de exibição, nota de participação decrescente e código IBGE crescente. PIB per capita SHALL ter caráter informativo.

#### Scenario: Score verificável

- **WHEN** as quatro notas são 50, 50, 50 e 25 e as distâncias às referências são 12,5 e 43,75
- **THEN** a semelhança é 87,5 e o score 51,875
- **AND** valores originais, inclusive denominador industrial, notas, pesos, score, posição, referências, extremos e perfis permitem reproduzir o resultado e justificar o Top 3 e o Top 10

#### Scenario: Desempate

- **WHEN** dois candidatos empatam no score calculado
- **THEN** prevalece a maior nota de participação industrial e, persistindo o empate, o menor código IBGE
- **AND** scores distintos que se igualam na exibição mantêm a ordem calculada

### Requirement: RE4 Sensibilidade dos pesos

A Gold SHALL avaliar todas as 32 combinações de multiplicadores 0,8 e 1,2 sobre os cinco pesos, renormalizar a soma para 100% e preservar universo, notas e desempates. Cada cenário SHALL registrar pesos efetivos e interseção com o Top 10 base, com destaque ao pior resultado.

#### Scenario: Meta de estabilidade

- **WHEN** o menor número de cidades em comum entre os 32 cenários e a base é 6
- **THEN** o aceite de estabilidade falha e o resultado é registrado com os pesos do cenário
- **AND** a meta do PRD é cumprida quando cada interseção é de pelo menos sete cidades

### Requirement: RE5 Validação retroativa

O retroativo SHALL remover apenas o filtro de unidade existente, preservar piso e cobertura, recalcular a escala e excluir a própria unidade do cálculo de sua semelhança. O cenário SHALL registrar universo, parâmetros, posições aplicáveis, limite e resultado.

#### Scenario: Terço superior

- **WHEN** onze municípios são classificados no retroativo
- **THEN** as duas unidades precisam alcançar posição até 4
- **AND** se alguma unidade fica além do limite, o aceite falha

#### Scenario: Teste impedido

- **WHEN** o piso populacional ou a cobertura impede que ambas sejam avaliadas
- **THEN** o cenário registra resultado inconclusivo e identifica o impedimento, preservando os pesos e os critérios do PRD
