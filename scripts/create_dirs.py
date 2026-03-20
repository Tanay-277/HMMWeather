import os

# Create directories using os.makedirs with exist_ok=True
os.makedirs(r'D:\Tanay-1\VIT\S6\$PRO\HMMWeather\src', exist_ok=True)
os.makedirs(r'D:\Tanay-1\VIT\S6\$PRO\HMMWeather\data', exist_ok=True)
os.makedirs(r'D:\Tanay-1\VIT\S6\$PRO\HMMWeather\.streamlit', exist_ok=True)

print("Directories created successfully")
print("\nVerifying directories:")
for dir_path in [
    r'D:\Tanay-1\VIT\S6\$PRO\HMMWeather\src',
    r'D:\Tanay-1\VIT\S6\$PRO\HMMWeather\data',
    r'D:\Tanay-1\VIT\S6\$PRO\HMMWeather\.streamlit'
]:
    exists = os.path.isdir(dir_path)
    print(f"  {dir_path}: {'✓ EXISTS' if exists else '✗ NOT FOUND'}")
