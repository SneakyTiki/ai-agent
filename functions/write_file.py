import os

#started off importing, but original in get_file_content checks if existing file
#which doesn't work here since not-yet-created files we wish to make flag it
#now knowing os.path.dirname() could centralize all three, but easier to copy and mod for now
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
            return "", f'Error: Cannot utilize "{file_path}" as it is outside the permitted working directory'
        if os.path.isdir(target_file):
            return "", f'Error: Cannot write to "{file_path}" as it is a directory'
        else:
            return target_file, ""                

    except Exception as e:
        return "", f'Error: os.path encountered the following problem - "{e}"'

def write_file(working_directory: str, file_path: str, content: str):
    try:
        target_file, error = validate_file(working_directory, file_path)
        if error:
            return error

        #Apparently the working_directory validation is hypothetical as the file_path doesn't need to exist ahead of time
        #So when it doesn't exist, but it valid, create the necessary file_path
        #exist_ok=False is default, throws error if the path already exists. setting True means do nothing is already exists
        new_dir = os.path.dirname(target_file)
        os.makedirs(new_dir, exist_ok=True)


        #open file at file_path, overwrite with content
        with open(target_file, "w") as file:
              written_chars = file.write(content)

        return f'Successfully wrote to "{file_path}" ({written_chars} characters written)'

    except Exception as e:
                return f'Error: Writing to file failed - "{e}"'