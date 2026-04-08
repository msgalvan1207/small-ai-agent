import os
from configs import MAX_CHARS
from google.genai import types

def get_file_content(working_directory: str, file_path: str) -> str:
    try:
        absolute_working_dir = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(absolute_working_dir, file_path))
        valid_target_file = os.path.commonpath([absolute_working_dir, target_file]) == absolute_working_dir

        if not valid_target_file:
            return f'Error: Cannot list "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" is not a file'

        with open(target_file) as f:
            content = f.read(MAX_CHARS)
            if f.read(1):
                content += f'[...File "{file_path}" truncated at {MAX_CHARS} characters]'

        return content


    except Exception as e:
        return f"Error listing files: {e}"


schema_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description=f"Get the text content of a file, truncating to a max of {MAX_CHARS}",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Path to the file that wants to be read, relative from the working directory")
        }
    )
)
