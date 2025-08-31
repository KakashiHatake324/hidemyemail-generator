import asyncio
import datetime
import os
import time
from typing import Union, List, Optional
import re

from rich.text import Text
from rich.prompt import IntPrompt
from rich.console import Console
from rich.table import Table

from icloud import HideMyEmail


MAX_CONCURRENT_TASKS = 5


class RichHideMyEmail(HideMyEmail):
    cf1 = "rafael.txt"
    cf2 = "volatile.txt"
    _cookie_file = cf1

    def __init__(self, cookie_file=None):
        super().__init__()
        self.console = Console()
        self.table = Table()
        
        if cookie_file:
            self._cookie_file = cookie_file

        if os.path.exists(self._cookie_file):
            # load in a cookie string from file
            with open(self._cookie_file, "r") as f:
                self.cookies = [line for line in f if not line.startswith("//")][0]
        else:
            self.console.log(
                f'[bold yellow][WARN][/] No "{self._cookie_file}" file found! Generation might not work due to unauthorized access.'
            )

    async def _generate_one(self) -> Union[str, None]:
        # First, generate an email
        gen_res = await self.generate_email()

        if not gen_res:
            return
        elif "success" not in gen_res or not gen_res["success"]:
            error = gen_res["error"] if "error" in gen_res else {}
            err_msg = "Unknown"
            if type(error) == int and "reason" in gen_res:
                err_msg = gen_res["reason"]
            elif type(error) == dict and "errorMessage" in error:
                err_msg = error["errorMessage"]
            self.console.log(
                f"[bold red][ERR][/] - Failed to generate email. Reason: {err_msg}"
            )
            return

        email = gen_res["result"]["hme"]
        self.console.log(f'[50%] "{email}" - Successfully generated')

        # Then, reserve it
        reserve_res = await self.reserve_email(email)

        if not reserve_res:
            return
        elif "success" not in reserve_res or not reserve_res["success"]:
            error = reserve_res["error"] if "error" in reserve_res else {}
            err_msg = "Unknown"
            if type(error) == int and "reason" in reserve_res:
                err_msg = reserve_res["reason"]
            elif type(error) == dict and "errorMessage" in error:
                err_msg = error["errorMessage"]
            self.console.log(
                f'[bold red][ERR][/] "{email}" - Failed to reserve email. Reason: {err_msg}'
            )
            return

        self.console.log(f'[100%] "{email}" - Successfully reserved')
        return email

    async def _generate(self, num: int):
        tasks = []
        for _ in range(num):
            task = asyncio.ensure_future(self._generate_one())
            tasks.append(task)

        results = await asyncio.gather(*tasks)
        return [result for result in results if result is not None]

    async def generate(self, count: Optional[int]) -> List[str]:
        try:
            emails = []
            self.console.rule()
            if count is None:
                s = IntPrompt.ask(
                    Text.assemble(("How many iCloud emails you want to generate?")),
                    console=self.console,
                )

                count = int(s)
            self.console.log(f"Generating {count} email(s)...")
            self.console.rule()

            with self.console.status(f"[bold green]Generating iCloud email(s)..."):
                while count > 0:
                    batch = await self._generate(
                        count if count < MAX_CONCURRENT_TASKS else MAX_CONCURRENT_TASKS
                    )
                    count -= MAX_CONCURRENT_TASKS
                    emails += batch

            if len(emails) > 0:
                with open("emails.txt", "a+") as f:
                    f.write(os.linesep.join(emails) + os.linesep)

                self.console.rule()
                self.console.log(
                    f':star: Emails have been saved into the "emails.txt" file'
                )

                self.console.log(
                    f"[bold green]All done![/] Successfully generated [bold green]{len(emails)}[/] email(s)"
                )

            return emails
        except KeyboardInterrupt:
            return []



    async def list(self, active: bool, search: str) -> None:
        gen_res = await self.list_email()
        if not gen_res:
            return

        if "success" not in gen_res or not gen_res["success"]:
            error = gen_res["error"] if "error" in gen_res else {}
            err_msg = "Unknown"
            if type(error) == int and "reason" in gen_res:
                err_msg = gen_res["reason"]
            elif type(error) == dict and "errorMessage" in error:
                err_msg = error["errorMessage"]
            self.console.log(
                f"[bold red][ERR][/] - Failed to generate email. Reason: {err_msg}"
            )
            return

        self.table.add_column("Label")
        self.table.add_column("Hide my email")
        self.table.add_column("Created Date Time")
        self.table.add_column("IsActive")

        for row in gen_res["result"]["hmeEmails"]:
            if row["isActive"] == active:
                if search is not None and re.search(search, row["label"]):
                    self.table.add_row(
                        row["label"],
                        row["hme"],
                        str(
                            datetime.datetime.fromtimestamp(
                                row["createTimestamp"] / 1000
                            )
                        ),
                        str(row["isActive"]),
                    )
                else:
                    self.table.add_row(
                        row["label"],
                        row["hme"],
                        str(
                            datetime.datetime.fromtimestamp(
                                row["createTimestamp"] / 1000
                            )
                        ),
                        str(row["isActive"]),
                    )

        self.console.print(self.table)


