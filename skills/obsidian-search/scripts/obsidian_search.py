#!/usr/bin/env python3
"""
Obsidian knowledge base query tool
Wraps Obsidian CLI commands and provides a friendlier Python interface
"""

import subprocess
import json
import sys
from typing import Optional


class ObsidianClient:
    """Obsidian CLI client"""

    def __init__(self):
        self.cli_command = "obsidian"

    def _execute_command(self, command: list[str]) -> str:
        """
        Execute an Obsidian CLI command

        Args:
            command: command list

        Returns:
            command output string

        Raises:
            FileNotFoundError: CLI not installed
            RuntimeError: command execution failed
        """
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=30,
                encoding='utf-8',
                shell=True
            )

            if result.returncode != 0:
                if "not found" in result.stderr.lower() or "command not found" in result.stderr.lower():
                    raise FileNotFoundError(
                        "Obsidian CLI is not installed. Please run: npm install -g obsidian-cli"
                    )
                raise RuntimeError(f"Command execution failed: {result.stderr}")

            return result.stdout.strip()

        except FileNotFoundError:
            raise
        except subprocess.TimeoutExpired:
            raise RuntimeError("Command execution timed out")

    def search(
        self,
        query: str,
        limit: Optional[int] = None,
        path: Optional[str] = None,
        total: bool = False
    ) -> str:
        """
        Search notes

        Args:
            query: search keyword
            limit: limit the number of results
            path: specify the search path
            total: return only the total count

        Returns:
            search results
        """
        command = [self.cli_command, "search", f"query={query}"]

        if limit:
            command.append(f"limit={limit}")
        if path:
            command.append(f"path={path}")
        if total:
            command.append("total")

        return self._execute_command(command)

    def search_with_context(
        self,
        query: str,
        limit: Optional[int] = None,
        path: Optional[str] = None
    ) -> str:
        """
        Search with context

        Args:
            query: search keyword
            limit: limit the number of results
            path: specify the search path

        Returns:
            search results (with context)
        """
        command = [self.cli_command, "search:context", f"query={query}"]

        if limit:
            command.append(f"limit={limit}")
        if path:
            command.append(f"path={path}")

        return self._execute_command(command)

    def read_file(self, file_path: str) -> str:
        """
        Read file content

        Args:
            file_path: file path

        Returns:
            file content
        """
        command = [self.cli_command, "read", f"path={file_path}"]
        return self._execute_command(command)

    def read_file_by_name(self, file_name: str) -> str:
        """
        Read a file by file name

        Args:
            file_name: file name

        Returns:
            file content
        """
        command = [self.cli_command, "read", f"file={file_name}"]
        return self._execute_command(command)

    def list_files(
        self,
        folder: Optional[str] = None,
        ext: Optional[str] = None,
        total: bool = False
    ) -> str:
        """
        List files

        Args:
            folder: folder path
            ext: file extension
            total: return only the total count

        Returns:
            file list
        """
        command = [self.cli_command, "files"]

        if folder:
            command.append(f"folder={folder}")
        if ext:
            command.append(f"ext={ext}")
        if total:
            command.append("total")

        return self._execute_command(command)

    def list_folders(
        self,
        folder: Optional[str] = None,
        total: bool = False
    ) -> str:
        """
        List folders

        Args:
            folder: parent folder path
            total: return only the total count

        Returns:
            folder list
        """
        command = [self.cli_command, "folders"]

        if folder:
            command.append(f"folder={folder}")
        if total:
            command.append("total")

        return self._execute_command(command)

    def get_file_info(self, file_path: Optional[str] = None, file_name: Optional[str] = None) -> str:
        """
        Get file information

        Args:
            file_path: file path
            file_name: file name

        Returns:
            file information
        """
        command = [self.cli_command, "file"]

        if file_path:
            command.append(f"path={file_path}")
        elif file_name:
            command.append(f"file={file_name}")
        else:
            raise ValueError("Must provide file_path or file_name")

        return self._execute_command(command)

    def list_tags(
        self,
        file_path: Optional[str] = None,
        total: bool = False,
        counts: bool = False,
        active: bool = False
    ) -> str:
        """
        Get tag list

        Args:
            file_path: file path (get tags of a specific file)
            total: return only the total count
            counts: include tag counts
            active: show tags of the currently active file

        Returns:
            tag list
        """
        command = [self.cli_command, "tags"]

        if file_path:
            command.append(f"path={file_path}")
        if total:
            command.append("total")
        if counts:
            command.append("counts")
        if active:
            command.append("active")

        return self._execute_command(command)

    def list_tasks(
        self,
        todo: bool = False,
        done: bool = False,
        total: bool = False,
        active: bool = False
    ) -> str:
        """
        Get task list

        Args:
            todo: show only todo tasks
            done: show only completed tasks
            total: return only the total count
            active: show tasks of the currently active file

        Returns:
            task list
        """
        command = [self.cli_command, "tasks"]

        if todo:
            command.append("todo")
        if done:
            command.append("done")
        if total:
            command.append("total")
        if active:
            command.append("active")

        return self._execute_command(command)

    def get_vault_info(self) -> str:
        """
        Get Vault information

        Returns:
            Vault information
        """
        command = [self.cli_command, "vault"]
        return self._execute_command(command)

    def get_vaults(self, total: bool = False, verbose: bool = False) -> str:
        """
        List known Vaults

        Args:
            total: return only the total count
            verbose: include Vault paths

        Returns:
            Vault list
        """
        command = [self.cli_command, "vaults"]

        if total:
            command.append("total")
        if verbose:
            command.append("verbose")

        return self._execute_command(command)


