"""
Exemplos básicos de uso do AI Copywriter Agent.
"""
import os
from dotenv import load_dotenv

from config.settings import settings
from src.agent import CopywriterAgent
from src.knowledge_base import KnowledgeBase
from src.memory import MemoryManager

# Carregar variáveis de ambiente
load_dotenv()


def exemplo_1_geracao_simples():
    """Exemplo 1: Geração simples de copy."""
    print("=" * 60)
    print("EXEMPLO 1: Geração Simples de Copy")
    print("=" * 60)

    # Inicializar agente
    agent = CopywriterAgent(
        llm_provider=settings.llm_provider,
        model=settings.llm_model,
        api_key=settings.anthropic_api_key or settings.openai_api_key,
    )

    # Gerar copy
    prompt = "Crie um post para Instagram sobre um curso de Python para iniciantes"
    resultado = agent.generate(prompt, save_to_memory=False)

    print(f"\nPrompt: {prompt}")
    print(f"\nResultado:\n{resultado}\n")


def exemplo_2_com_template():
    """Exemplo 2: Usando templates específicos."""
    print("=" * 60)
    print("EXEMPLO 2: Usando Templates")
    print("=" * 60)

    agent = CopywriterAgent(
        llm_provider=settings.llm_provider,
        model=settings.llm_model,
        api_key=settings.anthropic_api_key or settings.openai_api_key,
    )

    # Usar template AIDA
    prompt = "Vender um smartwatch com monitor cardíaco e GPS"
    resultado = agent.generate_with_template(
        prompt=prompt,
        template="aida",
    )

    print(f"\nTemplate: AIDA")
    print(f"Prompt: {prompt}")
    print(f"\nResultado:\n{resultado}\n")


def exemplo_3_com_memoria():
    """Exemplo 3: Usando memória de contexto do usuário."""
    print("=" * 60)
    print("EXEMPLO 3: Com Memória de Contexto")
    print("=" * 60)

    # Inicializar componentes
    mm = MemoryManager()
    agent = CopywriterAgent(
        llm_provider=settings.llm_provider,
        model=settings.llm_model,
        api_key=settings.anthropic_api_key or settings.openai_api_key,
        memory_manager=mm,
    )

    # Criar usuário com preferências
    user = mm.get_or_create_user(
        user_id="exemplo_user",
        name="João Silva",
        preferences={
            "target_audience": "Empreendedores digitais",
            "objectives": ["Vendas", "Engajamento"],
            "preferred_formats": ["Social media", "Email"],
        },
        brand_voice={
            "tone": "Motivador e inspirador",
            "style": "Conversacional com storytelling",
            "keywords": ["transformação", "liberdade", "sucesso"],
            "avoid": ["promessas irreais", "linguagem agressiva"],
        },
    )

    print(f"Usuário criado: {user.name}")
    print(f"Brand Voice: {user.brand_voice.get('tone')}")

    # Criar conversa
    conv = mm.create_conversation(
        user_id="exemplo_user",
        title="Campanha Lançamento Produto",
    )

    print(f"Conversa criada: {conv.conversation_id}")

    # Gerar copy com contexto do usuário
    resultado = agent.generate(
        prompt="Crie um post sobre nosso novo curso de marketing digital",
        user_id="exemplo_user",
        conversation_id=conv.conversation_id,
        template="social_media",
    )

    print(f"\nResultado com contexto do usuário:\n{resultado}\n")

    # Ver histórico
    historico = mm.get_conversation_history(conv.conversation_id)
    print(f"Mensagens na conversa: {len(historico)}")


def exemplo_4_com_conhecimento():
    """Exemplo 4: Usando banco de conhecimento (RAG)."""
    print("=" * 60)
    print("EXEMPLO 4: Com Banco de Conhecimento (RAG)")
    print("=" * 60)

    # Inicializar componentes
    kb = KnowledgeBase()
    agent = CopywriterAgent(
        llm_provider=settings.llm_provider,
        model=settings.llm_model,
        api_key=settings.anthropic_api_key or settings.openai_api_key,
        knowledge_base=kb,
    )

    # Adicionar conhecimento
    conhecimento = """
    Framework PAS (Problema-Agitação-Solução):

    1. PROBLEMA: Identifique o problema do seu público-alvo de forma clara
    2. AGITAÇÃO: Amplifique a dor, mostre as consequências de não resolver
    3. SOLUÇÃO: Apresente seu produto/serviço como a solução ideal

    Exemplo de uso:
    - Problema: "Você está cansado de trabalhar 60 horas por semana?"
    - Agitação: "Enquanto isso, você perde momentos importantes com sua família..."
    - Solução: "Nossa metodologia de produtividade vai te ajudar a..."
    """

    kb.add_text(
        text=conhecimento,
        metadata={"category": "frameworks", "type": "PAS"},
        source="exemplo",
    )

    print("Conhecimento adicionado ao banco de dados\n")

    # Gerar copy usando o conhecimento
    resultado = agent.generate(
        prompt="Crie uma copy usando o framework PAS para vender um curso de gestão de tempo",
        use_knowledge_base=True,
    )

    print(f"Resultado com RAG:\n{resultado}\n")

    # Ver estatísticas do banco de conhecimento
    stats = kb.get_collection_stats()
    print(f"Total de documentos no KB: {stats['total_documents']}")


