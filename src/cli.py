import os
import sys
import time
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any

# Add src directory to path for direct execution
if __name__ == '__main__':
    src_path = str(Path(__file__).parent)
    if src_path not in sys.path:
        sys.path.insert(0, src_path)

import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, MofNCompleteColumn
from rich.table import Table
from rich.panel import Panel
from rich.prompt import Prompt
from rich.logging import RichHandler

# Try relative imports first, fall back to absolute imports
try:
    from .config import ConfigManager
    from .core.orchestrator import Orchestrator
    from .autonomous_runner import AutonomousRunner
except ImportError:
    from config import ConfigManager
    from core.orchestrator import Orchestrator
    from autonomous_runner import AutonomousRunner

# Initialize Rich console
console = Console()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(message)s",
    datefmt="[%X]",
    handlers=[RichHandler(rich_tracebacks=True)]
)

logger = logging.getLogger(__name__)

@click.group()
@click.version_option()
def cli():
    """Autonomous macOS Agent - Advanced AI-powered automation system"""
    pass

@cli.command()
@click.option('--config', '-c', help='Path to configuration file', default='config.yaml')
@click.option('--daemon', '-d', is_flag=True, help='Run as background daemon')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
@click.option('--qwen3-coder', is_flag=True, help='Use Qwen3-Coder model via Ollama')
@click.option('--glm45', is_flag=True, help='Use GLM-4.5 model via OpenRouter')
@click.option('--gpt5-nano', is_flag=True, help='Use GPT-5-nano model via OpenAI')
@click.option('--gpt5-mini', is_flag=True, help='Use GPT-5-mini model via OpenAI')
@click.option('--model', '-m', help='Override LM Studio model (e.g., "lucy-128k")')
def autonomous(config, daemon, verbose, qwen3_coder, glm45, gpt5_nano, gpt5_mini, model):
    """Run the agent in fully autonomous mode"""
    
    console.print("\n🤖 [bold cyan]AUTONOMOUS MODE[/bold cyan]")
    console.print("[yellow]⚠️  This mode runs the agent completely independently[/yellow]")
    console.print("[yellow]⚠️  The agent will make its own decisions and take actions[/yellow]")
    console.print("[yellow]⚠️  Use Ctrl+C to stop the agent[/yellow]\n")
    
    # Confirmation for autonomous mode
    confirm = input("Are you sure you want to start autonomous mode? (yes/no): ")
    if confirm.lower() not in ['yes', 'y']:
        console.print("[red]Autonomous mode cancelled[/red]")
        return
    
    try:
        # Create and run autonomous agent
        runner = AutonomousRunner(
            config_path=config, 
            use_qwen3_coder=qwen3_coder, 
            use_glm45=glm45,
            use_gpt5_nano=gpt5_nano,
            use_gpt5_mini=gpt5_mini,
            custom_model=model
        )
        
        if daemon:
            console.print("[green]Starting autonomous agent as daemon...[/green]")
            # This would need to be implemented in the runner
            runner.run()
        else:
            console.print("[green]Starting autonomous agent...[/green]")
            runner.run()
            
    except Exception as e:
        console.print(f"[red]Autonomous mode failed: {e}[/red]")
        sys.exit(1)

@cli.command()
@click.option('--config', '-c', help='Path to configuration file', default='config.yaml')
@click.option('--provider', '-p', help='LLM provider to use', 
              type=click.Choice(['openai', 'anthropic', 'groq', 'openrouter', 'ollama', 'lmstudio']))
@click.option('--model', '-m', help='Specific model to use')
@click.option('--agents', '-a', type=int, help='Number of parallel agents')
@click.option('--timeout', '-t', type=int, help='Task timeout in seconds')
@click.option('--no-synthesis', is_flag=True, help='Disable result synthesis')
@click.option('--safety-mode/--no-safety-mode', default=True, help='Enable/disable safety mode')
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose output')
@click.option('--interactive', '-i', is_flag=True, help='Interactive mode')
@click.argument('task', required=False)
def run(config, provider, model, agents, timeout, no_synthesis, safety_mode, verbose, interactive, task):
    """Run a task with the autonomous macOS agent (legacy mode)"""
    
    # Set up logging level
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        # Load configuration
        config_manager = ConfigManager(config)
        agent_config = config_manager.load_config()
        
        # Override config with command line arguments
        if provider:
            agent_config.llm.default_provider = provider
        if model:
            if provider and provider in agent_config.llm.providers:
                agent_config.llm.providers[provider].model = model
        if agents:
            agent_config.orchestrator.max_workers = agents
        if timeout:
            agent_config.agent.task_timeout = timeout
        if no_synthesis:
            agent_config.orchestrator.enable_synthesis = False
        
        agent_config.agent.safety_mode = safety_mode
        
        # Validate configuration
        if not config_manager.validate_config():
            console.print("[red]Configuration validation failed[/red]")
            sys.exit(1)
        
        # Create necessary directories
        config_manager.create_directories()
        
        # Initialize orchestrator
        orchestrator = Orchestrator(agent_config)
        
        # Interactive mode
        if interactive:
            run_interactive_mode(orchestrator, agent_config)
        else:
            # Single task mode
            if not task:
                console.print("[red]Task is required in non-interactive mode[/red]")
                sys.exit(1)
            
            execute_single_task(orchestrator, task, agent_config)
    
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        if verbose:
            console.print_exception()
        sys.exit(1)

