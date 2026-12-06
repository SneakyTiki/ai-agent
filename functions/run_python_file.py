import os
import subprocess

def validate_file(working_directory: str, file_path: str) -> tuple[str, str]:    
    """
    Return (target_file, error). One of them is an empty string.    
    """
    try:
        abs_path = os.path.abspath(working_directory) #https://docs.python.org/3/library/os.path.html#os.path.abspath
        target_file = os.path.normpath(
                        os.path.join(abs_path, file_path)
                    )

        valid_target_file = os.path.commonpath([abs_path, target_file]) == abs_path #True if valid, False if not
        if not valid_target_file:
            return "", f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return "", f'Error: "{file_path}" does not exist or is not a regular file (may be a directory)'
        if not file_path.split(".")[-1] == "py":
            return "", f'Error: "{file_path}" is not a Python file'
        else:
            return target_file, ""                

    except Exception as e:
        return "", f'Error: os.path encountered the following problem - "{e}"'

def run_python_file(working_directory: str, file_path: str, args: list[str] | None = None) -> str:
    try:
        target_file, error = validate_file(working_directory, file_path)
        if error:
            return error

        command = ["python", target_file]
        if args:
            command.extend(args)

        output = subprocess.run(
            args=command, 
            cwd=working_directory, 
            timeout=30, 
            capture_output=True, 
            text=True
            )

        console_text = []
        if output.returncode != 0:
            console_text.append(f'Process exited with code {output.returncode}')
        if not output.stderr and not output.stdout:
            console_text.append(f'No output produced')
        if output.stdout:
            console_text.append(f'STDOUT:{output.stdout}')
        if output.stderr:
            console_text.append(f'STDERR:{output.stderr}')        


        return '\n'.join(console_text)

        
    except Exception as e:
        return f'Error: Executing file - "{e}"'