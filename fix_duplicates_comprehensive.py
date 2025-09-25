# Script to fix duplicate lines in group_stage_service.py comprehensively

with open('app/services/group_stage_service.py', 'r') as f:
    lines = f.readlines()

# Remove duplicate consecutive lines and fix indentation issues
fixed_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # Check if this is a duplicate of the next line
    if i < len(lines) - 1 and line.strip() == lines[i+1].strip() and 'raise ValueError' in line:
        print(f"Removing duplicate line at position {i+1}")
        i += 1  # Skip the duplicate
        fixed_lines.append(line)  # Keep one copy
    # Check for indentation issues
    elif line.strip() == 'raise ValueError("Cannot create groups with more than 8 teams for this sport")' and line.startswith('            '):
        # Fix indentation - should be at class method level
        fixed_lines.append('        ' + line.lstrip())  # Reduce indentation
        print(f"Fixed indentation at line {i+1}")
    else:
        fixed_lines.append(line)
    i += 1

# Write the fixed file
with open('app/services/group_stage_service_fixed.py', 'w') as f:
    f.writelines(fixed_lines)

# Replace the original file
import os
os.replace('app/services/group_stage_service_fixed.py', 'app/services/group_stage_service.py')

print("File fixed successfully!")