def run_interactive_mode(orchestrator: Orchestrator, config):
    """Run the agent in interactive mode"""
    console.print(Panel.fit(
        "[bold green]Autonomous macOS Agent[/bold green]\n"
        f"Provider: {config.llm.default_provider}\n"
        f"Agents: {config.orchestrator.max_workers}\n"
        f"Safety Mode: {config.agent.safety_mode}",
        title="Agent Configuration"
    ))
    
    console.print("[dim]Type 'help' for available commands, 'quit' to exit[/dim]")
    
    while True:
        try:
            user_input = Prompt.ask("\n[bold cyan]Task[/bold cyan]").strip()
            
            if user_input.lower() in ['quit', 'exit']:
                console.print("[green]Goodbye![/green]")
                break
            
            if user_input.lower() == 'help':
                show_help()
                continue
            
            if user_input.lower() == 'status':
                show_status(orchestrator)
                continue
            
            if user_input.lower() == 'config':
                show_config(config)
                continue
            
            if user_input.lower().startswith('set '):
                handle_set_command(user_input, config)
                continue
            
            if not user_input:
                continue
            
            # Execute the task
            execute_single_task(orchestrator, user_input, config)
        
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrupted by user[/yellow]")
            break
        except Exception as e:
            console.print(f"[red]Error: {e}[/red]")

def execute_single_task(orchestrator: Orchestrator, task: str, config):
    """Execute a single task"""
    console.print(f"\n[bold yellow]Starting task:[/bold yellow] {task}")
    
    # Set up progress tracking
    progress_data = {}
    
    def progress_callback(agent_id: int, status: str):
        progress_data[agent_id] = status
    
    orchestrator.set_progress_callback(progress_callback)
    
    # Execute task with progress display
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        MofNCompleteColumn(),
        console=console,
        transient=True
    ) as progress:
        
        main_task = progress.add_task("Executing task...", total=None)
        
        # Execute the task
        result = orchestrator.execute_task(task)
        
        progress.update(main_task, completed=True)
    
    # Display results
    display_results(result, config)

def display_results(result: Dict[str, Any], config):
    """Display task execution results"""
    status = result.get('status', 'unknown')
    
    if status == 'success':
        console.print(f"\n[bold green]✓ Task completed successfully[/bold green]")
    elif status == 'partial':
        console.print(f"\n[bold yellow]⚠ Task partially completed[/bold yellow]")
    else:
        console.print(f"\n[bold red]✗ Task failed[/bold red]")
    
    # Show execution summary
    execution_time = result.get('execution_time', 0)
    num_agents = result.get('num_agents', 0)
    
    console.print(f"[dim]Execution time: {execution_time:.2f}s | Agents: {num_agents}[/dim]")
    
    # Show final result
    final_result = result.get('final_result', {})
    if final_result:
        result_content = final_result.get('content', 'No content')
        console.print(f"\n[bold]Result:[/bold]\n{result_content}")
    
    # Show agent results in verbose mode
    if logging.getLogger().level == logging.DEBUG:
        agent_results = result.get('agent_results', [])
        if agent_results:
            console.print("\n[bold]Agent Results:[/bold]")
            for i, agent_result in enumerate(agent_results):
                status = agent_result.get('status', 'unknown')
                subtask = agent_result.get('subtask', 'Unknown subtask')
                console.print(f"  Agent {i}: [{status}] {subtask}")

def show_help():
    """Show help information"""
    help_text = """
[bold cyan]Available Commands:[/bold cyan]
  help          - Show this help message
  status        - Show orchestrator status
  config        - Show current configuration
  set <key> <value> - Set configuration value
  quit/exit     - Exit the program
  
[bold cyan]Examples:[/bold cyan]
  Take a screenshot of the entire screen
  Open Safari and navigate to google.com
  Find and click on the Downloads folder in Finder
  Type "Hello World" in the active text field
  
[bold cyan]Configuration:[/bold cyan]
  set provider openai      - Switch to OpenAI provider
  set agents 6            - Use 6 parallel agents
  set safety-mode false   - Disable safety mode
    """
    console.print(help_text)

