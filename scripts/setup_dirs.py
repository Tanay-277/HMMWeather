import os
import subprocess

# Create directories
os.makedirs('src', exist_ok=True)
os.makedirs('data', exist_ok=True)
os.makedirs('.streamlit', exist_ok=True)

print("✓ Directories created successfully!\n")

# List directory contents to verify
print("Current directory contents:")
items = sorted(os.listdir('.'))
for item in items:
    item_path = os.path.join('.', item)
    if os.path.isdir(item_path):
        print(f"  📁 {item}/")
    else:
        print(f"  📄 {item}")
