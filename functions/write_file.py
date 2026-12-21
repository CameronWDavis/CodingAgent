import os


def write_file(
    working_directory: str,
    file_path: str,
    content: str,
) -> str:
    """Writes the provided content to a file.
    If the file already exists, it will be overwritten.
    Returns a message specifying the result of the operation.

    - working_directory: relative path from cwd to a project directory
    - file_path: relative path within the chosen working directory
    - content: the content to write to the file
    """
    # Prevent accessing anything outside of the working directory
    workdir_abspath = os.path.abspath(working_directory)
    file_abspath = os.path.abspath(os.path.join(working_directory, file_path))

    if not file_abspath.startswith(workdir_abspath):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if os.path.exists(file_abspath) and not os.path.isfile(file_abspath):
        return f'Error: "{file_path}" exists but it\'s not a regular file'

    try:
        with open(file_abspath, "w", encoding="utf-8") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as exc:
        return f'Error: cannot write to file "{file_path}": {exc}'


# The `working_directory` is intentionally not listed as we won't allow the AI to specify that argument.
schema_write_file = {
    "type": "function",
    "function": {
        "name": "write_file",
        "description": "Writes content to a file relative to the working directory, overwriting it if it already exists",
        "parameters": {
            "type": "object",
            "properties": {
                "file_path": {
                    "type": "string",
                    "description": "Path to the file to write, relative to the working directory",
                },
                "content": {
                    "type": "string",
                    "description": "The content to write to the file",
                },
            },
            "required": ["file_path", "content"],
        },
    },
}
