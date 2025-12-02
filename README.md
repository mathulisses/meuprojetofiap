# 🚀 AI Copywriter Agent

Agente de I.A. especialista em copywriting com banco de conhecimento (RAG) e memória de contexto do usuário.

## ✨ Características

- 🤖 **Agente Especializado**: Copywriter profissional com conhecimento em múltiplos frameworks (AIDA, PAS, etc.)
- 📚 **Banco de Conhecimento**: Sistema RAG (Retrieval-Augmented Generation) com ChromaDB
- 🧠 **Memória de Contexto**: Armazena preferências do usuário, brand voice e histórico de conversas
- 🎯 **Templates**: Templates prontos para diferentes tipos de copy (social media, e-mail, landing pages)
- 🔌 **API REST**: API completa com FastAPI
- 💻 **CLI Interativa**: Interface de linha de comando elegante com Rich
- 🌐 **Multi-LLM**: Suporte para Claude (Anthropic) e GPT-4 (OpenAI)

## 📋 Pré-requisitos

- Python 3.9+
- API Key da Anthropic (Claude) ou OpenAI (GPT-4)

## 🛠️ Instalação

### 1. Clone o repositório

```bash
git clone <repository-url>
cd meuprojetofiap
```

### 2. Crie e ative o ambiente virtual

```bash
python -m venv venv

# Linux/Mac
source venv/bin/activate

# Windows
venv\Scripts\activate
```

### 3. Instale as dependências

```bash
pip install -r requirements.txt
```

### 4. Configure as variáveis de ambiente

```bash
cp .env.example .env
```

Edite o arquivo `.env` e adicione sua API key:

```env
# Para usar Claude (Anthropic)
ANTHROPIC_API_KEY=sua_chave_aqui
LLM_PROVIDER=anthropic
LLM_MODEL=claude-3-5-sonnet-20241022

# OU para usar OpenAI
OPENAI_API_KEY=sua_chave_aqui
LLM_PROVIDER=openai
LLM_MODEL=gpt-4-turbo-preview
```

## 🚀 Uso

### CLI - Modo Interativo

Inicie o chat interativo:

```bash
python cli.py interactive
```

### CLI - Comandos Diretos

Gerar copy a partir de um prompt:

```bash
python cli.py generate "Crie um post para Instagram sobre um curso de Python"
```

Usar um template específico:

```bash
python cli.py generate "Crie copy para landing page de curso online" --template landing_page
```

Analisar uma copy existente:

```bash
python cli.py analyze "Seu texto de copy aqui"
```

Melhorar uma copy:

```bash
python cli.py improve "Seu texto de copy aqui" --focus "CTA"
```

Listar templates disponíveis:

```bash
python cli.py templates
```

### Banco de Conhecimento

Adicionar documentos ao banco de conhecimento:

```bash
python cli.py add-knowledge ./caminho/para/documento.txt
```

Buscar no banco de conhecimento:

```bash
python cli.py search-knowledge "frameworks de copywriting" --limit 5
```

Ver estatísticas:

```bash
python cli.py kb-stats
```

### API REST

Inicie o servidor da API:

```bash
python -m uvicorn src.api.main:app --reload
```

Acesse a documentação interativa em: http://localhost:8000/docs

#### Exemplos de Requisições

**Criar Usuário:**

```bash
curl -X POST "http://localhost:8000/users" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user123",
    "name": "João Silva",
    "preferences": {
      "target_audience": "Empreendedores",
      "objectives": ["Vendas", "Engajamento"]
    },
    "brand_voice": {
      "tone": "Casual e motivador",
      "style": "Conversacional",
      "keywords": ["transformação", "resultado", "sucesso"]
    }
  }'
```

**Gerar Copy:**

```bash
curl -X POST "http://localhost:8000/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "Crie um post para Instagram sobre produtividade",
    "user_id": "user123",
    "template": "social_media",
    "use_knowledge_base": true
  }'
```

**Adicionar Conhecimento:**

```bash
curl -X POST "http://localhost:8000/knowledge" \
  -H "Content-Type: application/json" \
  -d '{
    "text": "Framework AIDA: Atenção, Interesse, Desejo, Ação...",
    "metadata": {"category": "frameworks"},
    "source": "copywriting_guide"
  }'
```

## 📚 Estrutura do Projeto

```
meuprojetofiap/
├── src/
│   ├── agent/              # Agente copywriter
│   │   ├── copywriter.py   # Implementação principal
│   │   └── prompts.py      # Prompts e templates
│   ├── knowledge_base/     # Sistema RAG
│   │   └── vector_store.py # ChromaDB integration
│   ├── memory/             # Sistema de memória
│   │   ├── models.py       # Modelos SQLAlchemy
│   │   └── manager.py      # Gerenciador de memória
│   ├── api/                # API REST
│   │   ├── main.py         # FastAPI application
│   │   └── models.py       # Pydantic models
│   └── templates/          # Templates de copy
│       └── examples.py     # Exemplos e templates
├── config/
│   └── settings.py         # Configurações
├── data/                   # Dados persistidos
│   ├── chroma/            # Vector database
│   ├── knowledge/         # Documentos de conhecimento
│   └── conversations/     # Conversas salvas
├── cli.py                 # Interface CLI
├── requirements.txt       # Dependências
└── README.md             # Este arquivo
```

## 🎯 Templates Disponíveis

### 1. AIDA
Framework clássico: Atenção → Interesse → Desejo → Ação

```bash
python cli.py generate "produto X" --template aida
```

### 2. PAS
Problema → Agitação → Solução

```bash
python cli.py generate "serviço Y" --template pas
```

### 3. Social Media
Otimizado para redes sociais (ganchos, hashtags, emojis)

```bash
python cli.py generate "post sobre Z" --template social_media
```

