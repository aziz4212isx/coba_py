
import pyminizip
import os

def create_locked_zip():
    filename = "test_malware_locked.zip"
    password = "S4ng4tR4h4s1a!"
    
    print(f"Creating {filename} with password: {password}")
    
    # Create a dummy malware-like file content
    src_file = "malware_sample.txt"
    abs_src = os.path.abspath(src_file)
    with open(src_file, "w") as f:
        f.write("This is a secret file. Not a virus yet.")
    
    try:
        # pyminizip.compress(src_file, path_prefix, dest_file, password, compression_level)
        # Note: path_prefix should be "" or None to put in root
        pyminizip.compress(abs_src, None, filename, password, 5)
            
        print("Success! File created.")
        print("Please use the 'Password Finder' feature in the app to test.")
        
        # Cleanup
        if os.path.exists("malware_sample.txt"):
            os.remove("malware_sample.txt")
        
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_locked_zip()