def show_status(orchestrator: Orchestrator):
    """Show orchestrator status"""
    health = orchestrator.health_check()
    
    table = Table(title="Orchestrator Status")
    table.add_column("Component", style="cyan")
    table.add_column("Status", style="green")
    table.add_column("Details", style="dim")
    
    table.add_row("Orchestrator", health.get('orchestrator', 'unknown'), 
                  f"Agents: {health.get('num_agents', 0)}")
    
    # LLM Provider status
    llm_health = health.get('llm_provider', {})
    for provider, status in llm_health.items():
        table.add_row(f"LLM {provider}", "✓" if status else "✗", "")
    
    # Tool Manager status
    tool_health = health.get('tool_manager', {})
    for tool, status in tool_health.items():
        tool_status = status.get('status', 'unknown')
        table.add_row(f"Tool {tool}", "✓" if tool_status == 'healthy' else "✗", 
                      f"Actions: {status.get('actions', 0)}")
    
    console.print(table)

def show_config(config):
    """Show current configuration"""
    table = Table(title="Configuration")
    table.add_column("Setting", style="cyan")
    table.add_column("Value", style="green")
    
    table.add_row("Default Provider", config.llm.default_provider)
    table.add_row("Max Agents", str(config.orchestrator.max_workers))
    table.add_row("Task Timeout", f"{config.agent.task_timeout}s")
    table.add_row("Safety Mode", str(config.agent.safety_mode))
    table.add_row("Enable Synthesis", str(config.orchestrator.enable_synthesis))
    
    console.print(table)

def handle_set_command(command: str, config):
    """Handle set configuration commands"""
    parts = command.split()
    if len(parts) < 3:
        console.print("[red]Usage: set <key> <value>[/red]")
        return
    
    key = parts[1]
    value = ' '.join(parts[2:])
    
    try:
        if key == 'provider':
            if value in config.llm.providers:
                config.llm.default_provider = value
                console.print(f"[green]Set provider to {value}[/green]")
            else:
                console.print(f"[red]Unknown provider: {value}[/red]")
        
        elif key == 'agents':
            config.orchestrator.max_workers = int(value)
            console.print(f"[green]Set agents to {value}[/green]")
        
        elif key == 'timeout':
            config.agent.task_timeout = int(value)
            console.print(f"[green]Set timeout to {value}s[/green]")
        
        elif key == 'safety-mode':
            config.agent.safety_mode = value.lower() in ['true', '1', 'yes', 'on']
            console.print(f"[green]Set safety mode to {config.agent.safety_mode}[/green]")
        
        else:
            console.print(f"[red]Unknown setting: {key}[/red]")
    
    except ValueError:
        console.print(f"[red]Invalid value for {key}: {value}[/red]")

@cli.command()
@click.option('--config', '-c', help='Path to configuration file', default='config.yaml')
def health(config):
    """Check system health"""
    try:
        config_manager = ConfigManager(config)
        agent_config = config_manager.load_config()
        
        orchestrator = Orchestrator(agent_config)
        health_result = orchestrator.health_check()
        
        console.print(json.dumps(health_result, indent=2))
    
    except Exception as e:
        console.print(f"[red]Health check failed: {e}[/red]")
        sys.exit(1)

@cli.command()
@click.option('--config', '-c', help='Path to configuration file', default='config.yaml')
def validate(config):
    """Validate configuration"""
    try:
        config_manager = ConfigManager(config)
        agent_config = config_manager.load_config()
        
        if config_manager.validate_config():
            console.print("[green]✓ Configuration is valid[/green]")
        else:
            console.print("[red]✗ Configuration validation failed[/red]")
            sys.exit(1)
    
    except Exception as e:
        console.print(f"[red]Configuration error: {e}[/red]")
        sys.exit(1)

@cli.command()
@click.option('--config', '-c', help='Path to configuration file', default='config.yaml')
def providers(config):
    """List available LLM providers"""
    try:
        config_manager = ConfigManager(config)
        agent_config = config_manager.load_config()
        
        table = Table(title="LLM Providers")
        table.add_column("Provider", style="cyan")
        table.add_column("Model", style="green")
        table.add_column("Enabled", style="yellow")
        table.add_column("API Key", style="dim")
        
        for name, provider in agent_config.llm.providers.items():
            api_key_status = "✓" if provider.get_api_key() else "✗"
            table.add_row(
                name,
                provider.model,
                "✓" if provider.enabled else "✗",
                api_key_status
            )
        
        console.print(table)
    
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")
        sys.exit(1)

if __name__ == '__main__':
    cli()