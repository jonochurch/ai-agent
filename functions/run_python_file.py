import os
import subprocess

from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Exectues a Python file and displays the output",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="path of the file to be executed",
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="arguments to pass to the file",
                items=types.Schema(
                    type=types.Type.STRING,
                ),
            ),
        },
    ),
)


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_path = os.path.normpath(os.path.join(working_dir_abs, file_path))

        if not os.path.commonpath([working_dir_abs, target_path]) == working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_path):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if file_path.endswith(".py") is False:
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", target_path]
        if args:
            command.extend(args)

        output = subprocess.run(command, capture_output=True, timeout=30, text=True)
        output_string = ""
        if output.returncode != 0:
            output_string += f"Process exited with code {output.returncode}"
        if output.stdout is False and output.stderr is False:
            output_string += "No output produced"
        else:
            output_string += f"STDOUT:{output.stdout} STDERR:{output.stderr} "
        return output_string
    except Exception as e:
        return f"Error: executing Python file: {e}"
