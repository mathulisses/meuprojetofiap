# 🚀 Guia de Início Rápido - AI Copywriter Agent

## Instalação em 5 Minutos

### 1. Clone e prepare o ambiente

```bash
git clone <repository-url>
cd meuprojetofiap
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou: venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### 2. Configure a API Key

```bash
cp .env.example .env
```

Edite `.env` e adicione sua chave:

```env
ANTHROPIC_API_KEY=sk-ant-...
```

### 3. Teste!

```bash
# Modo interativo
python cli.py interactive

# Ou geração direta
python cli.py generate "Crie um post para Instagram sobre um curso de Python"
```

## 📖 Primeiros Passos

### Usar Templates

```bash
python cli.py templates  # Ver templates disponíveis

python cli.py generate "Vender smartwatch" --template aida
```

### Adicionar Conhecimento

```bash
# Já incluímos um guia de copywriting!
python cli.py add-knowledge data/knowledge/copywriting_frameworks.txt

# Ver o que foi adicionado
python cli.py kb-stats
```

### Modo API

```bash
# Iniciar servidor
python -m uvicorn src.api.main:app --reload

# Acessar docs
# http://localhost:8000/docs
```

### Exemplo Completo

```bash
# Ver exemplo completo funcionando
cd examples
python basic_usage.py
```

## 💡 Dicas Rápidas

1. **Melhor qualidade**: Use `claude-3-5-sonnet` ou `gpt-4-turbo`
2. **Mais rápido**: Use `claude-3-haiku` ou `gpt-3.5-turbo`
3. **Mais criativo**: Aumente `LLM_TEMPERATURE` para 0.8-0.9
4. **Mais consistente**: Diminua `LLM_TEMPERATURE` para 0.2-0.3

## 🆘 Problemas Comuns

### "Module not found"
```bash
pip install -r requirements.txt
```

### "API key not configured"
```bash
# Verifique se o .env existe e tem a chave correta
cat .env | grep API_KEY
```

### "Database error"
```bash
# O banco é criado automaticamente, mas certifique-se que a pasta data/ existe
mkdir -p data
```

## 📚 Próximos Passos

- Leia o [README.md](README.md) completo
- Explore os [exemplos](examples/basic_usage.py)
- Configure seu [brand voice](#configurar-brand-voice)
- Adicione seu próprio [conhecimento](#adicionar-conhecimento)

## 🎯 Casos de Uso Principais

### 1. Gerar Posts para Redes Sociais
```bash
python cli.py generate "Post sobre produtividade" --template social_media
```

### 2. Criar Email Marketing
```bash
python cli.py generate "Email de lançamento de produto" --template email
```

### 3. Melhorar Copy Existente
```bash
python cli.py improve "Compre agora! Produto bom e barato."
```

### 4. Analisar Copy
```bash
python cli.py analyze "Seu texto de copy aqui"
```

---

**Pronto para começar? Execute `python cli.py interactive` e converse com seu copywriter AI!**
