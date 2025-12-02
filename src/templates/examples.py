"""Example copywriting templates and prompts."""

EXAMPLE_PROMPTS = {
    "social_media_post": """Crie um post para Instagram sobre:
Produto: {product}
Benefício principal: {benefit}
Público-alvo: {audience}
Tom: {tone}
""",
    "email_subject": """Crie 5 linhas de assunto de email para:
Campanha: {campaign}
Objetivo: {goal}
Público: {audience}
""",
    "landing_page_headline": """Crie uma headline impactante para:
Produto/Serviço: {product}
Promessa principal: {promise}
Diferencial: {differentiator}
""",
    "product_description": """Escreva uma descrição de produto que vende:
Produto: {product}
Características: {features}
Benefícios: {benefits}
Público-alvo: {audience}
""",
    "ad_copy": """Crie copy para anúncio pago:
Plataforma: {platform}
Produto: {product}
Objetivo: {objective}
Limite de caracteres: {char_limit}
""",
}

COPYWRITING_EXAMPLES = {
    "aida_example": """
Exemplo de AIDA para e-commerce:

📱 **Atenção**: Seu smartphone está travando de novo?

**Interesse**: Imagine ter um celular que dura o dia todo, com 256GB de armazenamento e câmera profissional de 108MP.

**Desejo**: O novo Galaxy X Pro oferece tudo isso e mais:
- Bateria que dura 2 dias
- Processador 30% mais rápido
- 5G ultra-rápido
- Garantia de 2 anos

**Ação**: Compre agora com 20% OFF e ganhe frete grátis!
[QUERO MEU GALAXY X PRO]
""",
    "pas_example": """
Exemplo de PAS para serviço:

**Problema**: Sua empresa está perdendo vendas por não ter presença digital forte?

**Agitação**: Enquanto você lê isso, seus concorrentes estão conquistando clientes online. A cada dia que passa, você perde oportunidades de crescimento. Clientes procuram no Google e encontram... seus competidores.

**Solução**: Nossa agência cria sua presença digital completa em 30 dias:
- Site profissional otimizado para vendas
- Estratégia de redes sociais
- Campanhas de tráfego pago
- Conteúdo que converte

Agende uma consultoria gratuita hoje!
""",
    "social_media_example": """
Exemplo de post para Instagram:

🚀 Você sabia que 90% das pessoas desistem dos seus objetivos nos primeiros 3 meses?

Mas não precisa ser assim.

Nossa metodologia comprovada já ajudou +5.000 pessoas a transformar suas vidas:

✅ Definição clara de metas
✅ Plano de ação personalizado
✅ Acompanhamento semanal
✅ Comunidade de apoio

E o melhor: você começa HOJE, não na segunda-feira.

Link na bio para teste grátis de 7 dias 👆

#produtividade #metas #transformação #foco
""",
    "email_example": """
Exemplo de email de vendas:

Assunto: [Nome], você está cometendo este erro? 🤔

Olá [Nome],

Percebi que você baixou nosso guia sobre produtividade, mas ainda não experimentou nossa plataforma.

Deixe eu adivinhar: você está usando planilhas e lembretes do celular para gerenciar suas tarefas?

Eu também fazia isso... até descobrir que estava perdendo 2 horas por dia só organizando informações.

Com nossa plataforma, você:
→ Centraliza tudo em um só lugar
→ Automatiza tarefas repetitivas
→ Recebe lembretes inteligentes
→ Acompanha seu progresso em tempo real

Quer experimentar 14 dias grátis?

[SIM, QUERO TESTAR GRÁTIS]

Abs,
João Silva
CEO, ProdutivApp

PS: Esta oferta expira em 48h. Não perca!
""",
}

BRAND_VOICE_EXAMPLES = {
    "casual_friendly": {
        "tone": "Casual e amigável",
        "style": "Conversacional, usa emojis moderadamente",
        "keywords": ["você", "juntos", "fácil", "simples", "incrível"],
        "avoid": ["excelentíssimo", "outrossim", "formal demais"],
        "example": "Opa! Tudo bem? Olha só que incrível isso aqui... 🚀",
    },
    "professional_corporate": {
        "tone": "Profissional e corporativo",
        "style": "Formal, direto, baseado em dados",
        "keywords": ["solução", "resultado", "eficiência", "estratégia", "otimização"],
        "avoid": ["gírias", "emojis", "informalidade"],
        "example": "Nossa solução aumenta a eficiência operacional em até 40%.",
    },
    "inspiring_motivational": {
        "tone": "Inspirador e motivacional",
        "style": "Emocional, storytelling, empoderador",
        "keywords": ["transformação", "conquista", "sonhos", "possível", "jornada"],
        "avoid": ["negativo", "limitante", "impossível"],
        "example": "Sua jornada de transformação começa agora. Você é capaz! 💪",
    },
    "luxury_premium": {
        "tone": "Sofisticado e premium",
        "style": "Elegante, exclusivo, aspiracional",
        "keywords": ["exclusivo", "premium", "sofisticado", "excepcional", "refinado"],
        "avoid": ["barato", "promoção", "comum"],
        "example": "Uma experiência excepcional reservada para poucos.",
    },
}
