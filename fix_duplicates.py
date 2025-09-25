# Script to fix duplicate lines in group_stage_service.py

with open('app/services/group_stage_service.py', 'r') as f:
    lines = f.readlines()

# Remove duplicate consecutive lines
fixed_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    # Check if this is a duplicate of the next line
    if i < len(lines) - 1 and line.strip() == lines[i+1].strip() and line.strip() == 'raise ValueError("Cannot create groups with more than 8 teams for this sport")':
        print(f"Removing duplicate line at position {i+1}")
        i += 1  # Skip the duplicate
    fixed_lines.append(line)
    i += 1

# Write the fixed file
with open('app/services/group_stage_service_fixed.py', 'w') as f:
    f.writelines(fixed_lines)

# Replace the original file
import os
os.replace('app/services/group_stage_service_fixed.py', 'app/services/group_stage_service.py')

print("File fixed successfully!")