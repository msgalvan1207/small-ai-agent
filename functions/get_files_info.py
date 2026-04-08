import os
from google.genai import types

def get_files_info(working_directory: str, directory: str =".") -> str:
    try:
        absolute_working_dir = os.path.abspath(working_directory)
        target_dir = os.path.normpath(os.path.join(absolute_working_dir, directory))
        valid_target_dir = os.path.commonpath([absolute_working_dir, target_dir]) == absolute_working_dir

        if not valid_target_dir:
            return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'

        if not os.path.isdir(target_dir):
            return f'Error: "{directory}" is not a directory'

        return "\n".join([format_file_entry(file_name, target_dir) for file_name in os.listdir(target_dir)])

    except Exception as e:
        return f"Error listing files: {e}"

def format_file_entry(file_name: str, file_path: str) -> str:
    full_path = os.path.join(file_path, file_name)
    return f"- {file_name}: file_size={os.path.getsize(full_path)} bytes, is_dir={os.path.isdir(full_path)}"

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="List files in a specified directory relative to the working directory, providing file size and directory status",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="Directory path to list files from, relative to the working directory (default is the working directory itself)"
            )
        }
    )
)
