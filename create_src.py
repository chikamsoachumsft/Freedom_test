#!/usr/bin/env python
"""Create the src directory structure for Freedom project."""

import os

# Create the src directory
src_dir = r'C:\Users\chika\Freedom\src'
os.makedirs(src_dir, exist_ok=True)

# Create an empty __init__.py file
init_file = os.path.join(src_dir, '__init__.py')
with open(init_file, 'w') as f:
    f.write('')

print(f"Created directory: {src_dir}")
print(f"Created file: {init_file}")
print("Directory structure created successfully!")
