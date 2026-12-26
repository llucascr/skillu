---
name: "ruleset-config"
description: "Use quando o usuário chamar /ruleset-config seguido do nome de um repositório, ou pedir para criar uma ruleset de proteção da branch main em um repositório do GitHub."
---

# /ruleset-config <repositório>

Cria (ou atualiza) uma ruleset ativa que protege a branch `main` do repositório informado. Ao chamar o comando, o usuário já autorizou essa configuração: não peça confirmação de novo, a não ser nos casos marcados abaixo.

## Configuração padrão

- Nome: `Proteção da main`
- Enforcement: **active**
- Alvo: `refs/heads/main`
- Regras:
  - `deletion`: impede apagar a main
  - `non_fast_forward`: bloqueia force push
  - `pull_request`: exige PR para fazer merge, com 0 aprovações obrigatórias (assim um dev sozinho consegue fazer merge do próprio PR) e descartando aprovações antigas quando houver push novo
- Bypass: nenhum (as regras valem também para os admins)

Se o usuário passar opções junto com o comando (por exemplo "com 1 aprovação", "exigir status check build", "histórico linear", "admins podem ignorar"), ajuste a configuração:
- Aprovações: `required_approving_review_count`
- Status checks: adicione `{"type":"required_status_checks","parameters":{"strict_required_status_checks_policy":true,"required_status_checks":[{"context":"<nome>"}]}}`
- Histórico linear: adicione `{"type":"required_linear_history"}`
- Bypass de admin: `"bypass_actors":[{"actor_id":5,"actor_type":"RepositoryRole","bypass_mode":"always"}]`

## Passos

### 1. Descobrir o repositório completo

O argumento pode vir como `dono/repo` ou só como `repo`. Se vier só `repo`, o dono é o usuário autenticado:

```bash
gh api user --jq .login
```

Se não vier nenhum argumento, pergunte qual é o repositório.

### 2. Escolher como acessar o GitHub

Tente nesta ordem:
1. **GitHub CLI (`gh`)** em um shell onde ele esteja autenticado. Primeiro o shell do computador do usuário (device_bash), se estiver disponível, depois o shell local. Verifique com `gh auth status`. Se o `gh` não estiver autenticado, não peça token nem senha. Diga ao usuário que ele pode rodar `gh auth login` e siga para a opção 2.
2. **Navegador** (o preferido da sessão), seguindo a seção "Alternativa pelo navegador" no fim deste arquivo.

### 3. Conferir o repositório

```bash
gh api repos/OWNER/REPO --jq '{private: .private, default_branch: .default_branch}'
gh api repos/OWNER/REPO/branches/main --jq .name
```

- Se a branch `main` não existir, pare e avise o usuário, mostrando qual é a branch padrão. Pergunte se ele quer proteger essa branch.
- Se o repositório for privado, avise que no plano GitHub Free as rulesets só são aplicadas em repositórios públicos. A chamada da API pode falhar com 403.

### 4. Ver se já existe uma ruleset

```bash
gh api repos/OWNER/REPO/rulesets --jq '.[] | {id, name, enforcement}'
```

- Se já existir uma ruleset chamada `Proteção da main`, atualize essa mesma ruleset com `PUT repos/OWNER/REPO/rulesets/<id>`, sem criar uma duplicada.
- Se existir outra ruleset que já mira a `main`, mostre o nome dela ao usuário e pergunte se ele quer criar mais uma mesmo assim. Rulesets se somam, então nada é sobrescrito.

### 5. Criar a ruleset

```bash
gh api --method POST repos/OWNER/REPO/rulesets --input - <<'EOF'
{
  "name": "Proteção da main",
  "target": "branch",
  "enforcement": "active",
  "conditions": {
    "ref_name": { "include": ["refs/heads/main"], "exclude": [] }
  },
  "bypass_actors": [],
  "rules": [
    { "type": "deletion" },
    { "type": "non_fast_forward" },
    {
      "type": "pull_request",
      "parameters": {
        "required_approving_review_count": 0,
        "dismiss_stale_reviews_on_push": true,
        "require_code_owner_review": false,
        "require_last_push_approval": false,
        "required_review_thread_resolution": false
      }
    }
  ]
}
EOF
```

Para atualizar, use `--method PUT` com `repos/OWNER/REPO/rulesets/<id>` e o mesmo corpo.

Erros comuns:
- **403 com "Upgrade to GitHub Pro or make this repository public"**: é a limitação do plano Free em repositório privado. Explique isso e não tente de novo.
- **403 ou 404 sem essa mensagem**: o usuário não é admin do repositório, ou o token não tem permissão de administração. Diga isso ao usuário.
- **422**: mostre a mensagem do GitHub, corrija o JSON e tente uma vez.

### 6. Verificar

```bash
gh api repos/OWNER/REPO/rules/branches/main --jq '.[].type'
```

Esse endpoint só retorna regras de rulesets ativas. Se `deletion`, `non_fast_forward` e `pull_request` aparecerem, a ruleset está valendo.

### 7. Responder

Em português, de forma curta:
- o link `https://github.com/OWNER/REPO/rules/<id>`
- as regras aplicadas
- qualquer aviso (repositório privado no plano Free, ruleset anterior que continua ativa)
- como testar: um `git push origin main` direto deve ser recusado

## Alternativa pelo navegador

Use só se o `gh` não estiver disponível ou autenticado.

1. Abra `https://github.com/OWNER/REPO/settings/rules`. Se a página pedir login, deixe o usuário entrar por conta própria (nunca digite senha nem código) e espere.
2. Clique em **New ruleset → New branch ruleset**.
3. Em **Ruleset name**, digite `Proteção da main`.
4. Em **Enforcement status**, escolha **Active**.
5. Em **Target branches → Add target → Include by pattern**, digite `main`.
6. Marque **Restrict deletions**, **Block force pushes** e **Require a pull request before merging**. Deixe as aprovações obrigatórias em 0 e marque "Dismiss stale pull request approvals when new commits are pushed".
7. Deixe a **Bypass list** vazia.
8. Clique em **Create** e confira se a ruleset aparece na lista como Active.