async def generate(count: Optional[int]) -> None:
    async with RichHideMyEmail() as hme:
        await hme.generate(count)


async def list(active: bool, search: str) -> None:
    async with RichHideMyEmail() as hme:
        await hme.list(active, search)


async def auto_run(count: int = 5, interval_minutes: int = 45) -> None:
    """Run auto-generation for both cookie files"""
    cookie_files = ["rafael.txt", "volatile.txt", "hoops.txt", "jordany.txt"]
    
    iteration = 1
    while True:
        try:
            console = Console()
            console.rule(f"[bold green]Auto-run Iteration {iteration}[/]")
            console.log(f"[bold blue]Starting generation at {datetime.datetime.now()}[/]")
            
            for cookie_file in cookie_files:
                if os.path.exists(cookie_file):
                    console.log(f"[bold blue]Processing {cookie_file}[/]")
                    
                    async with RichHideMyEmail(cookie_file) as hme:
                        emails = []
                        with console.status(f"[bold green]Generating {count} iCloud email(s) for {cookie_file}..."):
                            attempts = 0
                            max_attempts = 3  # Try up to 3 times per file
                            while len(emails) < count and attempts < max_attempts:
                                batch = await hme._generate(
                                    min(count - len(emails), MAX_CONCURRENT_TASKS)
                                )
                                new_emails = [email for email in batch if email is not None]
                                emails += new_emails
                                attempts += 1
                                
                                # If no new emails were generated, break to avoid infinite loop
                                if len(new_emails) == 0:
                                    console.log(f"[bold yellow]No new emails generated for {cookie_file}, moving to next file[/]")
                                    break

                        if len(emails) > 0:
                            # Save to a file with timestamp
                            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                            filename = f"emails_{cookie_file.replace('.txt', '')}_{timestamp}.txt"
                            
                            with open(filename, "w") as f:
                                f.write(os.linesep.join(emails) + os.linesep)

                            console.log(
                                f':star: Emails have been saved into "{filename}"'
                            )

                            console.log(
                                f"[bold green]Success![/] Generated [bold green]{len(emails)}[/] email(s) for {cookie_file}"
                            )
                        else:
                            console.log(f"[bold yellow]No emails were generated for {cookie_file}[/]")
                else:
                    console.log(f"[bold yellow]Cookie file {cookie_file} not found, skipping[/]")
            
            console.log(f"[bold blue]Completed iteration {iteration}. Waiting {interval_minutes} minutes until next iteration...[/]")
            console.rule()
            
            # Wait for the specified interval
            await asyncio.sleep(interval_minutes * 60)
            iteration += 1
            
        except KeyboardInterrupt:
            console.log("[bold red]Auto-run interrupted by user[/]")
            break
        except Exception as e:
            console.log(f"[bold red]Error in auto-run: {str(e)}[/]")
            console.log(f"[bold blue]Retrying in {interval_minutes} minutes...[/]")
            await asyncio.sleep(interval_minutes * 60)


if __name__ == "__main__":
    loop = asyncio.new_event_loop()
    try:
        loop.run_until_complete(generate(None))
    except KeyboardInterrupt:
        pass
