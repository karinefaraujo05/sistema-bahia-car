# Mover o app pro Brasil (Fly.io São Paulo)

**Objetivo:** tirar o app do Render (Oregon/EUA) e pôr no Fly.io região `gru` (São Paulo).
O banco Neon **já está em São Paulo** e **não muda** — por isso não há migração de dados,
só troca de onde o app roda. Resultado: app, banco e usuário os três no Brasil → páginas
rápidas, sem a travessia EUA↔Brasil. Custo ~US$4/mês (512MB) contra US$7 do Render.

É **seguro e reversível**: durante o teste, Render e Fly apontam pro MESMO banco. Se algo
der errado, é só continuar usando o Render. Só desligue o Render depois que o Fly estiver ok.

---

## 1. Instalar e entrar no Fly (uma vez)

```bash
# instalar o CLI (macOS)
brew install flyctl

# criar a conta / entrar (abre o navegador). O Fly NÃO tem plano grátis:
# vai pedir um cartão (o mesmo que você usou no Render serve).
fly auth signup      # ou: fly auth login  (se já tiver conta)
```

## 2. Criar o app (sem deployar ainda)

O `fly.toml` já está pronto no repo. Rode na raiz do projeto:

```bash
fly launch --no-deploy --copy-config --name bahia-car --region gru
```

- Se o nome `bahia-car` já estiver em uso no Fly (é global), escolha outro
  (ex.: `bahia-car-loja`) e ajuste o campo `app` no `fly.toml`.
- Responda **não** a "criar Postgres/Redis?" — já temos o Neon.

## 3. Setar os segredos (copie os valores do painel do Render → Environment)

```bash
fly secrets set \
  DATABASE_URL='<o MESMO DATABASE_URL do Render — Neon São Paulo, não mude>' \
  SECRET_KEY='<o MESMO SECRET_KEY do Render — reusar evita deslogar todo mundo>' \
  ALLOWED_HOSTS='bahia-car.fly.dev' \
  CSRF_TRUSTED_ORIGINS='https://bahia-car.fly.dev' \
  ADMIN_URL='<o mesmo ADMIN_URL do Render>' \
  AWS_STORAGE_BUCKET_NAME='<idem Render>' \
  AWS_ACCESS_KEY_ID='<idem Render>' \
  AWS_SECRET_ACCESS_KEY='<idem Render>' \
  AWS_S3_ENDPOINT_URL='<idem Render>' \
  AWS_S3_REGION_NAME='<idem Render, ex.: auto>'
```

Observações:
- Troque `bahia-car.fly.dev` pelo host real se você mudou o nome do app no passo 2.
- **NÃO** sete as variáveis `RESP_USUARIO/RESP_SENHA/...`: o dono já existe no banco
  (é o mesmo Neon) — setá-las tentaria recriar o usuário.
- Quando configurar o e-mail (ver `esqueci minha senha`), adicione aqui também
  `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`, `DEFAULT_FROM_EMAIL`.

## 4. Deployar

```bash
fly deploy
```

O `start.sh` roda `migrate` no boot (idempotente — as migrações já estão aplicadas no
banco, então não muda nada) e sobe o gunicorn.

## 5. Verificar (antes de trocar de vez)

```bash
fly open                 # abre https://bahia-car.fly.dev
```
Confira, pela URL do Fly:
- `/saude/` responde 200 (deve vir BEM mais rápido que no Render);
- login funciona;
- **gerar um PDF de contrato** (é o que mais consome memória — confirma que 512MB basta);
- uma foto de carro abre (prova que o R2 está acessível pelo Fly).

Se o PDF derrubar o app por falta de memória, suba pra 1GB: no `fly.toml`,
`memory = "1024mb"`, e `fly deploy` de novo (fica ~US$7, aí igual ao Render — mas
só se 512MB não der conta).

## 6. Trocar de vez (cutover)

- Avise quem usa pra passar a acessar a URL do Fly (ou configure um **domínio próprio**
  no Fly: `fly certs add seudominio.com.br` e aponte o DNS — aí a URL fica estável e
  independe do host).
- Medir de novo a latência pra comprovar o ganho.

## 7. Desligar o Render (só depois de uns dias ok no Fly)

- No painel do Render, **suspender** o serviço `bahia-car` (para de cobrar os US$7).
- Mantenha os backups (`backup-banco.yml`) rodando — eles são do banco, independem do host.

---

## Notas

- **Nada de migração de dados:** o banco é o mesmo Neon de São Paulo o tempo todo.
- **Rollback:** enquanto o Render não for suspenso, ele continua no ar apontando pro
  mesmo banco — dá pra voltar a usá-lo a qualquer momento.
- **Neon "dorme":** no plano free, o banco suspende após ~5 min ocioso. No horário da
  loja o uso mantém ele acordado; a 1ª requisição da manhã pode levar ~1–2s. Se incomodar,
  dá pra manter o pinger (`manter-acordado.yml`) cutucando `/saude/` só no horário comercial.
- **Custo:** 512MB em `gru` ≈ US$4/mês. 256MB ≈ US$3,5 (arriscado pro PDF). 1GB ≈ US$7.