# Create a global instance
client = ObsidianClient()


def search(query: str, **kwargs) -> str:
    """Search notes"""
    return client.search(query, **kwargs)


def search_with_context(query: str, **kwargs) -> str:
    """Search with context"""
    return client.search_with_context(query, **kwargs)


def read_file(file_path: str) -> str:
    """Read file content"""
    return client.read_file(file_path)


def list_files(**kwargs) -> str:
    """List files"""
    return client.list_files(**kwargs)


def list_folders(**kwargs) -> str:
    """List folders"""
    return client.list_folders(**kwargs)


def list_tags(**kwargs) -> str:
    """Get tag list"""
    return client.list_tags(**kwargs)


def list_tasks(**kwargs) -> str:
    """Get task list"""
    return client.list_tasks(**kwargs)


def get_vault_info() -> str:
    """Get Vault information"""
    return client.get_vault_info()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Obsidian knowledge base query tool")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # search command
    search_parser = subparsers.add_parser("search", help="Search notes")
    search_parser.add_argument("query", help="Search keyword")
    search_parser.add_argument("--limit", type=int, help="Limit the number of results")
    search_parser.add_argument("--path", help="Specify the search path")
    search_parser.add_argument("--total", action="store_true", help="Return only the total count")

    # search-context command
    search_context_parser = subparsers.add_parser("search-context", help="Search with context")
    search_context_parser.add_argument("query", help="Search keyword")
    search_context_parser.add_argument("--limit", type=int, help="Limit the number of results")
    search_context_parser.add_argument("--path", help="Specify the search path")

    # read command
    read_parser = subparsers.add_parser("read", help="Read file content")
    read_parser.add_argument("path", help="File path")

    # files command
    files_parser = subparsers.add_parser("files", help="List files")
    files_parser.add_argument("--folder", help="Folder path")
    files_parser.add_argument("--ext", help="File extension")
    files_parser.add_argument("--total", action="store_true", help="Return only the total count")

    # folders command
    folders_parser = subparsers.add_parser("folders", help="List folders")
    folders_parser.add_argument("--folder", help="Parent folder path")
    folders_parser.add_argument("--total", action="store_true", help="Return only the total count")

    # tags command
    tags_parser = subparsers.add_parser("tags", help="Get tag list")
    tags_parser.add_argument("--path", help="File path")
    tags_parser.add_argument("--total", action="store_true", help="Return only the total count")
    tags_parser.add_argument("--counts", action="store_true", help="Include tag counts")

    # tasks command
    tasks_parser = subparsers.add_parser("tasks", help="Get task list")
    tasks_parser.add_argument("--todo", action="store_true", help="Show only todo")
    tasks_parser.add_argument("--done", action="store_true", help="Show only completed")
    tasks_parser.add_argument("--total", action="store_true", help="Return only the total count")

    # vault command
    subparsers.add_parser("vault", help="Get Vault information")

    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(1)

    try:
        if args.command == "search":
            print(search(args.query, limit=args.limit, path=args.path, total=args.total))

        elif args.command == "search-context":
            print(search_with_context(args.query, limit=args.limit, path=args.path))

        elif args.command == "read":
            print(read_file(args.path))

        elif args.command == "files":
            print(list_files(folder=args.folder, ext=args.ext, total=args.total))

        elif args.command == "folders":
            print(list_folders(folder=args.folder, total=args.total))

        elif args.command == "tags":
            print(list_tags(path=args.path, total=args.total, counts=args.counts))

        elif args.command == "tasks":
            print(list_tasks(todo=args.todo, done=args.done, total=args.total))

        elif args.command == "vault":
            print(get_vault_info())

    except FileNotFoundError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except RuntimeError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