### 4. Email
E-mail marketing (assunto, preview, corpo, CTA)

```bash
python cli.py generate "campanha de email" --template email
```

### 5. Landing Page
Estrutura completa de landing page de conversão

```bash
python cli.py generate "landing page curso" --template landing_page
```

## 🧠 Sistema de Memória

O agente mantém memória de:

- **Preferências do Usuário**: Público-alvo, objetivos, formatos preferidos
- **Brand Voice**: Tom, estilo, palavras-chave, palavras a evitar
- **Histórico de Conversas**: Todas as interações são salvas e podem ser retomadas
- **Contexto de Projetos**: Metadados sobre campanhas e projetos específicos

### Configurar Brand Voice

Via API:

```bash
curl -X PATCH "http://localhost:8000/users/user123/brand-voice" \
  -H "Content-Type: application/json" \
  -d '{
    "tone": "Profissional mas acessível",
    "style": "Educativo e inspirador",
    "keywords": ["inovação", "tecnologia", "futuro"],
    "avoid": ["jargão técnico excessivo", "promessas irreais"]
  }'
```

### Atualizar Preferências

```bash
curl -X PATCH "http://localhost:8000/users/user123/preferences" \
  -H "Content-Type: application/json" \
  -d '{
    "target_audience": "Desenvolvedores Python",
    "objectives": ["Educação", "Comunidade"],
    "preferred_formats": ["Blog posts", "Tutoriais"]
  }'
```

## 📖 Banco de Conhecimento (RAG)

O sistema usa RAG para enriquecer respostas com conhecimento especializado.

### Adicionar Conhecimento

**Texto direto:**

```python
from src.knowledge_base import KnowledgeBase

kb = KnowledgeBase()
kb.add_text(
    text="Framework PAS é excelente para...",
    metadata={"category": "frameworks", "author": "Expert"},
    source="manual_input"
)
```

**Arquivo:**

```bash
python cli.py add-knowledge ./docs/copywriting_guide.txt
```

### Buscar Conhecimento

```bash
python cli.py search-knowledge "como escrever headlines" --limit 3
```

## 🔧 Configuração Avançada

### Alterar o Modelo LLM

No arquivo `.env`:

```env
# Para Claude Opus (mais poderoso)
LLM_MODEL=claude-3-opus-20240229

# Para Claude Haiku (mais rápido e econômico)
LLM_MODEL=claude-3-haiku-20240307

# Para GPT-4 Turbo
LLM_PROVIDER=openai
LLM_MODEL=gpt-4-turbo-preview
```

### Ajustar Temperatura

Criatividade vs. Consistência:

```env
# Mais criativo (0.7 - 1.0)
LLM_TEMPERATURE=0.9

# Mais consistente (0.0 - 0.3)
LLM_TEMPERATURE=0.2
```

### Configurar Banco de Dados

Por padrão usa SQLite, mas pode usar PostgreSQL:

```env
DATABASE_URL=postgresql://user:password@localhost/copywriter_db
```

## 📊 Exemplos de Uso

### 1. Campanha Completa de Social Media

```python
from src.agent import CopywriterAgent
from src.memory import MemoryManager

# Inicializar
agent = CopywriterAgent(...)
mm = MemoryManager()

# Criar usuário com brand voice
mm.create_user(
    user_id="empresa_x",
    brand_voice={
        "tone": "Inspirador e empoderador",
        "style": "Storytelling",
        "keywords": ["transformação", "sucesso", "comunidade"]
    }
)

# Criar conversa para a campanha
conv = mm.create_conversation(
    user_id="empresa_x",
    title="Campanha Produto Y - Novembro",
    metadata={"campaign": "black_friday", "product": "curso_online"}
)

# Gerar posts
post1 = agent.generate(
    "Post de lançamento do produto",
    user_id="empresa_x",
    conversation_id=conv.conversation_id,
    template="social_media"
)

post2 = agent.generate(
    "Post com depoimento de cliente",
    user_id="empresa_x",
    conversation_id=conv.conversation_id,
    template="social_media"
)
```

### 2. Análise e Melhoria de Copy

```python
# Copy existente
copy_original = """
Novo curso de Python!
Aprenda programação.
Clique aqui.
"""

# Analisar
analise = agent.analyze_copy(copy_original)
print(analise["analysis"])

# Melhorar
copy_melhorada = agent.improve_copy(
    copy_original,
    focus="CTA e benefícios"
)
print(copy_melhorada)
```

## 🧪 Testes

Execute os testes:

```bash
pytest tests/ -v
```

## 📝 TODO / Roadmap

- [ ] Suporte para mais formatos de documentos (PDF, DOCX)
- [ ] Interface web com Streamlit
- [ ] Integração com redes sociais (posting automático)
- [ ] A/B testing de copies
- [ ] Análise de sentimento e tom
- [ ] Geração de imagens com DALL-E
- [ ] Suporte multilíngue
- [ ] Dashboard de analytics

## 🤝 Contribuindo

Contribuições são bem-vindas! Sinta-se à vontade para:

1. Fork o projeto
2. Criar uma branch para sua feature (`git checkout -b feature/AmazingFeature`)
3. Commit suas mudanças (`git commit -m 'Add some AmazingFeature'`)
4. Push para a branch (`git push origin feature/AmazingFeature`)
5. Abrir um Pull Request

## 📄 Licença

Este projeto está sob a licença MIT.

## 🙏 Agradecimentos

- LangChain pela framework de agentes
- Anthropic pelo Claude API
- ChromaDB pelo vector database
- FastAPI pelo framework web
- Rich pelo CLI bonito

## 📧 Contato

Para dúvidas ou sugestões, abra uma issue no GitHub.

---

**Desenvolvido com ❤️ para copywriters e profissionais de marketing**
