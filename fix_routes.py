# Script to fix the indentation error in routes.py

# Read the original file
with open('app/routes.py', 'r') as f:
    lines = f.readlines()

# Find the problematic section and remove the duplicated code
# We need to remove the duplicated lines from around line 483-505
fixed_lines = []
skip_lines = False
skip_count = 0

for i, line in enumerate(lines):
    # Check if we're at the start of the duplicated section
    if i >= 482 and i <= 505 and not skip_lines:
        # Check if this is the start of the duplicated code
        if line.strip() == 'story.append(tp_table)' and lines[i-1].strip() == '':
            skip_lines = True
            skip_count = 23  # Number of lines to skip
            continue
    
    if skip_lines and skip_count > 0:
        skip_count -= 1
        continue
    
    # Reset skip_lines when we've skipped enough lines
    if skip_lines and skip_count == 0:
        skip_lines = False
    
    fixed_lines.append(line)

# Write the fixed content to a new file
with open('app/routes_fixed.py', 'w') as f:
    f.writelines(fixed_lines)

print("Fixed file created as app/routes_fixed.py")