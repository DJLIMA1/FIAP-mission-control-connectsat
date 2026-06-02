try:
    import pyfiglet
    from rich.console import Console
    from rich.align import Align
    from rich.text import Text
except ImportError:
    pyfiglet = None


def main():
    if pyfiglet is None:
        print("Global Solution 2026.1 - Mission Control AI")
        return

    console = Console()
    linha1 = pyfiglet.figlet_format("Global Solution", font="slant")
    linha2 = pyfiglet.figlet_format("Mission Control AI", font="slant")
    console.print(Align.center(Text(linha1, style="bold cyan")))
    console.print(Align.center(Text(linha2, style="bold blue")))
    console.print(Align.center(Text("2026.1 - FIAP - ConnectSat", style="italic")))


if __name__ == "__main__":
    main()
