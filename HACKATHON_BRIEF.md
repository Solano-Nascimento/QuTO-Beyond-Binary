# QuTO Hackathon — Briefing consolidado

Este documento compila as informações relevantes da apresentação transcrita para orientar o trabalho da equipe. A transcrição automática pode conter erros; em caso de conflito, o README oficial do desafio e as instruções dos organizadores são a fonte de verdade.

## 1. Objetivo central

O desafio consiste em preparar estados quânticos e demonstrar, de forma convincente, que o emaranhamento está realmente presente.

O conceito central é o de **entanglement witness**: uma quantidade observável, estimada a partir de medições, que permite certificar emaranhamento sob hipóteses explícitas.

A equipe deverá:

1. preparar estados emaranhados;
2. medir observáveis suficientes para construir um witness;
3. provar ou certificar emaranhamento multipartite genuíno;
4. explicar claramente a metodologia, as incertezas e as limitações;
5. escalar os experimentos para o maior número de qubits possível, sem sacrificar a validade da evidência.

Os três eixos principais de avaliação são:

- correção teórica e experimental da demonstração;
- variedade de estados qualitativamente distintos;
- número de qubits efetivamente emaranhados.

## 2. Parte 1 — IQM Spark

A primeira parte é um aquecimento no processador de cinco qubits e representa aproximadamente 30% da avaliação total, conforme explicado na apresentação.

### Requisitos principais

- preparar pelo menos **dois estados emaranhados qualitativamente distintos**;
- usar todos os cinco qubits;
- demonstrar emaranhamento multipartite genuíno dos cinco qubits para cada estado;
- escolher e justificar um método de entanglement witness;
- considerar a topologia em estrela do Spark ao projetar e transpilar os circuitos;
- reportar como os shots foram selecionados e analisados;
- não selecionar apenas os resultados que favorecem a conclusão.

Exemplos de famílias de estados mencionados na apresentação incluem GHZ, W, estados em anel e estados lineares. A escolha final deve priorizar estados realmente distintos e uma certificação que a equipe consiga explicar.

### Entregáveis da Parte 1

- código executável no QCentroid;
- notebook principal ou script final;
- tabela em Excel ou CSV com um resumo dos experimentos;
- descrição dos estados, circuitos, medições, witness, shots e resultados;
- link para o notebook/script no formulário de submissão do hackathon;
- apresentação capaz de explicar por que os resultados sustentam a conclusão.

## 3. Parte 2 — Escala no IQM Resonance

A segunda parte é a principal, representando aproximadamente 70% da avaliação. O objetivo é levar a mesma linha de raciocínio para os computadores do IQM Resonance e construir a evidência mais convincente possível.

O Resonance oferece sistemas maiores que o Spark, incluindo sistemas na ordem de dezenas de qubits. A apresentação mencionou um sistema Emerald de até 54 qubits e outros sistemas menores; disponibilidade, topologia e calibração devem ser verificadas no momento do experimento.

### Estratégia de escala

A equipe terá de decidir como distribuir esforço entre:

- aumentar o número de qubits emaranhados;
- demonstrar mais famílias de estados;
- melhorar a qualidade da certificação;
- otimizar o circuito para a topologia e o hardware reais.

A apresentação mencionou uma parcela flexível da avaliação para equilibrar número de qubits e variedade de experimentos. O percentual exato deve ser confirmado no material oficial ou com os organizadores, pois houve uma correção verbal durante a fala.

### Aspectos de hardware

Antes de executar experimentos, analisar:

- topologia e conectividade atuais;
- erros de portas de um e dois qubits;
- erros de leitura;
- calibração e disponibilidade do sistema;
- mapeamento lógico-físico;
- profundidade e quantidade de portas de dois qubits;
- custo de roteamento e decomposição em portas nativas.

Ferramentas e técnicas citadas como relevantes:

- seleção de qubits com melhor qualidade;
- otimização de layout e roteamento;
- dynamical decoupling;
- mitigação de erro de leitura;
- análise de scheduling/pulse quando aplicável;
- métricas de qualidade e dados de calibração do Resonance.

Essas técnicas devem ser reportadas separadamente das medições brutas. Qualquer mitigação ou pós-processamento precisa ser descrito, justificado e aplicado de modo reprodutível.

## 4. Integridade estatística

O resultado não deve ser construído escolhendo apenas shots ou execuções que deram certo.

