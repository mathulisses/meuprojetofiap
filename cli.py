"""Command-line interface for the AI Copywriter Agent."""
import os
from pathlib import Path
from typing import Optional
from uuid import uuid4

import typer
from rich.console import Console
from rich.markdown import Markdown
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
from rich.table import Table
from dotenv import load_dotenv

from config.settings import settings
from src.agent import CopywriterAgent
from src.knowledge_base import KnowledgeBase
from src.memory import MemoryManager

# Load environment variables
load_dotenv()

app = typer.Typer(
    name="copywriter",
    help="AI Copywriter Agent CLI - Your AI-powered copywriting assistant",
)
console = Console()

# Global instances
kb: Optional[KnowledgeBase] = None
mm: Optional[MemoryManager] = None
agent: Optional[CopywriterAgent] = None
current_user_id: Optional[str] = None
current_conversation_id: Optional[str] = None


def init_services():
    """Initialize services."""
    global kb, mm, agent

    if agent is not None:
        return

    console.print("[yellow]Inicializando serviços...[/yellow]")

    # Create data directory
    Path("./data").mkdir(exist_ok=True)

    # Initialize knowledge base
    kb = KnowledgeBase(persist_directory=settings.chroma_persist_dir)

    # Initialize memory manager
    mm = MemoryManager(database_url=settings.database_url)

    # Initialize agent
    api_key = (
        settings.anthropic_api_key
        if settings.llm_provider == "anthropic"
        else settings.openai_api_key
    )

    if not api_key:
        console.print(
            "[red]Erro: API key não configurada. Configure no arquivo .env[/red]"
        )
        raise typer.Exit(1)

    agent = CopywriterAgent(
        llm_provider=settings.llm_provider,
        model=settings.llm_model,
        api_key=api_key,
        temperature=settings.llm_temperature,
        max_tokens=settings.llm_max_tokens,
        knowledge_base=kb,
        memory_manager=mm,
    )

    console.print("[green]✓ Serviços inicializados![/green]\n")


@app.command()
def interactive():
    """Start interactive chat mode."""
    global current_user_id, current_conversation_id

    init_services()

    console.print(
        Panel.fit(
            "[bold cyan]AI Copywriter Agent[/bold cyan]\n"
            "Seu assistente especializado em copywriting",
            border_style="cyan",
        )
    )

    # Get or create user
    user_id = Prompt.ask("\n[cyan]Seu ID de usuário[/cyan]", default="default_user")
    current_user_id = user_id

    user = mm.get_or_create_user(user_id)
    console.print(f"[green]✓ Bem-vindo, {user.name or user_id}![/green]")

    # Create or select conversation
    create_new = Confirm.ask("\nIniciar nova conversa?", default=True)

    if create_new:
        title = Prompt.ask("Título da conversa (opcional)", default=None)
        conv = mm.create_conversation(user_id, title=title)
        current_conversation_id = conv.conversation_id
        console.print(f"[green]✓ Nova conversa criada![/green]")
    else:
        conversations = mm.get_user_conversations(user_id, limit=5)
        if conversations:
            console.print("\n[cyan]Conversas recentes:[/cyan]")
            for i, conv in enumerate(conversations, 1):
                console.print(f"{i}. {conv.title or conv.conversation_id[:8]}")

            choice = Prompt.ask("Escolha uma conversa", default="1")
            try:
                current_conversation_id = conversations[int(choice) - 1].conversation_id
            except (ValueError, IndexError):
                current_conversation_id = conversations[0].conversation_id
        else:
            console.print("[yellow]Nenhuma conversa encontrada. Criando nova...[/yellow]")
            conv = mm.create_conversation(user_id)
            current_conversation_id = conv.conversation_id

    console.print("\n[dim]Digite sua mensagem (ou 'sair' para encerrar)[/dim]\n")

    # Chat loop
    while True:
        try:
            # Get user input
            user_input = Prompt.ask("\n[bold green]Você[/bold green]")

            if user_input.lower() in ["sair", "exit", "quit"]:
                console.print("[yellow]Até logo![/yellow]")
                break

            if not user_input.strip():
                continue

            # Generate response
            console.print("\n[dim]Gerando resposta...[/dim]")

            response = agent.generate(
                prompt=user_input,
                user_id=current_user_id,
                conversation_id=current_conversation_id,
                use_knowledge_base=True,
                save_to_memory=True,
            )

            # Display response
            console.print("\n[bold cyan]Assistente:[/bold cyan]")
            console.print(Markdown(response))

        except KeyboardInterrupt:
            console.print("\n[yellow]Interrompido. Até logo![/yellow]")
            break
        except Exception as e:
            console.print(f"\n[red]Erro: {e}[/red]")


