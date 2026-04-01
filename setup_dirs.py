import os
import sys

# Create the src directory structure
base_path = r'C:\Users\chika\Freedom'
src_path = os.path.join(base_path, 'src')

# Create directories
os.makedirs(src_path, exist_ok=True)

# Create __init__.py files
with open(os.path.join(src_path, '__init__.py'), 'w') as f:
    f.write('# Freedom package\n')

print("Directory structure created successfully")
