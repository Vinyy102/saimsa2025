# Simple fix script for group_stage_service.py

with open('app/services/group_stage_service.py', 'r') as f:
    lines = f.readlines()

# Write the fixed file
with open('app/services/group_stage_service_fixed.py', 'w') as f:
    i = 0
    while i < len(lines):
        line = lines[i]
        
        # Fix specific indentation issues
        if 'if max(group_sizes) > 8:' in line:
            f.write(line)
            i += 1
            # Fix the next line's indentation
            if i < len(lines) and 'raise ValueError' in lines[i]:
                f.write('        ' + lines[i].lstrip())
                i += 1
            continue
        elif 'if max(group_sizes) > 7:' in line:
            f.write(line)
            i += 1
            # Fix the next line's indentation
            if i < len(lines) and 'raise ValueError' in lines[i]:
                f.write('        ' + lines[i].lstrip())
                i += 1
            continue
        # Skip duplicate lines
        elif i < len(lines) - 1 and line.strip() == lines[i+1].strip() and ('raise ValueError' in line or 'return num_groups' in line):
            print(f"Skipping duplicate line at {i+1}")
            f.write(line)
            i += 2
            continue
            
        f.write(line)
        i += 1

# Replace the original file
import os
os.replace('app/services/group_stage_service_fixed.py', 'app/services/group_stage_service.py')

print("File fixed successfully!")