"""
YouTube Automation — CLI Entry Point
Run the full pipeline or individual stages from the command line.
"""

import click
from rich.console import Console
from rich.panel import Panel

from pipeline.orchestrator import PipelineOrchestrator
from pipeline.config import Settings

console = Console()


@click.group()
@click.version_option(version="0.1.0", prog_name="ytauto")
def cli():
    """🎬 YouTube Automation — AI-powered content production pipeline."""
    pass


@cli.command()
@click.option("--topic", "-t", required=True, help="Video topic or title")
@click.option("--tone", "-T", default="casual", type=click.Choice(["professional", "casual", "educational", "entertaining"]))
@click.option("--length", "-l", default="medium", type=click.Choice(["short", "medium", "long"]))
@click.option("--skip-render", is_flag=True, help="Skip the video render stage")
def run(topic: str, tone: str, length: str, skip_render: bool):
    """Run the full content production pipeline."""
    console.print(Panel.fit(
        f"[bold red]▶ Starting Pipeline[/]\n"
        f"  Topic  : {topic}\n"
        f"  Tone   : {tone}\n"
        f"  Length : {length}",
        border_style="red",
    ))

    settings = Settings()
    pipeline = PipelineOrchestrator(settings)
    pipeline.run(
        topic=topic,
        tone=tone,
        length=length,
        skip_render=skip_render,
    )


@cli.command()
@click.option("--topic", "-t", required=True, help="Topic to research")
def research(topic: str):
    """Run only the content research stage."""
    console.print(f"[cyan]🔍 Researching:[/] {topic}")
    settings = Settings()
    pipeline = PipelineOrchestrator(settings)
    pipeline.run_research(topic)


@cli.command()
@click.option("--topic", "-t", required=True)
@click.option("--tone", "-T", default="casual")
@click.option("--length", "-l", default="medium")
def script(topic: str, tone: str, length: str):
    """Generate a script for a given topic."""
    console.print(f"[magenta]✍️  Generating script for:[/] {topic}")
    settings = Settings()
    pipeline = PipelineOrchestrator(settings)
    pipeline.run_script(topic, tone, length)


@cli.command()
@click.argument("script_path", type=click.Path(exists=True))
@click.option("--voice", "-v", default="adam")
def voiceover(script_path: str, voice: str):
    """Generate voiceover from a script file."""
    console.print(f"[green]🎙️  Generating voiceover:[/] {script_path}")
    settings = Settings()
    pipeline = PipelineOrchestrator(settings)
    pipeline.run_voiceover(script_path, voice)


@cli.command()
@click.option("--project-dir", "-p", required=True, type=click.Path(exists=True))
def render(project_dir: str):
    """Render video using Remotion from a project directory."""
    console.print(f"[yellow]🎬 Rendering:[/] {project_dir}")
    settings = Settings()
    pipeline = PipelineOrchestrator(settings)
    pipeline.run_render(project_dir)


if __name__ == "__main__":
    cli()
