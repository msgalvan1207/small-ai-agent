import os
import subprocess
from google.genai import types

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        absolute_working_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(absolute_working_dir, file_path))
        valid_target_file = os.path.commonpath([absolute_working_dir, target_file]) == absolute_working_dir

        if not valid_target_file:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'

        if not target_file.endswith("py"):
            return f'Error: "{file_path}" is not a Python file'

        command = ["python", target_file]
        
        if args and len(args) != 0:
            command.extend(args)

        subprocesss_result = subprocess.run(command,
                                            cwd=absolute_working_dir,
                                            capture_output=True,
                                            text=True,
                                            timeout=30)
        return_str = ""

        if subprocesss_result.returncode:
            return_str += f"Process exited with code {subprocesss_result.returncode}"

        if not subprocesss_result.stdout and not subprocesss_result.stderr:
            return_str += " No output produced"
        else:
            return_str += f" STDOUT:{subprocesss_result.stdout} STDERR:{subprocesss_result.stderr:}"

        return return_str
    except Exception as e:
        return f"Error executing Python file: {e}"


schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Execute a python script by passing the path to the file, and optionally an array of arguments",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the python script that is going to be executed"
            ),
            "args": types.Schema(
                type=types.Type.ARRAY,
                description="Optional list of arguments to be pass to the script",
                items=types.Schema(type=types.Type.STRING)
            )
        }
    )
)