def exemplo_5_analise_e_melhoria():
    """Exemplo 5: Análise e melhoria de copy existente."""
    print("=" * 60)
    print("EXEMPLO 5: Análise e Melhoria de Copy")
    print("=" * 60)

    agent = CopywriterAgent(
        llm_provider=settings.llm_provider,
        model=settings.llm_model,
        api_key=settings.anthropic_api_key or settings.openai_api_key,
    )

    # Copy original (ruim)
    copy_original = """
    Curso de Marketing

    Aprenda marketing digital.
    Vários módulos.

    Compre agora!
    """

    print("Copy Original:")
    print(copy_original)

    # Analisar
    print("\n" + "=" * 40)
    print("ANÁLISE:")
    print("=" * 40)

    analise = agent.analyze_copy(copy_original)
    if analise["success"]:
        print(analise["analysis"])

    # Melhorar
    print("\n" + "=" * 40)
    print("VERSÃO MELHORADA:")
    print("=" * 40)

    copy_melhorada = agent.improve_copy(copy_original)
    print(copy_melhorada)


def exemplo_completo():
    """Exemplo completo: Campanha de marketing completa."""
    print("=" * 60)
    print("EXEMPLO COMPLETO: Campanha de Marketing")
    print("=" * 60)

    # Inicializar tudo
    kb = KnowledgeBase()
    mm = MemoryManager()
    agent = CopywriterAgent(
        llm_provider=settings.llm_provider,
        model=settings.llm_model,
        api_key=settings.anthropic_api_key or settings.openai_api_key,
        knowledge_base=kb,
        memory_manager=mm,
    )

    # 1. Criar perfil da empresa
    user = mm.get_or_create_user(
        user_id="tech_academy",
        name="Tech Academy",
        preferences={
            "target_audience": "Profissionais que querem transição de carreira para tech",
            "objectives": ["Vendas de cursos", "Construção de comunidade"],
            "preferred_formats": ["Social media", "Email", "Landing pages"],
        },
        brand_voice={
            "tone": "Profissional mas acessível, inspirador",
            "style": "Educativo com storytelling",
            "keywords": ["transformação", "carreira", "tecnologia", "futuro"],
            "avoid": ["promessas irreais", "preço como único argumento"],
        },
    )

    print(f"✓ Empresa criada: {user.name}\n")

    # 2. Adicionar conhecimento sobre o produto
    kb.add_text(
        text="""
        Curso Full Stack Python - Tech Academy

        Duração: 6 meses
        Formato: Online ao vivo + gravado
        Inclui: Projetos reais, mentoria, job hunting
        Diferenciais: Professores seniors de empresas top, turmas pequenas, garantia de emprego
        Depoimentos: 87% dos alunos conseguiram emprego em 6 meses
        Preço: 12x R$ 497 ou R$ 4.970 à vista
        """,
        metadata={"type": "product_info"},
        source="tech_academy",
    )

    print("✓ Conhecimento sobre produto adicionado\n")

    # 3. Criar campanha
    campanha = mm.create_conversation(
        user_id="tech_academy",
        title="Campanha Turma Novembro 2024",
        metadata={
            "campaign_type": "enrollment",
            "product": "Full Stack Python",
            "start_date": "2024-11-01",
        },
    )

    print(f"✓ Campanha criada: {campanha.title}\n")

    # 4. Gerar diferentes peças
    print("=" * 40)
    print("GERANDO PEÇAS DA CAMPANHA...")
    print("=" * 40 + "\n")

    # Email de lançamento
    print("1. EMAIL DE LANÇAMENTO:")
    print("-" * 40)
    email = agent.generate(
        prompt="Email de lançamento da nova turma, destacando transformação de carreira",
        user_id="tech_academy",
        conversation_id=campanha.conversation_id,
        template="email",
    )
    print(email)
    print("\n")

    # Post Instagram
    print("2. POST INSTAGRAM:")
    print("-" * 40)
    post = agent.generate(
        prompt="Post anunciando abertura de inscrições com senso de urgência",
        user_id="tech_academy",
        conversation_id=campanha.conversation_id,
        template="social_media",
    )
    print(post)
    print("\n")

    # Headline Landing Page
    print("3. LANDING PAGE:")
    print("-" * 40)
    landing = agent.generate(
        prompt="Copy completa para landing page de inscrição",
        user_id="tech_academy",
        conversation_id=campanha.conversation_id,
        template="landing_page",
    )
    print(landing)
    print("\n")

    # 5. Mostrar histórico
    historico = mm.get_conversation_messages(campanha.conversation_id)
    print(f"✓ Total de mensagens geradas: {len(historico)}")


if __name__ == "__main__":
    # Descomente o exemplo que quer executar:

    # exemplo_1_geracao_simples()
    # exemplo_2_com_template()
    # exemplo_3_com_memoria()
    # exemplo_4_com_conhecimento()
    # exemplo_5_analise_e_melhoria()
    exemplo_completo()