@app.command()
def generate(
    prompt: str = typer.Argument(..., help="Prompt for generation"),
    template: Optional[str] = typer.Option(None, "--template", "-t", help="Template to use"),
    user_id: str = typer.Option("default_user", "--user", "-u", help="User ID"),
):
    """Generate copywriting content from a prompt."""
    init_services()

    console.print("[dim]Gerando conteúdo...[/dim]\n")

    try:
        response = agent.generate(
            prompt=prompt,
            user_id=user_id,
            template=template,
            use_knowledge_base=True,
            save_to_memory=False,
        )

        console.print(Panel(Markdown(response), title="[cyan]Resultado[/cyan]", border_style="cyan"))

    except Exception as e:
        console.print(f"[red]Erro: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def analyze(copy: str = typer.Argument(..., help="Copy to analyze")):
    """Analyze a piece of copy."""
    init_services()

    console.print("[dim]Analisando copy...[/dim]\n")

    try:
        result = agent.analyze_copy(copy)

        if result["success"]:
            console.print(
                Panel(
                    Markdown(result["analysis"]),
                    title="[cyan]Análise[/cyan]",
                    border_style="cyan",
                )
            )
        else:
            console.print(f"[red]Erro: {result.get('error')}[/red]")

    except Exception as e:
        console.print(f"[red]Erro: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def improve(
    copy: str = typer.Argument(..., help="Copy to improve"),
    focus: Optional[str] = typer.Option(None, "--focus", "-f", help="Focus area"),
):
    """Improve existing copy."""
    init_services()

    console.print("[dim]Melhorando copy...[/dim]\n")

    try:
        improved = agent.improve_copy(copy, focus=focus)

        console.print(
            Panel(
                Markdown(improved),
                title="[cyan]Copy Melhorada[/cyan]",
                border_style="cyan",
            )
        )

    except Exception as e:
        console.print(f"[red]Erro: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def templates():
    """List available copywriting templates."""
    init_services()

    templates_list = agent.get_available_templates()

    table = Table(title="Templates Disponíveis", border_style="cyan")
    table.add_column("Nome", style="cyan")
    table.add_column("Descrição", style="white")

    template_descriptions = {
        "aida": "Atenção, Interesse, Desejo, Ação",
        "pas": "Problema, Agitação, Solução",
        "social_media": "Otimizado para redes sociais",
        "email": "E-mail marketing",
        "landing_page": "Landing pages de conversão",
    }

    for template in templates_list:
        table.add_row(template, template_descriptions.get(template, ""))

    console.print(table)


@app.command()
def add_knowledge(
    file_path: str = typer.Argument(..., help="Path to file to add"),
):
    """Add a document to the knowledge base."""
    init_services()

    path = Path(file_path)
    if not path.exists():
        console.print(f"[red]Arquivo não encontrado: {file_path}[/red]")
        raise typer.Exit(1)

    console.print(f"[dim]Adicionando {path.name} ao banco de conhecimento...[/dim]")

    try:
        ids = kb.add_document(str(path))
        console.print(f"[green]✓ Adicionado {len(ids)} chunks ao banco de conhecimento![/green]")

    except Exception as e:
        console.print(f"[red]Erro: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def search_knowledge(
    query: str = typer.Argument(..., help="Search query"),
    k: int = typer.Option(5, "--limit", "-k", help="Number of results"),
):
    """Search the knowledge base."""
    init_services()

    console.print(f"[dim]Procurando por: {query}[/dim]\n")

    try:
        results = kb.search(query, k=k)

        if not results:
            console.print("[yellow]Nenhum resultado encontrado.[/yellow]")
            return

        for i, doc in enumerate(results, 1):
            console.print(
                Panel(
                    doc.page_content,
                    title=f"[cyan]Resultado {i}[/cyan]",
                    subtitle=f"[dim]{doc.metadata.get('source', 'unknown')}[/dim]",
                    border_style="cyan",
                )
            )
            console.print()

    except Exception as e:
        console.print(f"[red]Erro: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def kb_stats():
    """Show knowledge base statistics."""
    init_services()

    try:
        stats = kb.get_collection_stats()

        table = Table(title="Estatísticas do Banco de Conhecimento", border_style="cyan")
        table.add_column("Métrica", style="cyan")
        table.add_column("Valor", style="white")

        table.add_row("Total de documentos", str(stats.get("total_documents", 0)))
        table.add_row("Collection", stats.get("collection_name", ""))
        table.add_row("Diretório", stats.get("persist_directory", ""))

        console.print(table)

    except Exception as e:
        console.print(f"[red]Erro: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def version():
    """Show version information."""
    console.print("[cyan]AI Copywriter Agent v1.0.0[/cyan]")
    console.print(f"LLM Provider: {settings.llm_provider}")
    console.print(f"Model: {settings.llm_model}")


if __name__ == "__main__":
    app()