Devemos manter:

- contagens brutas de todos os resultados retornados;
- número total de shots solicitados e recebidos;
- configuração do circuito e do backend;
- identificador de cada execução;
- parâmetros de transpilation e layout;
- versão do código e data da execução;
- falhas, execuções incompletas e tentativas descartadas, com justificativa.

O relatório deve distinguir claramente:

- simulação local;
- resultados de fake backend;
- análise de transpilation;
- resultados reais de hardware.

Simulações e métricas de backends falsos não devem ser apresentadas como medições do QPU.

## 5. Ambiente e recursos

Recursos indicados na apresentação:

- QCentroid LaunchPad para desenvolvimento e testes;
- IQM Resonance para acesso aos computadores quânticos;
- IQM Academy para tutoriais;
- IQM Docs para documentação das bibliotecas e APIs;
- notebooks iniciais de conexão com o Resonance;
- suporte a Qiskit ou Cirq, conforme a preferência da equipe.

O acesso ao hardware e os créditos devem ser confirmados com os organizadores. A apresentação mencionou créditos iniciais e possibilidade de créditos adicionais; esses valores não devem ser tratados como requisito fixo sem confirmação.

Para tokens de acesso ao Resonance, usar o mecanismo indicado na própria plataforma e nunca commitar tokens, senhas ou arquivos de credenciais no repositório.

## 6. Estado atual deste repositório

O repositório já contém uma implementação e estudos relacionados a GHZ:

- preparação de GHZ independente de backend;
- witness baseado em medições Z e X;
- simulações ideais e ruidosas;
- estudos de escalabilidade local;
- análise offline de roteamento;
- notebook preparado para uma execução LAGRANGE, com execução de QPU desabilitada por padrão;
- resultados simulados separados de resultados reais.

Esse trabalho atende uma parte importante da preparação para a Parte 1, mas ainda precisamos:

- validar o conteúdo contra o README oficial do desafio;
- implementar e analisar pelo menos um segundo estado qualitativamente distinto;
- confirmar o método de certificação para cada estado;
- executar os testes locais;
- obter acesso e aprovação explícita antes de consumir shots reais;
- preencher as tabelas de submissão somente com resultados corretamente classificados.

## 7. Plano de trabalho recomendado

### Fase A — Requisitos e baseline

1. Ler o README oficial e os notebooks de exemplo.
2. Registrar formato esperado de entrada e saída.
3. Confirmar backend, topologia, número de shots e formato de submissão.
4. Manter o repositório da equipe como fonte única do código compartilhado.

### Fase B — Validação local

1. Executar os testes existentes.
2. Reproduzir as simulações GHZ.
3. Verificar os cálculos do witness e das incertezas.
4. Comparar pelo menos duas famílias de estados.
5. Gerar tabelas e gráficos reproduzíveis.

### Fase C — Spark

1. Confirmar a conectividade física dos cinco qubits.
2. Transpilar os circuitos para a topologia real.
3. Executar os circuitos de medição com shots suficientes.
4. Preservar os resultados brutos.
5. Calcular o witness e o intervalo de confiança.
6. Documentar limitações e eventuais falhas.

### Fase D — Resonance

1. Selecionar o backend com base em calibração e conectividade.
2. Escolher layout físico e estratégia de roteamento.
3. Avaliar profundidade e portas de dois qubits antes de executar.
4. Rodar experimentos escaláveis e reprodutíveis.
5. Comparar número de qubits, variedade de estados e qualidade da certificação.
6. Separar medições brutas, mitigadas e simuladas.

### Fase E — Submissão

1. Consolidar código e notebooks.
2. Gerar a tabela Excel/CSV exigida.
3. Revisar se todos os números têm origem identificável.
4. Preparar a apresentação com metodologia, evidência, incertezas e limitações.
5. Enviar os links e materiais pelo formulário indicado pelos organizadores.

## 8. Perguntas ainda pendentes

Antes de fechar a estratégia, confirmar:

- qual é o README oficial mais atualizado;
- quais estados, backends e números de shots são obrigatórios;
- qual é o formato exato da tabela Excel/CSV;
- qual é o formulário oficial de submissão;
- qual é a distribuição final da pontuação;
- quais créditos e tokens estão disponíveis;
- qual backend Resonance será usado;
- se há exigência de uma função ou formato específico para o solver QCentroid.
