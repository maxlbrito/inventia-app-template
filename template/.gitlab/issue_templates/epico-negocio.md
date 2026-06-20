<!-- Modelo de Epic de Negócio — Inventia.
     Para a equipe de PRODUTO (role Planner, sem acesso ao repositório): copie este conteúdo
     para a descrição do Epic no GitLab (ou use como issue description template).
     Regra: Epic = entregável de NEGÓCIO full-stack (back + front). BDD detalhado é OBRIGATÓRIO. -->

# Epic: <Nome do entregável de negócio>   <!-- ex.: Plano de Contas -->

## Contexto de negócio
<Por que este entregável existe; valor para o usuário; normas/restrições aplicáveis (EFD/SPED/ECD/ECF/Reinf…).>

## RF — Requisito de negócio (detalhado)
<O que o sistema deve fazer: regras, entidades, cálculos, perfis/permissões. Inclua requisitos
regulatórios (CR) quando houver.>

## Escopo
- **Inclui:** <…>
- **Não inclui (fora do escopo):** <…>   <!-- o que surgir aqui vira novo Epic/issue — entrega sem desvio -->

## Critérios de aceite — BDD (OBRIGATÓRIO)
```gherkin
Funcionalidade: <nome>
  Cenário: <caso principal>
    Dado <contexto / tenant>
    Quando <ação do usuário>
    Então <resultado observável>

  Cenário: <validação / caso de borda>
    Dado <…>
    Quando <…>
    Então <…>
```

## Fatia full-stack (back + front)
- **Backend:** <endpoints, modelo de dados, regras de negócio>
- **Frontend:** <telas / fluxos do usuário>
- *Um Epic só é **entregue** quando backend **e** frontend passam nos cenários acima.*

## Definição de Pronto do Epic
- [ ] Cenários BDD verdes (pytest-bdd no back + Playwright no front)
- [ ] DoD do playbook atendido (CI verde, cobertura ≥70%, segurança, docs/wiki atualizados)

/label ~"tipo::epico"
