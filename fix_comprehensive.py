# Script to comprehensively fix group_stage_service.py

with open('app/services/group_stage_service.py', 'r') as f:
    lines = f.readlines()

# Fix the file comprehensively
fixed_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # Skip duplicate consecutive lines
    if i < len(lines) - 1 and line.strip() == lines[i+1].strip() and ('raise ValueError' in line or 'return num_groups' in line):
        print(f"Removing duplicate line at position {i+1}")
        i += 1  # Skip the duplicate
        fixed_lines.append(line)  # Keep one copy
        i += 1
        continue
    
    # Fix indentation issues for raise ValueError lines
    if 'raise ValueError("Cannot create groups with more than' in line and not line.startswith('        '):
        # Fix indentation - should be at class method level (8 spaces)
        fixed_line = '        ' + line.lstrip()
        print(f"Fixed indentation at line {i+1}")
        fixed_lines.append(fixed_line)
        i += 1
        continue
    
    # Fix missing indentation after if statements
    if line.strip() == 'if max(group_sizes) > 8:' or line.strip() == 'if max(group_sizes) > 7:':
        fixed_lines.append(line)
        i += 1
        # Check next line for proper indentation
        if i < len(lines) and not lines[i].startswith('        ') and 'raise ValueError' in lines[i]:
            fixed_line = '        ' + lines[i].lstrip()
            print(f"Fixed indentation for raise statement at line {i+1}")
            fixed_lines.append(fixed_line)
            i += 1
        continue
    
    fixed_lines.append(line)
    i += 1

# Write the fixed file
with open('app/services/group_stage_service_fixed.py', 'w') as f:
    f.writelines(fixed_lines)

# Replace the original file
import os
os.replace('app/services/group_stage_service_fixed.py', 'app/services/group_stage_service.py')

print("File fixed successfully!")